# DS1-R4: real-process gate matrix on the final entry bytes.
# Part A: the original eight R2 gate scenarios (same ids and expected exits).
# Part B: R3 matrix real-process regressions (nonzero root, leftover leak, cleanup/query fault, short parent).
param([Parameter(Mandatory)][string]$Root)
$ErrorActionPreference = 'Stop'
$suiteStartedAt = [DateTimeOffset]::Now
$suiteClock = [Diagnostics.Stopwatch]::StartNew()
$entry = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$appDir = Join-Path $Root 'repo/app'
$probes = Join-Path $Root 'probes'
$resDir = Join-Path $Root 'checks/gates-real'
$leafDir = Join-Path $Root 'checks/leaf'
$obsDir = Join-Path $Root 'checks/write-observation'
$iso = Join-Path $Root 'iso'
foreach ($d in @($resDir, $leafDir, $obsDir, $iso, (Join-Path $Root 'ops'))) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
$script:checks = @(); $script:failures = @(); $script:rows = @()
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
function Read-Summary([string]$path) {
  $raw = Read-Squash $path
  if ($raw -eq '') { return $null }
  try { return ($raw | ConvertFrom-Json) } catch { return $null }
}
function Get-FileSizeOrZero([string]$path) {
  if ([string]::IsNullOrWhiteSpace($path)) { return 0 }
  if (-not (Test-Path -LiteralPath $path)) { return 0 }
  return [int64](Get-Item -LiteralPath $path).Length
}
function New-RunCmd([string]$id, [hashtable]$envMap, [string]$runner, [string]$testFile, [string]$name, [int]$hardSec, [string]$phase, [int]$grace, [string]$resultDir) {
  $cmd = Join-Path $Root ('ops/gate-' + $id + '.cmd')
  $lines = @('@echo off')
  $lines += 'set "DS1_CLOSEOUT_ROOT=' + $Root + '"'
  $lines += 'set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"'
  $lines += 'set "DS1_CLOSEOUT_PHASE=' + $phase + '"'
  $lines += 'set "DS1_ISO_ROOT=' + $iso + '"'
  foreach ($k in $envMap.Keys) { $lines += ('set "' + $k + '=' + $envMap[$k] + '"') }
  $lines += ('pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "{2}" -NamePattern "{3}" -Phase {4} -HardTimeoutSec {5} -CleanupGraceSec {6} -ResultDir "{7}" -RunnerPath "{8}"' -f $entry, $appDir, $testFile, $name, $phase, $hardSec, $grace, $resultDir, $runner)
  $lines += 'exit /b %errorlevel%'
  Set-Content -LiteralPath $cmd -Value $lines -Encoding ascii
  return $cmd
}
function Invoke-Case([string]$id, [string]$testFile, [string]$name, [int]$hardSec, [string]$runner, [string]$phase, [hashtable]$envMap, [int]$grace, [string]$resultDir) {
  if ($null -eq $envMap) { $envMap = @{} }
  $cmd = New-RunCmd $id $envMap $runner $testFile $name $hardSec $phase $grace $resultDir
  $summaryFile = Join-Path $resDir ($id + '.summary.json')
  $errFile = Join-Path $resDir ($id + '.entry-stderr.txt')
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $cmd -NoNewWindow -Wait -PassThru -RedirectStandardOutput $summaryFile -RedirectStandardError $errFile
  $sw.Stop()
  $s = Read-Summary $summaryFile
  return [ordered]@{ id = $id; exit = $p.ExitCode; wallSeconds = [math]::Round($sw.Elapsed.TotalSeconds, 3); summary = $s; summaryPath = $summaryFile; stderrPath = $errFile; cmdPath = $cmd; stderrTail = (Read-Squash $errFile) }
}
function Get-LeafPid([string]$logPath) {
  if (-not (Test-Path -LiteralPath $logPath)) { return $null }
  $line = @(Get-Content -LiteralPath $logPath | Where-Object { $_ -match 'pid=(\d+)' } | Select-Object -Last 1)
  if ($line.Count -eq 0) { return $null }
  if ($line[0] -match 'pid=(\d+)') { return [int]$Matches[1] }
  return $null
}
function Test-PidAlive([int]$procId) {
  $row = @(Get-CimInstance Win32_Process -Filter ('ProcessId=' + $procId) -ErrorAction SilentlyContinue)
  return ($row.Count -gt 0)
}
function Get-Row([string]$id, $r) {
  $s = $r.summary
  return [ordered]@{
    id = $id; exit = $r.exit; wallSeconds = $r.wallSeconds; summaryPath = $r.summaryPath; stderrPath = $r.stderrPath; cmdPath = $r.cmdPath
    reason = $(if ($s) { $s.reason } else { 'NO_SUMMARY' })
    exitCode = $(if ($s) { $s.exitCode } else { $null })
    caseCount = $(if ($s) { $s.gates.caseCount } else { $null })
    cleanupVerified = $(if ($s) { $s.cleanupVerified } else { $null })
    controlScope = $(if ($s) { $s.gates.controlScope } else { $null })
    job = $(if ($s) { $s.job } else { $null })
    machineLog = $(if ($s) { $s.machineLog } else { $null })
    machineLogBytes = $(if ($s) { Get-FileSizeOrZero $s.machineLog } else { 0 })
    machineDoneSeen = $(if ($s) { $s.machineDoneSeen } else { $null })
    machineSuccess = $(if ($s) { $s.machineSuccess } else { $null })
    injectedFault = $(if ($s) { $s.injectedFault } else { $null })
    observationFailed = $(if ($s) { $s.observationFailed } else { $null })
    exitValue = $(if ($s) { $s.exit } else { $null })
    handles = $(if ($s) { $s.handles } else { $null })
  }
}
$realTest = 'test/host/leader_settings_closeout_test.dart'
$failTest = 'test/host/r2_gate_fail_test.dart'
$dupTest = 'test/host/r2_gate_duplicate_name_test.dart'
$missingDoneTest = 'test/host/r2_gate_missing_done_test.dart'
$slowTest = 'test/host/r2_gate_hard_timeout_test.dart'
$flutter = 'F:\flutter-sdk\bin\flutter.bat'

