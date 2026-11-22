param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R3-20261106-113548')
$ErrorActionPreference = 'Stop'
$entry = Join-Path $Root 'entry\Run-IsolatedHostCase-R3.ps1'
$appDir = Join-Path $Root 'repo\app'
$probes = Join-Path $Root 'probes'
$resDir = Join-Path $Root 'checks\gates'
$leafDir = Join-Path $Root 'checks\leaf'
$obsDir = Join-Path $Root 'checks\write-observation'
foreach ($d in @($resDir, $leafDir, $obsDir)) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
$realTest = 'test/host/leader_settings_closeout_test.dart'
$results = @()

function New-RunCmd([string]$id, [hashtable]$envMap, [string]$runner, [string]$name, [int]$hardSec, [string]$phase) {
  $cmd = Join-Path $Root ('ops\gate-' + $id + '.cmd')
  $lines = @('@echo off')
  $lines += 'set "DS1_CLOSEOUT_ROOT=' + $Root + '"'
  $lines += 'set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"'
  $lines += 'set "DS1_CLOSEOUT_PHASE=' + $phase + '"'
  $lines += 'set "DS1_ISO_ROOT=' + (Join-Path $Root 'iso') + '"'
  foreach ($k in $envMap.Keys) { $lines += ('set "' + $k + '=' + $envMap[$k] + '"') }
  $lines += ('pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "{2}" -NamePattern "{3}" -Phase {4} -HardTimeoutSec {5} -CleanupGraceSec 10 -ResultDir "{6}" -RunnerPath "{7}"' -f $entry, $appDir, $realTest, $name, $phase, $hardSec, $resDir, $runner)
  $lines += 'exit /b %errorlevel%'
  Set-Content -LiteralPath $cmd -Value $lines -Encoding ascii
  return $cmd
}
function Run-Case([string]$id, [hashtable]$envMap, [string]$runner, [string]$name, [int]$hardSec) {
  $summaryFile = Join-Path $resDir ($id + '.summary.json')
  $errFile = Join-Path $resDir ($id + '.entry-stderr.txt')
  $cmd = New-RunCmd $id $envMap $runner $name $hardSec $id
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c',$cmd -NoNewWindow -Wait -PassThru -RedirectStandardOutput $summaryFile -RedirectStandardError $errFile
  $sw.Stop()
  $summary = $null
  try { $summary = Get-Content -LiteralPath $summaryFile -Raw | ConvertFrom-Json } catch { }
  return [ordered]@{ id = $id; exit = $p.ExitCode; wallSeconds = [math]::Round($sw.Elapsed.TotalSeconds,3); summary = $summary; summaryPath = $summaryFile; stderrPath = $errFile }
}
function Report([hashtable]$r, [int]$expected) {
  $r['expected'] = $expected
  $r['match'] = ($r.exit -eq $expected)
  return $r
}
function Show-Result([hashtable]$r) {
  $reason = 'NO_SUMMARY'; if ($r.summary) { $reason = $r.summary.reason }
  Write-Host ('{0,-26} exit={1,-4} expected={2,-4} match={3,-6} {4}' -f $r.id, $r.exit, $r['expected'], $r['match'], $reason)
}
function Get-LeafPid([string]$logPath) {
  if (-not (Test-Path -LiteralPath $logPath)) { return $null }
  $pids = @(Get-Content -LiteralPath $logPath | Where-Object { $_ -match 'pid=(\d+)' })
  if ($pids.Count -eq 0) { return $null }
  $last = $pids[$pids.Count - 1]
  if ($last -match 'pid=(\d+)') { return [int]$Matches[1] }
  return $null
}
function Test-PidAlive([int]$procId) {
  $row = @(Get-CimInstance Win32_Process -Filter ('ProcessId=' + $procId) -ErrorAction SilentlyContinue)
  return ($row.Count -gt 0)
}

# ---- 1. real asset victim (regression, original 120 s gate untouched) ----
$victim = Run-Case 'r3-real-victim' @{} 'F:\flutter-sdk\bin\flutter.bat' 'first save fails closed if bundled runtime cannot be prepared' 180
$r = Report $victim 0; $results += $r; Show-Result $r

