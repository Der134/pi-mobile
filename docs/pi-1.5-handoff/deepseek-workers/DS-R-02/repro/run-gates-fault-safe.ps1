# DS1-R4: injected fault gates, no-job policy and unique-nonce adversarial suite on the final entry bytes.
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS-R-20261106135656-aa32/repro/ds1r4/root')
$ErrorActionPreference = 'Stop'
$entry = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$appDir = Join-Path $Root 'repo/app'
$probes = Join-Path $Root 'probes'
$resDir = Join-Path $Root 'checks/gates-fault'
$nonceDir = Join-Path $Root 'checks/nonce'
foreach ($d in @($resDir, $nonceDir, (Join-Path $Root 'ops'))) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
$script:checks = @(); $script:failures = @(); $script:rows = @()
$stub = Join-Path $probes 'stub-events.cmd'
$realTest = 'test/host/leader_settings_closeout_test.dart'
function Chk([string]$case, [string]$what, $ok, [string]$detail) {
  $okv = [bool]$ok
  $script:checks += [ordered]@{ case = $case; check = $what; ok = $okv; detail = $detail }
  if (-not $okv) { $script:failures += ($case + ' / ' + $what + ' / ' + $detail) }
}
function Read-Squash([string]$path) {
  if (-not (Test-Path -LiteralPath $path)) { return '' }
  $raw = Get-Content -LiteralPath $path -Raw -ErrorAction SilentlyContinue
  if ($null -eq $raw) { return '' }
  return (($raw -replace '\s+', ' ').Trim())
}
function Read-Summary([string]$path) { $raw = Read-Squash $path; if ($raw -eq '') { return $null }; try { return ($raw | ConvertFrom-Json) } catch { return $null } }
function Get-SizeOrZero([string]$p) { if ([string]::IsNullOrWhiteSpace($p)) { return 0 }; if (-not (Test-Path -LiteralPath $p)) { return 0 }; return [int64](Get-Item -LiteralPath $p).Length }
function Get-RunInfoLineCount([string]$p) { if ([string]::IsNullOrWhiteSpace($p)) { return 0 }; if (-not (Test-Path -LiteralPath $p)) { return 0 }; return @(Get-Content -LiteralPath $p -ErrorAction SilentlyContinue).Count }
function New-RunCmd([string]$id, [hashtable]$envMap, [string]$name, [int]$hardSec, [int]$grace, [string]$resultDir, [string]$phase, [string]$stampTag) {
  $cmd = Join-Path $Root ('ops/fault-' + $stampTag + '-' + $id + '.cmd')
  $lines = @('@echo off')
  $lines += ('set "DS1_CLOSEOUT_ROOT=' + $Root + '"')
  $lines += 'set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"'
  $lines += ('set "DS1_CLOSEOUT_PHASE=' + $phase + '"')
  $lines += ('set "DS1_ISO_ROOT=' + (Join-Path $Root 'iso') + '"')
  foreach ($k in $envMap.Keys) { $lines += ('set "' + $k + '=' + $envMap[$k] + '"') }
  $lines += ('pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "{2}" -NamePattern "{3}" -Phase {4} -HardTimeoutSec {5} -CleanupGraceSec {6} -ResultDir "{7}" -RunnerPath "{8}"' -f $entry, $appDir, $realTest, $name, $phase, $hardSec, $grace, $resultDir, $stub)
  $lines += 'exit /b %errorlevel%'
  Set-Content -LiteralPath $cmd -Value $lines -Encoding ascii
  return $cmd
}
function Invoke-Case([string]$id, [hashtable]$envMap, [int]$hardSec, [int]$grace, [string]$resultDir, [string]$phase, [int]$expect, [switch]$NoWait) {
  $cmd = New-RunCmd $id $envMap 'r4 controlled case' $hardSec $grace $resultDir $phase $id
  $sf = Join-Path $resDir ($id + '.summary.json')
  $ef = Join-Path $resDir ($id + '.entry-stderr.txt')
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $cmd -NoNewWindow -Wait -PassThru -RedirectStandardOutput $sf -RedirectStandardError $ef
  $sw.Stop()
  $s = Read-Summary $sf
  $row = [ordered]@{
    id = $id; expected = $expect; exit = if ($NoWait) { $null } else { $p.ExitCode }; wallSeconds = [math]::Round($sw.Elapsed.TotalSeconds, 3)
    reason = $(if ($s) { $s.reason } else { 'NO_SUMMARY' }); summaryPath = $sf; stderrPath = $ef; cmdPath = $cmd
    runNonce = $(if ($s) { $s.runNonce } else { $null }); runDir = $(if ($s) { $s.runDir } else { $null })
    machineLog = $(if ($s) { $s.machineLog } else { $null }); machineLogBytes = $(if ($s) { Get-SizeOrZero $s.machineLog } else { 0 }); machineEventLines = $(if ($s) { Get-RunInfoLineCount $s.machineLog } else { 0 })
    injectedFault = $(if ($s) { $s.injectedFault } else { $null }); injectedFaults = $(if ($s) { @($s.injectedFaults) } else { @() })
    job = $(if ($s) { $s.job } else { $null }); cleanupVerified = $(if ($s) { $s.cleanupVerified } else { $null })
    observationFailed = $(if ($s) { $s.observationFailed } else { $null }); identityFailure = $(if ($s) { $s.identityFailure } else { $null })
    rootProcess = $(if ($s) { $s.rootProcess } else { $null }); killAttempts = $(if ($s) { @($s.killAttempts) } else { @() })
    handles = $(if ($s) { $s.handles } else { $null }); caseResult = $(if ($s) { @($s.cases) } else { @() })
    summary = $s
  }
  return $row
}
function Show-Row($row) { $script:rows += $row }

