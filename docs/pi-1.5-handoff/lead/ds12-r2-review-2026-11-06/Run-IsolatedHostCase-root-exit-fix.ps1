<#
  Run-IsolatedHostCase.ps1 - host-test timeout isolation entry (DS1-after-lead16-R2).

  Why: package:test does NOT cancel a case's pending async work when the case's own
  timeout fires, so a later case in the same process can read the same in-process
  installation state. This entry runs exactly ONE named case in its own process.

  R2 changes over the R1 script and the leader exit-fix candidate:
    * preflight refusals before Flutter starts: empty name, missing app dir/test file,
      bad hard timeout (exit 2)
    * exact anchored --name '^escaped$' and a post-run single-match assertion
    * ownership is tracked by the process tree this entry starts (root pid + creation
      time, descendants polled through Win32_Process), NOT by a system-wide dart diff
    * PID reuse is checked by comparing each tracked pid's creation time before any kill
    * taskkill exit codes and stderr are captured and reported, never ignored
    * after the run the tracked pids are re-queried; any still-live owned process makes
      the run fail (exit 7)
    * distinct exit codes: 0 pass, 1 case failed, 2 preflight refusal, 3 no match,
      4 more than one match, 5 matched name differs, 6 missing terminal state /
      framework failure, 7 cleanup verification failed, 124 hard timeout

  It still only manages the process tree it starts. It does not touch other dart or
  flutter_tester processes and it does not claim product or device results.
