# DS1-R4: prove KILL_ON_JOB_CLOSE on the final entry bytes.
# Own no-user-data sample only: the stub runner spawns a leaf that keeps writing its own log; the DRIVER
# force-kills the entry pwsh process (not the tree). If the job handle closing really carries
# KILL_ON_JOB_CLOSE, the root/stub/leaf die without any tree kill by the driver.
param([Parameter(Mandatory)][string]$Root)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Get-DS1ResidualCandidates.ps1')
$suiteStartedAt = [DateTimeOffset]::Now
$suiteClock = [Diagnostics.Stopwatch]::StartNew()
$entry = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$appDir = Join-Path $Root 'repo/app'
$probes = Join-Path $Root 'probes'
$resDir = Join-Path $Root 'checks/kill-on-close'
New-Item -ItemType Directory -Force -Path $resDir, (Join-Path $Root 'ops') | Out-Null
$leafLog = Join-Path $resDir 'leaf.log'
if (Test-Path -LiteralPath $leafLog) { Remove-Item -LiteralPath $leafLog -Force }
$stubPath = Join-Path $probes 'r4-probe-kill-on-close.cmd'
(Get-Content -LiteralPath (Join-Path $probes 'probe-kill-on-close.cmd') -Raw).Replace('__LEAFLOG__', $leafLog).Replace('__PROBES__', $probes) | Set-Content -LiteralPath $stubPath -Encoding ascii
$runDir = Join-Path $resDir 'run'
New-Item -ItemType Directory -Force -Path $runDir | Out-Null
$cmd = Join-Path $Root 'ops/kill-on-close.cmd'
$lines = @(
  '@echo off',
  ('set "DS1_CLOSEOUT_ROOT=' + $Root + '"'),
  'set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"',
  'set "DS1_CLOSEOUT_PHASE=close"',
  ('set "DS1_ISO_ROOT=' + (Join-Path $Root 'iso') + '"'),
  ('pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "test/host/leader_settings_closeout_test.dart" -NamePattern "r4 controlled case" -Phase close -HardTimeoutSec 120 -CleanupGraceSec 10 -ResultDir "{2}" -RunnerPath "{3}"' -f $entry, $appDir, $runDir, $stubPath),
  'exit /b %errorlevel%'
)
Set-Content -LiteralPath $cmd -Value $lines -Encoding ascii
$entryOut = Join-Path $resDir 'entry.stdout.txt'; $entryErr = Join-Path $resDir 'entry.stderr.txt'
$startedAt = (Get-Date).ToString('o')
function Read-Squash([string]$path) {
  if (-not (Test-Path -LiteralPath $path)) { return '' }
  $raw = Get-Content -LiteralPath $path -Raw -ErrorAction SilentlyContinue
  if ($null -eq $raw) { return '' }
  return (($raw -replace '\s+', ' ').Trim())
}
$wrapper = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $cmd -NoNewWindow -PassThru -RedirectStandardOutput $entryOut -RedirectStandardError $entryErr
$rec = [ordered]@{ startedAt = $startedAt; entry = $entry; entrySha256 = (Get-FileHash -LiteralPath $entry -Algorithm SHA256).Hash.ToLower(); leafLog = $leafLog; stub = $stubPath; cmd = $cmd; checks = @(); failures = @() }
function Fail([string]$msg) { $rec['failures'] += $msg; Write-Output ('  FAIL ' + $msg) }
# wait for the leaf log (proves: handshake done, go written, job assigned, runner spawned, leaf writing)
$leafPid = $null
for ($i = 0; $i -lt 240; $i++) {
  if (Test-Path -LiteralPath $leafLog) {
    $line = @(Get-Content -LiteralPath $leafLog -ErrorAction SilentlyContinue | Where-Object { $_ -match '^pid=(\d+) creation=' } | Select-Object -First 1)
    if ($line.Count -gt 0 -and $line[0] -match '^pid=(\d+) creation=(.+)$') { $leafPid = [int]$Matches[1]; $leafCreation = $Matches[2].Trim(); break }
  }
  Start-Sleep -Milliseconds 250
}
if ($null -eq $leafPid) { Fail 'leaf process never appeared within 60 s'; $wrapper.WaitForExit(30000) | Out-Null; $rec.failures | ConvertTo-Json | Write-Output; exit 1 }
$rec.leaf = [ordered]@{ pid = $leafPid; creation = $leafCreation }
# entry pwsh pid (the process whose job handle owns the tree)
$entryProc = @(Get-CimInstance Win32_Process | Where-Object { [int]$_.ParentProcessId -eq $wrapper.Id -and $_.Name -eq 'pwsh.exe' -and $_.CommandLine -and $_.CommandLine.Contains($entry) -and $_.CommandLine.Contains('-Phase close') })
$rec.entryProcesses = @($entryProc | ForEach-Object { [ordered]@{ pid = $_.ProcessId; commandLine = ($_.CommandLine -replace '\s+', ' ') } })
if ($entryProc.Count -ne 1) { throw 'Exactly one owned wrapper child entry is required before the intentional kill' }
$entryPid = [int]$entryProc[0].ProcessId
$rec.entryPid = $entryPid
# let the leaf accumulate writes, then snapshot identity/state immediately before the kill
for ($i = 0; $i -lt 20; $i++) { Start-Sleep -Milliseconds 100 }
$leafRowBefore = @(Get-CimInstance Win32_Process -Filter ('ProcessId=' + $leafPid) -ErrorAction SilentlyContinue)
$rec.leafRowBefore = if ($leafRowBefore.Count -gt 0) { [ordered]@{ pid = $leafRowBefore[0].ProcessId; parent = $leafRowBefore[0].ParentProcessId; name = $leafRowBefore[0].Name; creation = ('' + $leafRowBefore[0].CreationDate) } } else { $null }
$snapBefore = [ordered]@{ at = (Get-Date).ToString('o'); sha256 = $null; bytes = (Get-Item -LiteralPath $leafLog).Length; scope = 'live writer metadata only; no stable pre-kill digest claimed. The no-write proof uses post-death and plus8s digests.' }
$ticksBeforeKill = @(Get-Content -LiteralPath $leafLog -ErrorAction SilentlyContinue | Where-Object { $_ -match '^tick ' }).Count
$rec.leafLogBeforeKill = $snapBefore
$rec.ticksBeforeKill = $ticksBeforeKill
$rec.aliveBeforeKill = ($leafRowBefore.Count -gt 0)
# force-kill ONLY the entry process: the driver performs no tree kill at all
$killOut = Join-Path $resDir 'taskkill-entry.stdout.txt'; $killErr = Join-Path $resDir 'taskkill-entry.stderr.txt'
$killAt = (Get-Date)
$kp = Start-Process -FilePath 'taskkill.exe' -ArgumentList '/PID', $entryPid, '/F' -NoNewWindow -Wait -PassThru -RedirectStandardOutput $killOut -RedirectStandardError $killErr
$rec.entryKill = [ordered]@{ at = $killAt.ToString('o'); pid = $entryPid; exit = $kp.ExitCode; stdout = (Read-Squash $killOut); stderr = (Read-Squash $killErr) }
# leaf must die without any kill from the driver
$leafWasAlive = $true
$leafDiedAfterSec = $null
for ($i = 0; $i -lt 50; $i++) {
  $alive = (@(Get-CimInstance Win32_Process -Filter ('ProcessId=' + $leafPid) -ErrorAction SilentlyContinue)).Count -gt 0
  if (-not $alive) { $leafDiedAfterSec = [Math]::Round(((Get-Date) - $killAt).TotalSeconds, 3); $leafWasAlive = $false; break }
  Start-Sleep -Milliseconds 200
}
$rec.leafAliveAfter = $leafWasAlive
$rec.leafDiedAfterSec = $leafDiedAfterSec
# file stops growing after the kill; verify identical at kill+ and +8 s
$snapAfter = [ordered]@{ at = (Get-Date).ToString('o'); sha256 = (Get-FileHash -LiteralPath $leafLog -Algorithm SHA256).Hash.ToLower(); bytes = (Get-Item -LiteralPath $leafLog).Length }
Start-Sleep -Seconds 8
$snapPlus8 = [ordered]@{ at = (Get-Date).ToString('o'); sha256 = (Get-FileHash -LiteralPath $leafLog -Algorithm SHA256).Hash.ToLower(); bytes = (Get-Item -LiteralPath $leafLog).Length }
$rec.leafLogAfterKill = $snapAfter
$rec.leafLogPlus8s = $snapPlus8
$rec.ticksAtKillSnapshot = @(Get-Content -LiteralPath $leafLog -ErrorAction SilentlyContinue | Where-Object { $_ -match '^tick ' }).Count
# the leaf must be a real writer before the kill (multiple ticks recorded), and after the kill settled the
# file must be byte-identical 8 s later, i.e. no writes after the job handle closed. (Writes may still land
# between the pre-kill snapshot and the asynchronous job termination; that is why the post-death snapshot
# is the stable one.)
$rec.noWritesAfterKill = ($snapAfter.sha256 -eq $snapPlus8.sha256 -and $snapAfter.bytes -eq $snapPlus8.bytes -and $ticksBeforeKill -ge 5)
$wrapper.WaitForExit(30000) | Out-Null
$rec.wrapperExit = $wrapper.ExitCode
$rec.entryStdout = Read-Squash $entryOut
$rec.entryStderr = Read-Squash $entryErr
# residual check: nothing from our own sample may still run; the driver kills only command lines under this root
$residual = @(Get-DS1ResidualCandidates -Rows @(Get-CimInstance Win32_Process -ErrorAction Stop) -Root $Root -ObserverPid $PID)
$residualKills = @()
$residualAfter = $residual
$rec.residual = [ordered]@{ beforeCleanup = $residual; kills = $residualKills; afterCleanup = $residualAfter; scope = 'observation only; no scan-driven kill' }
# ---- assertions ----
if ($rec.entryKill.exit -ne 0) { Fail ('taskkill of the entry failed: exit=' + $rec.entryKill.exit + ' stderr=' + $rec.entryKill.stderr) }
if (-not $rec.aliveBeforeKill) { Fail 'leaf was not alive immediately before the entry kill' }
if ($rec.leafAliveAfter) { Fail 'leaf survived the entry force-kill (KILL_ON_JOB_CLOSE not proven)' }
if (-not $rec.noWritesAfterKill) { Fail ('leaf log kept changing after the entry kill or never grew: before=' + ($snapBefore | ConvertTo-Json -Compress) + ' after=' + ($snapAfter | ConvertTo-Json -Compress) + ' plus8s=' + ($snapPlus8 | ConvertTo-Json -Compress)) }
if ($residualAfter.Count -ne 0) { Fail ('owned sample processes still alive after cleanup: ' + @($residualAfter | ForEach-Object { $_.ProcessId }) -join ',') }
$rec.checks = @(
  @{ check='entry kill exit zero'; ok=($rec.entryKill.exit -eq 0) },
  @{ check='leaf alive before kill'; ok=[bool]$rec.aliveBeforeKill },
  @{ check='leaf died after holder kill'; ok=(-not $rec.leafAliveAfter) },
  @{ check='no writes after death and plus8'; ok=[bool]$rec.noWritesAfterKill },
  @{ check='no residual candidates'; ok=($residualAfter.Count -eq 0) },
  @{ check='entry hash matches current file'; ok=($rec.entrySha256 -eq (Get-FileHash -LiteralPath $entry -Algorithm SHA256).Hash.ToLower()) }
)
foreach ($check in $rec.checks) { if (-not $check.ok) { Fail $check.check } }
$rec.elapsedSeconds = $suiteClock.Elapsed.TotalSeconds
$rec.ok = ($rec.failures.Count -eq 0)
$rec.finishedAt = (Get-Date).ToString('o')
$rec.kind = 'REAL PROCESS experiment: entry process force-killed by the driver; leaf death attributed to KILL_ON_JOB_CLOSE only. Natural PID reuse and real CIM failure are not claimed.'
[ordered]@{ killOnClose = $rec } | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $Root 'checks/KILL-ON-CLOSE-R4.json') -Encoding utf8
Write-Output ('KILL-ON-CLOSE ok=' + $rec.ok + ' entryPid=' + $entryPid + ' leafPid=' + $leafPid + ' leafDiedAfter=' + $leafDiedAfterSec + 's noWrites=' + $rec.noWritesAfterKill + ' entryKillExit=' + $rec.entryKill.exit)
if (-not $rec.ok) { exit 1 }