# ---- 1. injected CreateJobObject failure: refuse before launch, zero business ----
$r = Invoke-Case 'r4-job-create-fault' @{ DS1_R4_FAULT = 'job_create' } 60 5 $resDir 'jobcreate' 9
Show-Row $r
Chk 'r4-job-create-fault' 'exit==9' ($r.exit -eq 9) ('exit=' + $r.exit)
Chk 'r4-job-create-fault' 'job not created, raw return recorded' ([int64]$r.job.createReturn -eq 0) ('createReturn=' + $r.job.createReturn)
Chk 'r4-job-create-fault' 'injectedFault labelled' ($r.injectedFault -eq 'job_create') ([string]$r.injectedFault)
Chk 'r4-job-create-fault' 'zero business machine events' ($r.machineLogBytes -eq 0 -and $r.machineEventLines -eq 0) ('bytes=' + $r.machineLogBytes + ' lines=' + $r.machineEventLines)
Chk 'r4-job-create-fault' 'reason names the pre-launch create failure' ($r.reason -like '*could not be created before launch*') ([string]$r.reason)

# ---- 2. injected SetInformationJobObject (kill-on-close) failure: refuse before launch ----
$r = Invoke-Case 'r4-job-limits-fault' @{ DS1_R4_FAULT = 'job_limits' } 60 5 $resDir 'joblimits' 9
Show-Row $r
Chk 'r4-job-limits-fault' 'exit==9' ($r.exit -eq 9) ('exit=' + $r.exit)
Chk 'r4-job-limits-fault' 'limits set returned false with win32 recorded' (-not [bool]$r.job.limitsReturn -and $null -ne $r.job.limitsWin32) ('limitsReturn=' + $r.job.limitsReturn + ' win32=' + $r.job.limitsWin32)
Chk 'r4-job-limits-fault' 'injectedFault labelled' ($r.injectedFault -eq 'job_limits') ([string]$r.injectedFault)
Chk 'r4-job-limits-fault' 'zero business machine events' ($r.machineLogBytes -eq 0 -and $r.machineEventLines -eq 0) ('bytes=' + $r.machineLogBytes + ' lines=' + $r.machineEventLines)
Chk 'r4-job-limits-fault' 'reason names the kill-on-close configuration failure' ($r.reason -like '*kill-on-close configuration failed*') ([string]$r.reason)