#>
param(
  [Parameter(Mandatory=$true)][string]$AppDir,
  [Parameter(Mandatory=$true)][string]$TestFile,
  [Parameter(Mandatory=$true)][string]$NamePattern,
  [string]$Phase = 'iso',
  [string]$IsoRoot = '',
  [int]$HardTimeoutSec = 300,
  [int]$CleanupGraceSec = 15,
  [string]$ResultDir = ''
)
$ErrorActionPreference = 'Stop'
$stamp = (Get-Date).ToString('yyyyMMdd-HHmmss')
$summary = [ordered]@{
  tool = 'Run-IsolatedHostCase.ps1'; toolVersion = 'R2'; phase = $Phase
  appDir = $AppDir; testFile = $TestFile; namePattern = $NamePattern
  startedAt = (Get-Date).ToString('o')
  exitCode = $null; passed = $false; reason = $null; finishedAt = $null; seconds = $null; exit = $null
  gates = [ordered]@{ preflight = $null; caseCount = $null; exactlyOneRequestedCase = $null }
  argv = @(); hardTimeoutSec = $HardTimeoutSec; hardTimeoutHit = $false
  rootProcess = $null; ownedProcesses = @(); killAttempts = @()
  stillAliveAfterCleanup = @(); cleanupVerified = $null; cleanupGraceSec = $null; cleanupWaitSeconds = $null; runInfo = $null; protectedProcesses = @(); launcher = $null
  cases = @(); machineSuccess = $null; machineDoneSeen = $false
  processScope = 'ownership = the process tree this entry started (root pid + creation time + polled descendants); no system-wide dart/flutter_tester diff is used'
  machineLog = $null; stderrLog = $null; stderrTail = $null
}
function Emit-And-Exit([int]$code, [string]$reason) {
  $summary.exitCode = $code
  $summary.passed = ($code -eq 0)
  $summary.reason = $reason
  $summary.finishedAt = (Get-Date).ToString('o')
  $summary | ConvertTo-Json -Depth 8 -Compress | Write-Output
  exit $code
}
# ---------------- preflight (nothing is launched) ----------------
$pre = [ordered]@{ namePatternNonEmpty = $false; flutterPresent = $false; appDirPresent = $false; testFilePresent = $false; hardTimeoutPositive = $false }
if (-not [string]::IsNullOrWhiteSpace($NamePattern)) { $pre.namePatternNonEmpty = $true }
$flutter = 'F:\flutter-sdk\bin\flutter.bat'
if (Test-Path -LiteralPath $flutter) { $pre.flutterPresent = $true }
if (Test-Path -LiteralPath $AppDir) { $pre.appDirPresent = $true }
if (Test-Path -LiteralPath (Join-Path $AppDir $TestFile)) { $pre.testFilePresent = $true }
if ($HardTimeoutSec -gt 0) { $pre.hardTimeoutPositive = $true }
$summary.gates.preflight = $pre
if (-not $pre.namePatternNonEmpty) { Emit-And-Exit 2 'refused before launch: an exact nonempty case name is required (whole-file execution is refused)' }
if (-not $pre.flutterPresent) { Emit-And-Exit 2 ('refused before launch: flutter not found at ' + $flutter) }
if (-not $pre.appDirPresent) { Emit-And-Exit 2 ('refused before launch: app dir not found: ' + $AppDir) }
if (-not $pre.testFilePresent) { Emit-And-Exit 2 ('refused before launch: test file not found: ' + (Join-Path $AppDir $TestFile)) }
if (-not $pre.hardTimeoutPositive) { Emit-And-Exit 2 'refused before launch: HardTimeoutSec must be positive' }
if ([string]::IsNullOrWhiteSpace($ResultDir)) { $ResultDir = Join-Path (Get-Location) ('iso-results\' + $Phase) }
New-Item -ItemType Directory -Force -Path $ResultDir | Out-Null
$outLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.machine.jsonl')
$errLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.stderr.txt')
$summary.machineLog = $outLog; $summary.stderrLog = $errLog
if ($IsoRoot -ne '') { $env:DS1_ISO_ROOT = $IsoRoot }
$env:DS1_ISO_PHASE = $Phase
$nameRegex = '^' + [regex]::Escape($NamePattern) + '$'
$argv = @('test','--no-pub','--machine','--concurrency=1', $TestFile, '--name', $nameRegex)
$summary.argv = @($flutter) + $argv
# Launch through a launcher .cmd that this entry writes: the root process then has a
# single, checkable identity (the cmd we start) instead of whatever Start-Process
# reports for a .bat target, and the exact-name regex is not re-quoted by a shell.
$launcher = Join-Path $ResultDir ($Phase + '-' + $stamp + '.launcher.cmd')
$quotedArgv = @()
foreach ($a in $argv) { $quotedArgv += ('"' + ($a -replace '"', '""') + '"') }
$launcherLines = @('@echo off', ('"' + $flutter + '" ' + ($quotedArgv -join ' ')), 'exit /b %errorlevel%')
Set-Content -LiteralPath $launcher -Value $launcherLines -Encoding ascii
$summary.launcher = $launcher
# ---------------- ownership helpers ----------------
function Get-ProcRows {
  return @(Get-CimInstance Win32_Process -Property ProcessId,ParentProcessId,CreationDate,Name,CommandLine -ErrorAction SilentlyContinue)
}
function Add-OwnedDescendants([hashtable]$owned, $rows) {
  $changed = $true
  while ($changed) {
    $changed = $false
    foreach ($r in $rows) {
      $candidate = [int]$r.ProcessId
      if ($owned.ContainsKey($candidate)) { continue }
      $parent = [int]$r.ParentProcessId
      if ($owned.ContainsKey($parent)) {
        $owned[$candidate] = [ordered]@{ pid = $candidate; parent = $parent; name = $r.Name; creation = $r.CreationDate; commandLine = $r.CommandLine }
        $changed = $true
      }
    }
  }
}
function Get-OwnedAlive([hashtable]$owned) {
  $alive = @()
  $rows = Get-ProcRows
  foreach ($key in $owned.Keys) {
    $rec = $owned[$key]
    foreach ($r in $rows) {
      if ([int]$r.ProcessId -eq [int]$key) {
        if ($r.CreationDate -eq $rec.creation) { $alive += [ordered]@{ pid = $key; name = $rec.name; creation = ('' + $rec.creation) } }
        break
      }
    }
  }
  return $alive
}
# ---------------- launch and poll owned tree ----------------
$sw = [Diagnostics.Stopwatch]::StartNew()
$proc = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c',$launcher -WorkingDirectory $AppDir -NoNewWindow -PassThru -RedirectStandardOutput $outLog -RedirectStandardError $errLog
$rootPid = [int]$proc.Id
$rootCreation = $null
try { $rootCreation = (Get-CimInstance Win32_Process -Filter ('ProcessId=' + $rootPid) -ErrorAction SilentlyContinue).CreationDate } catch { }
$summary.rootProcess = [ordered]@{ pid = $rootPid; creation = ('' + $rootCreation) }
$runInfoPath = Join-Path $ResultDir ($Phase + '-' + $stamp + '.run-info.json')
[ordered]@{ rootPid = $rootPid; rootCreation = ('' + $rootCreation); startedAt = $summary.startedAt; machineLog = $outLog; stderrLog = $errLog; phase = $Phase } |
  ConvertTo-Json -Compress | Set-Content -LiteralPath $runInfoPath -Encoding utf8
$summary.runInfo = $runInfoPath
$owned = @{}
$owned[$rootPid] = [ordered]@{ pid = $rootPid; parent = 0; name = 'root'; creation = $rootCreation; commandLine = '' }
$deadline = (Get-Date).AddSeconds($HardTimeoutSec)
$timedOut = $false
while ($true) {
  $exited = $false
  try { $exited = $proc.HasExited } catch { $exited = $true }
  if ($exited) { break }
  $remaining = ($deadline - (Get-Date)).TotalMilliseconds
  if ($remaining -le 0) { $timedOut = $true; break }
  Add-OwnedDescendants $owned (Get-ProcRows)
  Start-Sleep -Milliseconds ([int][Math]::Min(500, [Math]::Max(50, $remaining)))
}
Add-OwnedDescendants $owned (Get-ProcRows)
$summary.hardTimeoutHit = $timedOut
# ---------------- self/ancestor protection and depth (never kill ourselves) ----------------
$protected = @{}
$protected[[int]$PID] = 'self'
$cursor = [int]$PID
for ($hop = 0; $hop -lt 16; $hop++) {
  $row = @(Get-ProcRows | Where-Object { [int]$_.ProcessId -eq $cursor }) | Select-Object -First 1
  if ($null -eq $row) { break }
  $parentPid = [int]$row.ParentProcessId
  if ($parentPid -le 0 -or $protected.ContainsKey($parentPid)) { break }
  $protected[$parentPid] = 'ancestor'
  $cursor = $parentPid
}
$summary.protectedProcesses = @($protected.Keys | ForEach-Object { [ordered]@{ pid = $_; role = $protected[$_] } })
function Get-OwnedDepth([hashtable]$owned, [int]$key) {
  $depth = 0; $cursor = $key
  while ($owned.ContainsKey($cursor) -and $depth -lt 32) {
    $parent = [int]$owned[$cursor].parent
    if ($parent -le 0 -or -not $owned.ContainsKey($parent)) { break }
    $cursor = $parent; $depth++
  }
  return $depth
}
# ---------------- kill only the owned tree, checking every command ----------------
if ($timedOut) {
  $killOrder = @($owned.Keys | Sort-Object { Get-OwnedDepth $owned $_ } -Descending)
  foreach ($key in $killOrder) {
    $rec = $owned[$key]
    if ($protected.ContainsKey([int]$key)) {
      $summary.killAttempts += [ordered]@{ pid = $key; action = 'skipped-self-or-ancestor'; taskkillExit = $null; stderr = '' }
      continue
    }
    $live = @(Get-ProcRows | Where-Object { [int]$_.ProcessId -eq [int]$key })
    if ($live.Count -eq 0) {
      $summary.killAttempts += [ordered]@{ pid = $key; action = 'already-gone'; taskkillExit = $null; stderr = '' }
      continue
    }
    if ($live[0].CreationDate -ne $rec.creation) {
      $summary.killAttempts += [ordered]@{ pid = $key; action = 'skipped-pid-reused'; taskkillExit = $null; stderr = '' }
      continue
    }
    $killOut = Join-Path $ResultDir ('taskkill-' + $key + '-' + $stamp + '.stdout.txt')
    $killErr = Join-Path $ResultDir ('taskkill-' + $key + '-' + $stamp + '.stderr.txt')
    $kp = Start-Process -FilePath 'taskkill.exe' -ArgumentList '/PID', $key, '/T', '/F' -NoNewWindow -Wait -PassThru -RedirectStandardOutput $killOut -RedirectStandardError $killErr
    $ko = Get-Content -LiteralPath $killOut -Raw -ErrorAction SilentlyContinue
    $ke = Get-Content -LiteralPath $killErr -Raw -ErrorAction SilentlyContinue
    if ($null -eq $ko) { $ko = '' }
    if ($null -eq $ke) { $ke = '' }
    $summary.killAttempts += [ordered]@{
      pid = $key; action = 'taskkill'; taskkillExit = $kp.ExitCode
      stdout = ($ko -replace '\s+', ' ').Trim()
      stderr = ($ke -replace '\s+', ' ').Trim()
    }
  }
  try { $proc.WaitForExit(30000) | Out-Null } catch { }
}
$sw.Stop()
$summary.seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 3)
try { $summary.exit = $proc.ExitCode } catch { $summary.exit = $null }
# ---------------- cleanup verification (owned only, with a bounded grace) ----------------
$graceDeadline = (Get-Date).AddSeconds($CleanupGraceSec)
$alive = @(Get-OwnedAlive $owned | Where-Object { -not $protected.ContainsKey([int]$_.pid) })
$cleanupWaitSw = [Diagnostics.Stopwatch]::StartNew()
while ($alive.Count -gt 0 -and (Get-Date) -lt $graceDeadline) {
  Start-Sleep -Milliseconds 250
  $alive = @(Get-OwnedAlive $owned | Where-Object { -not $protected.ContainsKey([int]$_.pid) })
}
$cleanupWaitSw.Stop()
$summary.cleanupGraceSec = $CleanupGraceSec
$summary.cleanupWaitSeconds = [Math]::Round($cleanupWaitSw.Elapsed.TotalSeconds, 3)
$summary.ownedProcesses = @($owned.Values | ForEach-Object { [ordered]@{ pid = $_.pid; parent = $_.parent; name = $_.name; creation = ('' + $_.creation) } })
$summary.stillAliveAfterCleanup = $alive
$summary.cleanupVerified = ($alive.Count -eq 0)
# ---------------- machine events ----------------
$events = @()
if (Test-Path -LiteralPath $outLog) {
  foreach ($line in Get-Content -LiteralPath $outLog) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    try { $v = $line | ConvertFrom-Json } catch { continue }
    if ($v -is [System.Management.Automation.PSCustomObject] -and $v.type) { $events += $v }
  }
}
if (Test-Path -LiteralPath $errLog) {
  $rawErr = Get-Content -LiteralPath $errLog -Raw -ErrorAction SilentlyContinue
  if ($null -ne $rawErr) { $summary.stderrTail = ($rawErr -replace '\s+', ' ').Trim() }
}
$starts = @(); $dones = @(); $machineDone = $null
foreach ($e in $events) {
  if ($e.type -eq 'testStart' -and $e.test) { $starts += [ordered]@{ id = $e.test.id; name = $e.test.name; startMs = $e.time } }
  if ($e.type -eq 'testDone') { $dones += [ordered]@{ id = $e.testID; result = $e.result; doneMs = $e.time; hidden = [bool]$e.hidden } }
  if ($e.type -eq 'done') { $machineDone = $e }
}
$cases = @()
foreach ($s in $starts) {
  $d = $dones | Where-Object { $_.id -eq $s.id } | Select-Object -First 1
  $cases += [ordered]@{ id = $s.id; name = $s.name; startMs = $s.startMs; result = $(if ($d) { $d.result } else { $null }); doneMs = $(if ($d) { $d.doneMs } else { $null }); hidden = $(if ($d) { $d.hidden } else { $null }) }
}
$summary.cases = $cases
$summary.machineDoneSeen = ($null -ne $machineDone)
$summary.machineSuccess = $(if ($null -ne $machineDone) { [bool]$machineDone.success } else { $null })
$business = @($cases | Where-Object { $_.name -notlike 'loading *' -and $_.name -ne '(tearDownAll)' })
$summary.gates.caseCount = $business.Count
$summary.gates.exactlyOneRequestedCase = ($business.Count -eq 1 -and $business[0].name -ceq $NamePattern)
# ---------------- exit gates ----------------
if ($timedOut) { Emit-And-Exit 124 ('hard timeout after ' + $HardTimeoutSec + ' s; owned tree kill attempted, see killAttempts') }
if (-not $summary.cleanupVerified) { Emit-And-Exit 7 ('owned processes still alive after cleanup: ' + (($alive | ForEach-Object { $_.pid }) -join ',')) }
if ($business.Count -eq 0) { Emit-And-Exit 3 ('no test matched the exact name; nothing was verified') }
if ($business.Count -gt 1) { Emit-And-Exit 4 ('the exact name matched ' + $business.Count + ' tests; refusing an ambiguous run') }
$case = $business[0]
if ($case.name -cne $NamePattern) { Emit-And-Exit 5 ('the single matched case name differs from the requested one') }
if ($null -eq $case.doneMs) { Emit-And-Exit 6 ('the case started but produced no testDone event (missing terminal state)') }
if ($case.result -ne 'success') { Emit-And-Exit 1 ('the case did not pass: ' + $case.result) }
if ($null -eq $machineDone) { Emit-And-Exit 6 'the run produced no machine done event' }
if (-not [bool]$machineDone.success) { Emit-And-Exit 6 'the machine done event reports success=false' }
if ($null -eq $summary.exit -or [int]$summary.exit -ne 0) { Emit-And-Exit 6 'the root process exit was missing or nonzero despite successful machine events' }
Emit-And-Exit 0 'exactly one requested case ran in its own process, passed, and the owned tree was verified gone'