# ---- 2. controlled stubs: root exit 99 / root exit 0 / cleanup fault / query fault / leftover leak ----
$stubEvents = Join-Path $probes 'stub-events.cmd'
$root99 = Run-Case 'r3-root-exit-99' @{ STUB_CASE = 'r3 controlled case'; STUB_EXIT = '99'; STUB_LEAK = '0' } $stubEvents 'r3 controlled case' 60
$r = Report $root99 6; $results += $r; Show-Result $r
$root0 = Run-Case 'r3-root-exit-0' @{ STUB_CASE = 'r3 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0' } $stubEvents 'r3 controlled case' 60
$r = Report $root0 0; $results += $r; Show-Result $r
$cleanupFault = Run-Case 'r3-cleanup-fault' @{ STUB_CASE = 'r3 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0'; DS1_R2_FAULT = 'cleanup_verification' } $stubEvents 'r3 controlled case' 60
$r = Report $cleanupFault 7; $results += $r; Show-Result $r
$queryFault = Run-Case 'r3-process-query-fault' @{ STUB_CASE = 'r3 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0'; DS1_R2_FAULT = 'process_query' } $stubEvents 'r3 controlled case' 60
$r = Report $queryFault 8; $results += $r; Show-Result $r
$leak = Run-Case 'r3-leftover-leak' @{ STUB_CASE = 'r3 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '1' } $stubEvents 'r3 controlled case' 60
$r = Report $leak 0; $results += $r; Show-Result $r

# ---- 3. short-lived intermediate parent with the job object ----
$jobLeafLog = Join-Path $leafDir 'r3-shortparent-job.log'
if (Test-Path -LiteralPath $jobLeafLog) { Remove-Item -LiteralPath $jobLeafLog -Force }
$stubShortTemplate = Get-Content -LiteralPath (Join-Path $probes 'stub-short-parent.cmd') -Raw
$stubShortJob = Join-Path $probes 'stub-short-parent-job.cmd'
$stubShortTemplate.Replace('__LEAFLOG__', $jobLeafLog).Replace('__PROBES__', $probes) | Set-Content -LiteralPath $stubShortJob -Encoding ascii
$shortJob = Run-Case 'r3-shortparent-job' @{ STUB_CASE = 'r3 controlled case'; STUB_EXIT = '0' } $stubShortJob 'r3 controlled case' 4
$r = Report $shortJob 124; $results += $r; Show-Result $r
$leafPidJob = Get-LeafPid $jobLeafLog
$leafAliveJob = $null
if ($null -ne $leafPidJob) { $leafAliveJob = Test-PidAlive $leafPidJob }
$snapA = $null; $snapB = $null
if (Test-Path -LiteralPath $jobLeafLog) {
  $snapA = (Get-FileHash -Algorithm SHA256 -LiteralPath $jobLeafLog).Hash + '|' + (Get-Item -LiteralPath $jobLeafLog).Length
  Copy-Item -LiteralPath $jobLeafLog -Destination (Join-Path $obsDir 'shortparent-job-at-exit.log') -Force
}
Start-Sleep -Seconds 8
if (Test-Path -LiteralPath $jobLeafLog) {
  $snapB = (Get-FileHash -Algorithm SHA256 -LiteralPath $jobLeafLog).Hash + '|' + (Get-Item -LiteralPath $jobLeafLog).Length
  Copy-Item -LiteralPath $jobLeafLog -Destination (Join-Path $obsDir 'shortparent-job-plus8s.log') -Force
}
$shortJob['leaf'] = [ordered]@{ log = $jobLeafLog; pid = $leafPidJob; aliveAfter = $leafAliveJob; atExit = $snapA; plus8s = $snapB; noWritesAfter = ($snapA -eq $snapB); sampledAtExit = (Get-Date).ToString('o') }
Write-Output ('   leaf pid={0} aliveAfter={1} noWritesAfter={2}' -f $leafPidJob, $leafAliveJob, ($snapA -eq $snapB))

# ---- 4. same scenario with the job disabled: must refuse, not claim ----
$treeLeafLog = Join-Path $leafDir 'r3-shortparent-treeonly.log'
if (Test-Path -LiteralPath $treeLeafLog) { Remove-Item -LiteralPath $treeLeafLog -Force }
$stubShortTree = Join-Path $probes 'stub-short-parent-treeonly.cmd'
$stubShortTemplate.Replace('__LEAFLOG__', $treeLeafLog).Replace('__PROBES__', $probes) | Set-Content -LiteralPath $stubShortTree -Encoding ascii
$shortTree = Run-Case 'r3-shortparent-treeonly' @{ STUB_CASE = 'r3 controlled case'; STUB_EXIT = '0'; DS1_R2_DISABLE_JOB = '1'; DS1_R3_ALLOW_TREE_ONLY = '1' } $stubShortTree 'r3 controlled case' 4
$r = Report $shortTree 9; $results += $r; Show-Result $r
$leafPidTree = Get-LeafPid $treeLeafLog
$leafAliveTree = $null
if ($null -ne $leafPidTree) { $leafAliveTree = Test-PidAlive $leafPidTree }
$shortTree['leaf'] = [ordered]@{ log = $treeLeafLog; pid = $leafPidTree; aliveAfter = $leafAliveTree }
Write-Output ('   tree-only leaf pid={0} aliveAfter={1} (refusal expected while it survives)' -f $leafPidTree, $leafAliveTree)
if ($leafAliveTree) {
  $killOut = Join-Path $resDir 'treeonly-leaf-kill.txt'
  $kp = Start-Process -FilePath 'taskkill.exe' -ArgumentList '/PID', $leafPidTree, '/F' -NoNewWindow -Wait -PassThru -RedirectStandardOutput $killOut -RedirectStandardError ($killOut + '.err')
  Start-Sleep -Milliseconds 500
  $shortTree['leaf']['killedByDriver'] = $true
  $shortTree['leaf']['taskkillExit'] = $kp.ExitCode
  $shortTree['leaf']['aliveAfterDriverCleanup'] = (Test-PidAlive $leafPidTree)
  Write-Output ('   driver cleaned the refused leaf: taskkillExit={0} alive={1}' -f $kp.ExitCode, $shortTree['leaf']['aliveAfterDriverCleanup'])
}

[ordered]@{ cases = $results; leafObservations = [ordered]@{ shortparentJob = $shortJob.leaf; shortparentTreeOnly = $shortTree.leaf } } |
  ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $Root 'checks\GATE-MATRIX-R3.json') -Encoding utf8
Write-Output 'WROTE checks/GATE-MATRIX-R3.json'