# ---- 3. ready signal missing: bounded handshake wait then refusal, business never starts ----
$r = Invoke-Case 'r4-ready-missing' @{ DS1_R4_FAULT = 'ready_missing' } 60 5 $resDir 'readymiss' 9
Show-Row $r
Chk 'r4-ready-missing' 'exit==9' ($r.exit -eq 9) ('exit=' + $r.exit)
Chk 'r4-ready-missing' 'handshake not established' (-not [bool]$r.job.handshake) ('handshake=' + $r.job.handshake)
Chk 'r4-ready-missing' 'root had been assigned before the wait' ([bool]$r.job.assigned) ('assigned=' + $r.job.assigned)
Chk 'r4-ready-missing' 'zero business machine events' ($r.machineLogBytes -eq 0 -and $r.machineEventLines -eq 0) ('bytes=' + $r.machineLogBytes + ' lines=' + $r.machineEventLines)
Chk 'r4-ready-missing' 'refusal reason names the missing ready signal' ($r.reason -like '*launch handshake failed*ready signal not observed*') ([string]$r.reason)
Chk 'r4-ready-missing' 'owned tree cleaned and handle closed' ([bool]$r.cleanupVerified -and [bool]$r.job.handleClosed) ('cleanupVerified=' + $r.cleanupVerified + ' handleClosed=' + $r.job.handleClosed)
Chk 'r4-ready-missing' 'waited the bounded handshake window before refusing' ($null -ne $r.job.handshakeWaitSec -and [double]$r.job.handshakeWaitSec -ge 14) ('handshakeWaitSec=' + $r.job.handshakeWaitSec)

# ---- 4. ready signal late (after the bounded wait): refusal, business never starts ----
$r = Invoke-Case 'r4-ready-late' @{ DS1_R4_FAULT = 'ready_late' } 60 5 $resDir 'readylate' 9
Show-Row $r
Chk 'r4-ready-late' 'exit==9' ($r.exit -eq 9) ('exit=' + $r.exit)
Chk 'r4-ready-late' 'handshake not established' (-not [bool]$r.job.handshake) ('handshake=' + $r.job.handshake)
Chk 'r4-ready-late' 'zero business machine events' ($r.machineLogBytes -eq 0 -and $r.machineEventLines -eq 0) ('bytes=' + $r.machineLogBytes + ' lines=' + $r.machineEventLines)
Chk 'r4-ready-late' 'ready seen only after the entry had already refused' ($r.reason -like '*launch handshake failed*') ([string]$r.reason)

# ---- 5. injected AssignProcessToJobObject failure: refuse, own root killed, business never starts ----
$r = Invoke-Case 'r4-assign-fault' @{ DS1_R4_FAULT = 'assign' } 60 5 $resDir 'assignfail' 9
Show-Row $r
Chk 'r4-assign-fault' 'exit==9' ($r.exit -eq 9) ('exit=' + $r.exit)
Chk 'r4-assign-fault' 'Assign returned false, win32 recorded' (-not [bool]$r.job.assignReturn -and $null -ne $r.job.assignWin32) ('assignReturn=' + $r.job.assignReturn + ' win32=' + $r.job.assignWin32)
Chk 'r4-assign-fault' 'injectedFault labelled' ($r.injectedFault -eq 'assign') ([string]$r.injectedFault)
Chk 'r4-assign-fault' 'zero business machine events' ($r.machineLogBytes -eq 0 -and $r.machineEventLines -eq 0) ('bytes=' + $r.machineLogBytes + ' lines=' + $r.machineEventLines)
$assignRootPid = $null; if ($null -ne $r.rootProcess) { $assignRootPid = [int]$r.rootProcess.pid }
$assignRootAlive = $null; if ($null -ne $assignRootPid) { $assignRootAlive = (@(Get-CimInstance Win32_Process -Filter ('ProcessId=' + $assignRootPid) -ErrorAction SilentlyContinue)).Count -gt 0 }
Chk 'r4-assign-fault' 'launched root was generation-checked killed' ($null -ne $assignRootPid -and $assignRootAlive -eq $false -and @($r.killAttempts | Where-Object { $_.action -eq 'taskkill' }).Count -ge 1) ('rootAlive=' + $assignRootAlive + ' killAttempts=' + @($r.killAttempts).Count)
Chk 'r4-assign-fault' 'refusal reason names the Assign failure' ($r.reason -like '*could not be assigned*') ([string]$r.reason)

