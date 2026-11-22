param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754')
$ErrorActionPreference = 'Stop'
$entry = Join-Path $Root 'entry\Run-IsolatedHostCase.ps1'
$appDir = Join-Path $Root 'repo\app'
$resDir = Join-Path $Root 'checks\entry-runs'
New-Item -ItemType Directory -Force -Path $resDir | Out-Null
$iso = Join-Path $Root 'iso'
$results = @()

function New-GateCmd([string]$id, [string]$testFile, [string]$name, [int]$hardTimeout, [string]$phase) {
  $cmd = Join-Path $Root ('ops\gate-' + $id + '.cmd')
  $l1 = '@echo off'
  $l2 = 'set "DS1_CLOSEOUT_ROOT={0}"' -f $Root
  $l3 = 'set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"'
  $l4 = 'set "DS1_CLOSEOUT_PHASE={0}"' -f $phase
  $l5 = 'set "DS1_ISO_ROOT={0}"' -f $iso
  $l6 = 'pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "{2}" -NamePattern "{3}" -Phase {4} -IsoRoot "{5}" -HardTimeoutSec {6} -CleanupGraceSec 20 -ResultDir "{7}"' -f $entry, $appDir, $testFile, $name, $phase, $iso, $hardTimeout, $resDir
  $l7 = 'exit /b %errorlevel%'
  Set-Content -LiteralPath $cmd -Value @($l1, $l2, $l3, $l4, $l5, $l6, $l7) -Encoding ascii
  return $cmd
}
function Read-Summary([string]$path) {
  try { return (Get-Content -LiteralPath $path -Raw | ConvertFrom-Json) } catch { return $null }
}
function Invoke-Entry([string]$id, [string]$testFile, [string]$name, [int]$hardTimeout, [string]$phase) {
  $summaryFile = Join-Path $resDir ($id + '.summary.json')
  $entryErr = Join-Path $resDir ($id + '.entry-stderr.txt')
  $cmd = New-GateCmd $id $testFile $name $hardTimeout $phase
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c',$cmd -NoNewWindow -Wait -PassThru -RedirectStandardOutput $summaryFile -RedirectStandardError $entryErr
  return [ordered]@{ id = $id; exit = $p.ExitCode; summary = (Read-Summary $summaryFile); stderrPath = $entryErr; summaryPath = $summaryFile }
}

$cases = @(
  @{ id = 'gate-empty-name';   file = 'test/host/r2_gate_fail_test.dart'; name = '   '; hard = 60; phase = 'empty'; expect = 2 },
  @{ id = 'gate-wrong-name';   file = 'test/host/r2_gate_fail_test.dart'; name = 'gate probe does not exist'; hard = 60; phase = 'wrong'; expect = 3 },
  @{ id = 'gate-duplicate';    file = 'test/host/r2_gate_duplicate_name_test.dart'; name = 'gate probe duplicate name'; hard = 60; phase = 'dup'; expect = 4 },
  @{ id = 'gate-failure';      file = 'test/host/r2_gate_fail_test.dart'; name = 'gate probe failing case'; hard = 60; phase = 'fail'; expect = 1 },
  @{ id = 'gate-exit-inside-test'; file = 'test/host/r2_gate_missing_done_test.dart'; name = 'gate probe missing terminal state'; hard = 60; phase = 'exitcase'; expect = 1 },
  @{ id = 'gate-success-victim'; file = 'test/host/leader_settings_closeout_test.dart'; name = 'first save fails closed if bundled runtime cannot be prepared'; hard = 180; phase = 'victim'; expect = 0 }
)
foreach ($c in $cases) {
  $r = Invoke-Entry $c.id $c.file $c.name $c.hard $c.phase
  $r['expected'] = $c.expect
  $r['match'] = ($r.exit -eq $c.expect)
  $results += $r
  $reason = 'NO_SUMMARY'
  if ($r.summary) { $reason = $r.summary.reason }
  Write-Output ('{0,-22} exit={1,-4} expected={2,-4} match={3,-5} reason={4}' -f $r.id, $r.exit, $c.expect, $r['match'], $reason)
}