# Leader scope: Part A deliberately NOT RUN.
# ---- B1 real nonzero root via controlled stub (machine events say success) ----
$stubEvents = Join-Path $probes 'stub-events.cmd'
$r = Invoke-Case 'r4-root-exit-99' $realTest 'r4 controlled case' 60 $stubEvents 'root99' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '99'; STUB_LEAK = '0' } 10 $resDir
$x = Get-Row 'r4-root-exit-99' $r; $script:rows += $x
Chk 'r4-root-exit-99' 'exit==6' ($r.exit -eq 6) ('exit=' + $r.exit)
Chk 'r4-root-exit-99' 'machine success true but root exit recorded 99' ([bool]$r.summary.machineSuccess -and [int]$r.summary.exit -eq 99) ('machineSuccess=' + $r.summary.machineSuccess + ' rootExit=' + $r.summary.exit)

# ---- B2 same stub with root exit 0 -> pass ----
$r = Invoke-Case 'r4-root-exit-0' $realTest 'r4 controlled case' 60 $stubEvents 'root0' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0' } 10 $resDir
$x = Get-Row 'r4-root-exit-0' $r; $script:rows += $x
Chk 'r4-root-exit-0' 'exit==0' ($r.exit -eq 0) ('exit=' + $r.exit)
Chk 'r4-root-exit-0' 'cleanupVerified' ([bool]$r.summary.cleanupVerified) ('cleanupVerified=' + $r.summary.cleanupVerified)

# ---- B3 leftover leak: root exits, own child stays; job terminate then final count 0 ----
$r = Invoke-Case 'r4-leftover-leak' $realTest 'r4 controlled case' 60 $stubEvents 'leak' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '1' } 10 $resDir
$x = Get-Row 'r4-leftover-leak' $r; $script:rows += $x
Chk 'r4-leftover-leak' 'exit==0' ($r.exit -eq 0) ('exit=' + $r.exit)
Chk 'r4-leftover-leak' 'activeAfterRun==1 observed' ([int]$r.summary.job.activeAfterRun -eq 1) ('activeAfterRun=' + $r.summary.job.activeAfterRun)
Chk 'r4-leftover-leak' 'leftover Terminate returned true' ([bool]$r.summary.job.leftoverTerminated) ('leftoverTerminated=' + $r.summary.job.leftoverTerminated)
Chk 'r4-leftover-leak' 'activeAfterLeftoverCleanup==0' ([int]$r.summary.job.activeAfterLeftoverCleanup -eq 0) ('active=' + $r.summary.job.activeAfterLeftoverCleanup)