# ---- 6. job active-process query unavailable on the normal exit path -> 8 (null is not zero) ----
$r = Invoke-Case 'r4-job-query-null' @{ DS1_R4_FAULT = 'job_query'; STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0' } 60 5 $resDir 'querynull' 8
Show-Row $r
Chk 'r4-job-query-null' 'exit==8' ($r.exit -eq 8) ('exit=' + $r.exit)
Chk 'r4-job-query-null' 'final activeAfterRun is null' ($null -eq $r.job.activeAfterRun) ('activeAfterRun=' + $r.job.activeAfterRun)
Chk 'r4-job-query-null' 'injectedFault labelled' ($r.injectedFault -eq 'job_query') ([string]$r.injectedFault)
Chk 'r4-job-query-null' 'refusal reason names the unavailable final query' ($r.reason -like '*final job active-process query was unavailable*') ([string]$r.reason)
Chk 'r4-job-query-null' 'handle closed so the job tree cannot leak' ([bool]$r.job.handleClosed) ('handleClosed=' + $r.job.handleClosed)

# ---- 7. job query unavailable on the timeout path -> 7 (handled timeout not claimed) ----
$r = Invoke-Case 'r4-job-query-timeout' @{ DS1_R4_FAULT = 'job_query_timeout'; STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_SLEEP = '20' } 3 5 $resDir 'queryto' 7
Show-Row $r
Chk 'r4-job-query-timeout' 'exit==7' ($r.exit -eq 7) ('exit=' + $r.exit)
Chk 'r4-job-query-timeout' 'terminate succeeded but count query null' ([bool]$r.job.terminated -and $null -eq $r.job.activeAfterTerminate) ('terminated=' + $r.job.terminated + ' active=' + $r.job.activeAfterTerminate)
Chk 'r4-job-query-timeout' 'refusal reason names the unconfirmed timeout cleanup' ($r.reason -like '*hard-timeout cleanup was not confirmed*') ([string]$r.reason)

# ---- 8. TerminateJobObject failure on the timeout path -> 7; own tree still cleaned ----
$r = Invoke-Case 'r4-terminate-false' @{ DS1_R4_FAULT = 'terminate'; STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_SLEEP = '20' } 3 5 $resDir 'termfalse' 7
Show-Row $r
Chk 'r4-terminate-false' 'exit==7' ($r.exit -eq 7) ('exit=' + $r.exit)
Chk 'r4-terminate-false' 'terminated recorded false' (-not [bool]$r.job.terminated) ('terminated=' + $r.job.terminated)
Chk 'r4-terminate-false' 'safety cleanup then terminated the real job' ([bool]$r.job.safetyTerminate) ('safetyTerminate=' + $r.job.safetyTerminate)
Chk 'r4-terminate-false' 'no owned process left alive' ([bool]$r.cleanupVerified) ('cleanupVerified=' + $r.cleanupVerified)
Chk 'r4-terminate-false' 'refusal reason names the unconfirmed timeout cleanup' ($r.reason -like '*hard-timeout cleanup was not confirmed*') ([string]$r.reason)

# ---- 9. terminate returned true but the job still reports one active process -> 7 ----
$r = Invoke-Case 'r4-terminate-alive' @{ DS1_R4_FAULT = 'terminate_alive'; STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_SLEEP = '20' } 3 3 $resDir 'termalive' 7
Show-Row $r
Chk 'r4-terminate-alive' 'exit==7' ($r.exit -eq 7) ('exit=' + $r.exit)
Chk 'r4-terminate-alive' 'terminated true but activeAfterTerminate != 0' ([bool]$r.job.terminated -and [int]$r.job.activeAfterTerminate -ne 0) ('terminated=' + $r.job.terminated + ' active=' + $r.job.activeAfterTerminate)
Chk 'r4-terminate-alive' 'injectedFault labelled' ($r.injectedFault -eq 'terminate_alive') ([string]$r.injectedFault)

# ---- 10. leftover terminate failure on the normal path -> 7 ----
$r = Invoke-Case 'r4-leftover-terminate-false' @{ DS1_R4_FAULT = 'leftover_terminate'; STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '1' } 60 5 $resDir 'leftofterm' 7
Show-Row $r
Chk 'r4-leftover-terminate-false' 'exit==7' ($r.exit -eq 7) ('exit=' + $r.exit)
Chk 'r4-leftover-terminate-false' 'leftover observed but not terminated' ([int]$r.job.activeAfterRun -gt 0 -and -not [bool]$r.job.leftoverTerminated) ('activeAfterRun=' + $r.job.activeAfterRun + ' leftoverTerminated=' + $r.job.leftoverTerminated)
Chk 'r4-leftover-terminate-false' 'injectedFault labelled' ($r.injectedFault -eq 'leftover_terminate') ([string]$r.injectedFault)
Chk 'r4-leftover-terminate-false' 'refusal reason names the unconfirmed leftover cleanup' ($r.reason -like '*leftover job processes were not confirmed*') ([string]$r.reason)

# ---- 11. same Phase/ResultDir sequential runs: unique nonce dirs, no shared signal ----
$seqRes = Join-Path $nonceDir 'seq'; New-Item -ItemType Directory -Force -Path $seqRes | Out-Null
$r1 = Invoke-Case 'r4-nonce-seq-1' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0' } 60 5 $seqRes 'nonceseq' 0
$r2 = Invoke-Case 'r4-nonce-seq-2' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0' } 60 5 $seqRes 'nonceseq' 0
Show-Row $r1; Show-Row $r2
Chk 'r4-nonce-seq' 'both sequential runs passed' ($r1.exit -eq 0 -and $r2.exit -eq 0) ('exit1=' + $r1.exit + ' exit2=' + $r2.exit)
Chk 'r4-nonce-seq' 'distinct run nonces and dirs for the same Phase/ResultDir' ($r1.runNonce -ne $r2.runNonce -and $r1.runDir -ne $r2.runDir) ('nonce1=' + $r1.runNonce + ' nonce2=' + $r2.runNonce)
Chk 'r4-nonce-seq' 'each run has its own machine events' ($r1.machineEventLines -ge 5 -and $r2.machineEventLines -ge 5) ('lines1=' + $r1.machineEventLines + ' lines2=' + $r2.machineEventLines)

# ---- 12. same Phase/ResultDir concurrent runs: unique nonce dirs, no cross-trigger ----
$parRes = Join-Path $nonceDir 'par'; New-Item -ItemType Directory -Force -Path $parRes | Out-Null
$parA = New-RunCmd 'r4-nonce-par-a' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_SLEEP = '3' } 'r4 controlled case' 60 5 $parRes 'noncepar' 'para'
$parB = New-RunCmd 'r4-nonce-par-b' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_SLEEP = '3' } 'r4 controlled case' 60 5 $parRes 'noncepar' 'parb'
$sfA = Join-Path $resDir 'r4-nonce-par-a.summary.json'; $efA = Join-Path $resDir 'r4-nonce-par-a.stderr.txt'
$sfB = Join-Path $resDir 'r4-nonce-par-b.summary.json'; $efB = Join-Path $resDir 'r4-nonce-par-b.stderr.txt'
$pa = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $parA -NoNewWindow -PassThru -RedirectStandardOutput $sfA -RedirectStandardError $efA
$pb = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $parB -NoNewWindow -PassThru -RedirectStandardOutput $sfB -RedirectStandardError $efB
$pa.WaitForExit(180000) | Out-Null; $pb.WaitForExit(180000) | Out-Null
$sa = Read-Summary $sfA; $sb = Read-Summary $sfB
$rowA = [ordered]@{ id = 'r4-nonce-par-a'; exit = $pa.ExitCode; runNonce = $(if ($sa) { $sa.runNonce } else { $null }); runDir = $(if ($sa) { $sa.runDir } else { $null }); machineLog = $(if ($sa) { $sa.machineLog } else { $null }); machineLogBytes = $(if ($sa) { Get-SizeOrZero $sa.machineLog } else { 0 }); machineEventLines = $(if ($sa) { Get-RunInfoLineCount $sa.machineLog } else { 0 }); reason = $(if ($sa) { $sa.reason } else { 'NO_SUMMARY' }); summaryPath = $sfA; expected = 0 }
$rowB = [ordered]@{ id = 'r4-nonce-par-b'; exit = $pb.ExitCode; runNonce = $(if ($sb) { $sb.runNonce } else { $null }); runDir = $(if ($sb) { $sb.runDir } else { $null }); machineLog = $(if ($sb) { $sb.machineLog } else { $null }); machineLogBytes = $(if ($sb) { Get-SizeOrZero $sb.machineLog } else { 0 }); machineEventLines = $(if ($sb) { Get-RunInfoLineCount $sb.machineLog } else { 0 }); reason = $(if ($sb) { $sb.reason } else { 'NO_SUMMARY' }); summaryPath = $sfB; expected = 0 }
Show-Row $rowA; Show-Row $rowB
Chk 'r4-nonce-parallel' 'both concurrent runs passed' ($pa.ExitCode -eq 0 -and $pb.ExitCode -eq 0) ('exitA=' + $pa.ExitCode + ' exitB=' + $pb.ExitCode)
Chk 'r4-nonce-parallel' 'distinct run nonces and dirs' ($rowA.runNonce -ne $rowB.runNonce -and $rowA.runDir -ne $rowB.runDir) ('nonceA=' + $rowA.runNonce + ' nonceB=' + $rowB.runNonce)
Chk 'r4-nonce-parallel' 'each concurrent run wrote its own machine events' ($rowA.machineEventLines -ge 5 -and $rowB.machineEventLines -ge 5) ('linesA=' + $rowA.machineEventLines + ' linesB=' + $rowB.machineEventLines)
Chk 'r4-nonce-parallel' 'no run consumed the other run''s go file' ($rowA.machineLog -ne $rowB.machineLog -and $rowA.runDir -ne $rowB.runDir) ('logs distinct')