# ---- missing terminal state produced by killing the runner from outside (real Flutter run) ----
$mkSummary = Join-Path $resDir 'gate-external-kill.summary.json'
$mkErr = Join-Path $resDir 'gate-external-kill.entry-stderr.txt'
$mkCmd = New-GateCmd 'gate-external-kill' 'test/host/r2_gate_hard_timeout_test.dart' 'gate probe outlives hard timeout' 120 'extkill'
Get-ChildItem -LiteralPath $resDir -Filter 'extkill-*.run-info.json' -ErrorAction SilentlyContinue | Remove-Item -Force
$mkProc = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c',$mkCmd -NoNewWindow -PassThru -RedirectStandardOutput $mkSummary -RedirectStandardError $mkErr
$runInfo = $null
for ($i = 0; $i -lt 80; $i++) {
  $f = Get-ChildItem -LiteralPath $resDir -Filter 'extkill-*.run-info.json' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1
  if ($f) { $runInfo = Get-Content -LiteralPath $f.FullName -Raw | ConvertFrom-Json; break }
  Start-Sleep -Milliseconds 250
}
$extKillAttempts = @()
if ($null -ne $runInfo) {
  Start-Sleep -Milliseconds 3500
  $rootPid = [int]$runInfo.rootPid
  $kids = @(Get-CimInstance Win32_Process | Where-Object { [int]$_.ParentProcessId -eq $rootPid })
  Write-Output ('external-kill: rootPid={0} children={1} names={2}' -f $rootPid, $kids.Count, (($kids | ForEach-Object { $_.Name }) -join ','))
  foreach ($k in $kids) {
    $outF = Join-Path $resDir ('extkill-taskkill-' + $k.ProcessId + '.stdout.txt')
    $errF = Join-Path $resDir ('extkill-taskkill-' + $k.ProcessId + '.stderr.txt')
    $kp = Start-Process -FilePath 'taskkill.exe' -ArgumentList '/PID', $k.ProcessId, '/T', '/F' -NoNewWindow -Wait -PassThru -RedirectStandardOutput $outF -RedirectStandardError $errF
    $extKillAttempts += [ordered]@{ pid = $k.ProcessId; name = $k.Name; taskkillExit = $kp.ExitCode }
  }
}
$mkProc.WaitForExit(180000) | Out-Null
$mkResult = [ordered]@{
  id = 'gate-external-kill'; exit = $mkProc.ExitCode; expected = 6
  match = ($mkProc.ExitCode -eq 6); summary = (Read-Summary $mkSummary); stderrPath = $mkErr
  externalKillAttempts = $extKillAttempts; runInfo = $runInfo
}
$results += $mkResult
$mkReason = 'NO_SUMMARY'
if ($mkResult.summary) { $mkReason = $mkResult.summary.reason }
Write-Output ('{0,-22} exit={1,-4} expected=6    match={2,-5} reason={3}' -f 'gate-external-kill', $mkResult.exit, $mkResult['match'], $mkReason)

# ---- hard timeout with an unrelated sentinel process ----
$sentinel = Start-Process -FilePath 'cmd.exe' -ArgumentList '/c','ping -n 300 127.0.0.1 > nul' -NoNewWindow -PassThru
$sentinelPid = $sentinel.Id
$sentinelStart = (Get-Process -Id $sentinelPid).StartTime
Write-Output ('sentinel pid={0} start={1}' -f $sentinelPid, $sentinelStart.ToString('o'))
$ht = Invoke-Entry 'gate-hard-timeout' 'test/host/r2_gate_hard_timeout_test.dart' 'gate probe outlives hard timeout' 3 'ht'
$ht['expected'] = 124
$ht['match'] = ($ht.exit -eq 124)
$sentinelAlive = $false; $sentinelSame = $false
try { $sp = Get-Process -Id $sentinelPid -ErrorAction Stop; $sentinelAlive = $true; $sentinelSame = ($sp.StartTime -eq $sentinelStart) } catch { }
$ht['sentinel'] = [ordered]@{ pid = $sentinelPid; aliveAfter = $sentinelAlive; sameStartTime = $sentinelSame }
$results += $ht
Write-Output ('gate-hard-timeout       exit={0} expected=124 match={1} sentinelAlive={2} sentinelSameStart={3}' -f $ht.exit, $ht['match'], $sentinelAlive, $sentinelSame)
$progress = Join-Path $iso 'hard-timeout\progress.log'
$snap1 = $null; $snap2 = $null
if (Test-Path -LiteralPath $progress) { $snap1 = (Get-FileHash -Algorithm SHA256 -LiteralPath $progress).Hash + '|' + (Get-Item -LiteralPath $progress).Length }
Start-Sleep -Seconds 8
if (Test-Path -LiteralPath $progress) { $snap2 = (Get-FileHash -Algorithm SHA256 -LiteralPath $progress).Hash + '|' + (Get-Item -LiteralPath $progress).Length }
$noWrites = ($snap1 -eq $snap2)
Write-Output ('progress after kill: {0} ; +8s: {1} ; noWrites={2}' -f $snap1, $snap2, $noWrites)
if ($sentinelAlive) { & taskkill.exe /PID $sentinelPid /T /F | Out-Null }
[ordered]@{
  cases = $results
  hardTimeout = [ordered]@{ exit = $ht.exit; sentinel = $ht['sentinel']; progressAfterKill = $snap1; progressPlus8s = $snap2; noWritesAfterKill = $noWrites }
} | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $Root 'checks\ENTRY-GATE-MATRIX.json') -Encoding utf8
Write-Output 'WROTE checks/ENTRY-GATE-MATRIX.json'