# ---- B4 injected cleanup-verification fault -> 7 ----
$r = Invoke-Case 'r4-cleanup-fault' $realTest 'r4 controlled case' 60 $stubEvents 'cleanupfault' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0'; DS1_R2_FAULT = 'cleanup_verification' } 10 $resDir
$x = Get-Row 'r4-cleanup-fault' $r; $script:rows += $x
Chk 'r4-cleanup-fault' 'exit==7' ($r.exit -eq 7) ('exit=' + $r.exit)
Chk 'r4-cleanup-fault' 'injectedFault labelled' ($r.summary.injectedFault -eq 'cleanup_verification') ([string]$r.summary.injectedFault)
Chk 'r4-cleanup-fault' 'cleanupVerified false' (-not [bool]$r.summary.cleanupVerified) ('cleanupVerified=' + $r.summary.cleanupVerified)

# ---- B5 injected process-query fault -> 8 ----
$r = Invoke-Case 'r4-process-query-fault' $realTest 'r4 controlled case' 60 $stubEvents 'queryfault' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0'; DS1_R2_FAULT = 'process_query' } 10 $resDir
$x = Get-Row 'r4-process-query-fault' $r; $script:rows += $x
Chk 'r4-process-query-fault' 'exit==8' ($r.exit -eq 8) ('exit=' + $r.exit)
Chk 'r4-process-query-fault' 'observationFailed' ([bool]$r.summary.observationFailed) ('observationFailed=' + $r.summary.observationFailed)
Chk 'r4-process-query-fault' 'job handle closed' ([bool]$r.summary.job.handleClosed) ('handleClosed=' + $r.summary.job.handleClosed)

# ---- B6 short-lived intermediate parent with the job: timeout must terminate the whole tree ----
$jobLeafLog = Join-Path $leafDir 'r4-shortparent-job.log'
if (Test-Path -LiteralPath $jobLeafLog) { Remove-Item -LiteralPath $jobLeafLog -Force }
$template = Get-Content -LiteralPath (Join-Path $probes 'stub-short-parent.cmd') -Raw
$stubShortJob = Join-Path $probes 'r4-stub-short-parent-job.cmd'
$template.Replace('__LEAFLOG__', $jobLeafLog).Replace('__PROBES__', $probes) | Set-Content -LiteralPath $stubShortJob -Encoding ascii
$r = Invoke-Case 'r4-shortparent-job' $realTest 'r4 controlled case' 4 $stubShortJob 'shortparent' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0' } 10 $resDir
$leafPid = Get-LeafPid $jobLeafLog
$leafAlive = $null; if ($null -ne $leafPid) { $leafAlive = Test-PidAlive $leafPid }
$snapA = $null; $snapB = $null
if (Test-Path -LiteralPath $jobLeafLog) { $snapA = (Get-FileHash -Algorithm SHA256 -LiteralPath $jobLeafLog).Hash + '|' + (Get-Item -LiteralPath $jobLeafLog).Length; Copy-Item -LiteralPath $jobLeafLog -Destination (Join-Path $obsDir 'r4-shortparent-at-exit.log') -Force }
Start-Sleep -Seconds 8
if (Test-Path -LiteralPath $jobLeafLog) { $snapB = (Get-FileHash -Algorithm SHA256 -LiteralPath $jobLeafLog).Hash + '|' + (Get-Item -LiteralPath $jobLeafLog).Length; Copy-Item -LiteralPath $jobLeafLog -Destination (Join-Path $obsDir 'r4-shortparent-plus8s.log') -Force }
$x = Get-Row 'r4-shortparent-job' $r; $x['leaf'] = [ordered]@{ log = $jobLeafLog; pid = $leafPid; aliveAfter = $leafAlive; atExit = $snapA; plus8s = $snapB; noWritesAfter = ($null -ne $snapA -and $snapA -eq $snapB) }; $script:rows += $x
Chk 'r4-shortparent-job' 'exit==124' ($r.exit -eq 124) ('exit=' + $r.exit)
Chk 'r4-shortparent-job' 'job terminated' ([bool]$r.summary.job.terminated) ('terminated=' + $r.summary.job.terminated)
Chk 'r4-shortparent-job' 'activeAfterTerminate==0' ([int]$r.summary.job.activeAfterTerminate -eq 0) ('active=' + $r.summary.job.activeAfterTerminate)
Chk 'r4-shortparent-job' 'leaf process dead' ($null -ne $leafPid -and $leafAlive -eq $false) ('leafPid=' + $leafPid + ' aliveAfter=' + $leafAlive)
Chk 'r4-shortparent-job' 'leaf writes stopped (+8 s identical)' ($null -ne $snapA -and $snapA -eq $snapB) ('atExit=' + $snapA + ' plus8s=' + $snapB)