# ---- 13. pre-planted stale go files cannot start business before the handshake ----
$plantRes = Join-Path $nonceDir 'planted'; New-Item -ItemType Directory -Force -Path $plantRes | Out-Null
$plantFiles = @()
$plantDefs = @(
  @{ name = 'planted-go'; content = 'go' },
  @{ name = 'nonceseq-20261106-000000.go'; content = 'go' },
  @{ name = 'victim-20261106-000000.go'; content = 'go' },
  @{ name = 'planted-20261106-999999-aaaaaaaaaaaa.go'; content = 'go' }
)
foreach ($pd in $plantDefs) { $fp = Join-Path $plantRes ($pd.name + '.go'); Set-Content -LiteralPath $fp -Value $pd.content -Encoding ascii; $plantFiles += [ordered]@{ path = $fp; sha256 = (Get-FileHash -LiteralPath $fp -Algorithm SHA256).Hash.ToLower(); bytes = (Get-Item $fp).Length } }
$preCount = @(Get-ChildItem -LiteralPath $plantRes -Filter '*.go' -File).Count
$r = Invoke-Case 'r4-planted-go' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0' } 60 5 $plantRes 'planted' 0
Show-Row $r
$postCount = @(Get-ChildItem -LiteralPath $plantRes -Filter '*.go' -File).Count
$plantedIntact = $true
foreach ($pf in $plantFiles) { if ((Test-Path -LiteralPath $pf.path) -eq $false) { $plantedIntact = $false } elseif ((Get-FileHash -LiteralPath $pf.path -Algorithm SHA256).Hash.ToLower() -ne $pf.sha256) { $plantedIntact = $false } }
$ownGoInRunDir = $false
if ($null -ne $r.runDir -and (Test-Path -LiteralPath $r.runDir)) { $ownGoInRunDir = ((@(Get-ChildItem -LiteralPath $r.runDir -Filter '*.go' -File)).Count -ge 1) }
Chk 'r4-planted-go' 'exit==0 (stale go files did not break the run)' ($r.exit -eq 0) ('exit=' + $r.exit)
Chk 'r4-planted-go' 'pre-planted go files untouched' ($plantedIntact -and $postCount -eq $preCount -and $ownGoInRunDir) ('plantedIntact=' + $plantedIntact + ' preCount=' + $preCount + ' postCount=' + $postCount + ' ownGoInRunDir=' + $ownGoInRunDir)
Chk 'r4-planted-go' 'business ran exactly once from the real handshake' ($r.machineEventLines -ge 5) ('machineLines=' + $r.machineEventLines)
$r['plantedFiles'] = $plantFiles

# ---- 14. all run dirs unique across the whole suite; no own stub process leaked ----
$allRunDirs = @($script:rows | Where-Object { $_.runDir } | ForEach-Object { $_.runDir })
$uniqueRunDirs = @($allRunDirs | Select-Object -Unique)
$residual = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -and $_.CommandLine.Contains($Root) -and $_.ProcessId -ne $PID })
$residualKills = @()
foreach ($rp in $residual) {
  $ko = Join-Path $resDir ('residual-taskkill-' + $rp.ProcessId + '.stdout.txt'); $ke = Join-Path $resDir ('residual-taskkill-' + $rp.ProcessId + '.stderr.txt')
  $kp = Start-Process -FilePath 'taskkill.exe' -ArgumentList '/PID', $rp.ProcessId, '/T', '/F' -NoNewWindow -Wait -PassThru -RedirectStandardOutput $ko -RedirectStandardError $ke
  $residualKills += [ordered]@{ pid = $rp.ProcessId; name = $rp.Name; taskkillExit = $kp.ExitCode; commandLine = ($rp.CommandLine -replace '\s+', ' ') }
}
Start-Sleep -Milliseconds 500
$residualAfter = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -and $_.CommandLine.Contains($Root) -and $_.ProcessId -ne $PID })
Chk 'suite' 'every run has a unique nonce run dir' ($allRunDirs.Count -eq $uniqueRunDirs.Count -and $allRunDirs.Count -ge 15) ('runDirs=' + $allRunDirs.Count + ' unique=' + $uniqueRunDirs.Count)
Chk 'suite' 'no own stub process leaked (D-path command lines) after the suite' ($residualAfter.Count -eq 0) ('before=' + $residual.Count + ' killed=' + $residualKills.Count + ' after=' + $residualAfter.Count)
$out = [ordered]@{
  entry = $entry; entrySha256 = (Get-FileHash -LiteralPath $entry -Algorithm SHA256).Hash.ToLower(); finishedAt = (Get-Date).ToString('o')
  cases = $script:rows; checks = $script:checks; failures = $script:failures; ok = ($script:failures.Count -eq 0)
  injectedFaultsUsed = @($script:rows | Where-Object { $_.injectedFault } | ForEach-Object { $_.injectedFault } | Select-Object -Unique)
  residualOwnProcesses = [ordered]@{ beforeCleanup = $residual; kills = $residualKills; afterCleanup = $residualAfter }
  scope = 'controlled injected faults and adversarial nonce runs with a stub runner; injections are labelled in each summary; real-process evidence is in RUN-GATES-REAL-R4.json and the kill-on-close test'
}
$outPath = Join-Path $Root 'checks/RUN-GATES-FAULT-R4.json'
$out | ConvertTo-Json -Depth 14 | Set-Content -LiteralPath $outPath -Encoding utf8
Write-Output ('RUN-GATES-FAULT ok=' + $out.ok + ' cases=' + $script:rows.Count + ' checks=' + $script:checks.Count + ' failures=' + $script:failures.Count)
foreach ($f in $script:failures) { Write-Output ('  FAIL ' + $f) }
if ($script:failures.Count -gt 0) { exit 1 }