# ---- B7 no-job policy: refusal BEFORE launch even with the old tree-only allow flag ----
$treeLeafLog = Join-Path $leafDir 'r4-nobody-treeonly.log'
if (Test-Path -LiteralPath $treeLeafLog) { Remove-Item -LiteralPath $treeLeafLog -Force }
$stubShortTree = Join-Path $probes 'r4-stub-short-parent-treeonly.cmd'
$template.Replace('__LEAFLOG__', $treeLeafLog).Replace('__PROBES__', $probes) | Set-Content -LiteralPath $stubShortTree -Encoding ascii
$r = Invoke-Case 'r4-nojob-refusal' $realTest 'r4 controlled case' 4 $stubShortTree 'nojob' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; DS1_R2_DISABLE_JOB = '1'; DS1_R3_ALLOW_TREE_ONLY = '1' } 10 $resDir
$x = Get-Row 'r4-nojob-refusal' $r; $script:rows += $x
Chk 'r4-nojob-refusal' 'exit==9' ($r.exit -eq 9) ('exit=' + $r.exit)
Chk 'r4-nojob-refusal' 'refused before launch, no leaf log' (-not (Test-Path -LiteralPath $treeLeafLog)) ('leafLogExists=' + (Test-Path -LiteralPath $treeLeafLog))
Chk 'r4-nojob-refusal' 'zero business machine events' ($x.machineLogBytes -eq 0) ('machineLogBytes=' + $x.machineLogBytes)
Chk 'r4-nojob-refusal' 'reason mentions disabling/tree-only' ($r.summary.reason -like '*disabled*') ([string]$r.summary.reason)

# ---- run dir uniqueness for the real-process cases (each ended run has its own nonce dir) ----
$nonceDirs = @($script:rows | Where-Object { $_.summaryPath } | ForEach-Object { Split-Path -Parent $_.summaryPath })
$expectedExits = @{'gate-empty-name'=2; 'gate-wrong-name'=3; 'gate-duplicate'=4; 'gate-failure'=1; 'gate-exit-inside-test'=1; 'gate-success-victim'=0; 'gate-external-kill'=6; 'gate-hard-timeout'=124; 'r4-root-exit-99'=6; 'r4-root-exit-0'=0; 'r4-leftover-leak'=0; 'r4-cleanup-fault'=7; 'r4-process-query-fault'=8; 'r4-shortparent-job'=124; 'r4-nojob-refusal'=9}
foreach ($row in $script:rows) { $row['expected'] = $expectedExits[$row.id] }
$outPath = Join-Path $Root 'checks/RUN-GATES-REAL-R4.json'
[ordered]@{
  entry = $entry; entrySha256 = (Get-FileHash -LiteralPath $entry -Algorithm SHA256).Hash.ToLower()
  startedAt = $suiteStartedAt.ToString('o'); finishedAt = [DateTimeOffset]::Now.ToString('o'); elapsedSeconds = $suiteClock.Elapsed.TotalSeconds
  cases = $script:rows; checks = $script:checks; failures = $script:failures
  ok = ($script:failures.Count -eq 0)
  scope = 'Leader Part B seven controlled cases only; Part A and real assets not rerun. Original source description: original eight R2 gate scenarios with their original ids and expected exits, plus real nonzero root, leftover leak, injected observation/cleanup faults and short-lived-intermediate-parent timeout; job API and exit gates are the real entry bytes'
} | ConvertTo-Json -Depth 14 | Set-Content -LiteralPath $outPath -Encoding utf8
Write-Output ('RUN-GATES-REAL ok=' + ($script:failures.Count -eq 0) + ' cases=' + $script:rows.Count + ' checks=' + $script:checks.Count + ' failures=' + $script:failures.Count)
foreach ($f in $script:failures) { Write-Output ('  FAIL ' + $f) }
if ($script:failures.Count -gt 0) { exit 1 }
