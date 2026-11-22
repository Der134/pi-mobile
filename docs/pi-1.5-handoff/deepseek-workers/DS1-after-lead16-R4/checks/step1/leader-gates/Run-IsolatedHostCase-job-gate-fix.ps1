<#
  Run-IsolatedHostCase.ps1 - host-test timeout isolation entry (DS1-after-lead16-R3).

  R3 changes over R2 (R2 review: ownership must be proven at adoption time, an empty
  process view is not proof of absence, a short-lived intermediate parent must not be
  able to smuggle an uncontrolled child, and a nonzero root exit must not pass):

    * Add-OwnedDescendants now requires the parent's CURRENT table row to carry the same
      CreationDate as the registered generation, and the child's creation to be >= the
      parent's; a child whose parent is no longer observable is recorded as "unproven"
      and is never adopted, never matched for liveness and never killed.
    * Get-ProcRows no longer swallows query failures: a failed CIM query is an explicit
      observation failure (exit 8) and can never make cleanup look verified.
    * a missing root CreationDate is an identity failure (exit 8) before anything is run.
    * Windows Job Object (in-box kernel32, no third-party dependency) owns the whole
      process tree: the launcher handshakes ("ready" then waits for "go") so the root is
      assigned to the job BEFORE it spawns the runner; descendants stay in the job even
      when their intermediate parent dies. Hard timeout terminates the job and then
      queries the job's ActiveProcesses count.
    * if the job cannot be created or assigned, the run is only allowed to fall back to
      generation-checked tree kills; seeing an unproven descendant in that mode is a
      scope refusal (exit 9) instead of a claim of control.
    * root process exit gate: a missing or nonzero root exit is exit 6 even when the
      machine events look successful (leader DS1-root-exit.patch, re-verified here).

  Exit codes: 0 pass, 1 case failed, 2 preflight refusal, 3 no match, 4 multiple match,
  5 name mismatch, 6 no terminal state / machine failure / root exit missing or nonzero,
  7 cleanup verification failed, 8 process observation or identity failure,
  9 controlled-scope refusal, 124 hard timeout.

  It still only manages what it started. It does not touch other dart/flutter processes.
#>
param(
  [Parameter(Mandatory=$true)][string]$AppDir,
  [Parameter(Mandatory=$true)][string]$TestFile,
  [Parameter(Mandatory=$true)][string]$NamePattern,
  [string]$Phase = 'iso',
  [string]$IsoRoot = '',
  [int]$HardTimeoutSec = 300,
  [int]$CleanupGraceSec = 15,
  [string]$ResultDir = '',
  [string]$RunnerPath = 'F:\flutter-sdk\bin\flutter.bat'
)
$ErrorActionPreference = 'Stop'
$stamp = (Get-Date).ToString('yyyyMMdd-HHmmss')
$summary = [ordered]@{
  tool = 'Run-IsolatedHostCase.ps1'; toolVersion = 'R3'; phase = $Phase
  appDir = $AppDir; testFile = $TestFile; namePattern = $NamePattern; runnerPath = $RunnerPath
  startedAt = (Get-Date).ToString('o'); finishedAt = $null; seconds = $null; exit = $null
  exitCode = $null; passed = $false; reason = $null
  gates = [ordered]@{ preflight = $null; caseCount = $null; exactlyOneRequestedCase = $null; observation = $null; controlScope = $null }
  argv = @(); hardTimeoutSec = $HardTimeoutSec; hardTimeoutHit = $false
  rootProcess = $null; ownedProcesses = @(); protectedProcesses = @(); unprovenDescendants = @(); rejectedReusedParents = @()
  killAttempts = @(); stillAliveAfterCleanup = @(); cleanupVerified = $null
  cleanupGraceSec = $null; cleanupWaitSeconds = $null; runInfo = $null; launcher = $null
  job = [ordered]@{ requested = $true; created = $false; assigned = $false; handshake = $false; terminated = $false; activeAfterTerminate = $null; activeAfterRun = $null; leftoverTerminated = $null; activeAfterLeftoverCleanup = $null; killOnClose = $null; allowTreeOnly = $null; error = $null }
  observationFailed = $false; observationError = $null; identityFailure = $false; injectedFault = $null
  cases = @(); machineSuccess = $null; machineDoneSeen = $false
  processScope = 'ownership = job object when available, plus generation-checked descendants of the root this entry started; no system-wide dart diff'
  machineLog = $null; stderrLog = $null; stderrTail = $null
}
function Emit-And-Exit([int]$code, [string]$reason) {
  $summary.exitCode = $code
  $summary.passed = ($code -eq 0)
  $summary.reason = $reason
  $summary.finishedAt = (Get-Date).ToString('o')
  $summary | ConvertTo-Json -Depth 10 -Compress | Write-Output
  exit $code
}
# ---------------- preflight (nothing is launched) ----------------
$pre = [ordered]@{ namePatternNonEmpty = $false; appDirPresent = $false; testFilePresent = $false; runnerPresent = $false; hardTimeoutPositive = $false }
if (-not [string]::IsNullOrWhiteSpace($NamePattern)) { $pre.namePatternNonEmpty = $true }
if (Test-Path -LiteralPath $AppDir) { $pre.appDirPresent = $true }
if (Test-Path -LiteralPath (Join-Path $AppDir $TestFile)) { $pre.testFilePresent = $true }
if (Test-Path -LiteralPath $RunnerPath) { $pre.runnerPresent = $true }
if ($HardTimeoutSec -gt 0) { $pre.hardTimeoutPositive = $true }
$summary.gates.preflight = $pre
if (-not $pre.namePatternNonEmpty) { Emit-And-Exit 2 'refused before launch: an exact nonempty case name is required (whole-file execution is refused)' }
if (-not $pre.appDirPresent) { Emit-And-Exit 2 ('refused before launch: app dir not found: ' + $AppDir) }
if (-not $pre.testFilePresent) { Emit-And-Exit 2 ('refused before launch: test file not found: ' + (Join-Path $AppDir $TestFile)) }
if (-not $pre.runnerPresent) { Emit-And-Exit 2 ('refused before launch: runner not found: ' + $RunnerPath) }
if (-not $pre.hardTimeoutPositive) { Emit-And-Exit 2 'refused before launch: HardTimeoutSec must be positive' }
if ([string]::IsNullOrWhiteSpace($ResultDir)) { $ResultDir = Join-Path (Get-Location) ('iso-results\' + $Phase) }
New-Item -ItemType Directory -Force -Path $ResultDir | Out-Null
$outLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.machine.jsonl')
$errLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.stderr.txt')
$readyFlag = Join-Path $ResultDir ($Phase + '-' + $stamp + '.ready')
$goFlag = Join-Path $ResultDir ($Phase + '-' + $stamp + '.go')
$summary.machineLog = $outLog; $summary.stderrLog = $errLog
if ($IsoRoot -ne '') { $env:DS1_ISO_ROOT = $IsoRoot }
$env:DS1_ISO_PHASE = $Phase
# ---------------- job object (in-box kernel32, no third-party dependency) ----------------
$jobHandle = [IntPtr]::Zero
$jobDisabled = ($env:DS1_R2_DISABLE_JOB -eq '1')
$allowTreeOnly = ($env:DS1_R3_ALLOW_TREE_ONLY -eq '1')
$summary.job.requested = -not $jobDisabled
$summary.job.allowTreeOnly = $allowTreeOnly
if (-not $jobDisabled) {
  try {
    if (-not ('Ds1Job' -as [type])) {
      Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class Ds1Job {
  [StructLayout(LayoutKind.Sequential)] public struct IO_COUNTERS { public ulong ReadOperationCount; public ulong WriteOperationCount; public ulong OtherOperationCount; public ulong ReadTransferCount; public ulong WriteTransferCount; public ulong OtherTransferCount; }
  [StructLayout(LayoutKind.Sequential)] public struct BASIC_LIMIT { public long PerProcessUserTimeLimit; public long PerJobUserTimeLimit; public uint LimitFlags; public UIntPtr MinimumWorkingSetSize; public UIntPtr MaximumWorkingSetSize; public uint ActiveProcessLimit; public UIntPtr Affinity; public uint PriorityClass; public uint SchedulingClass; }
  [StructLayout(LayoutKind.Sequential)] public struct EXTENDED_LIMIT { public BASIC_LIMIT BasicLimitInformation; public IO_COUNTERS IoInfo; public UIntPtr ProcessMemoryLimit; public UIntPtr JobMemoryLimit; public UIntPtr PeakProcessMemoryUsed; public UIntPtr PeakJobMemoryUsed; }
  [StructLayout(LayoutKind.Sequential)] public struct ACCOUNTING { public long TotalUserTime; public long TotalKernelTime; public long ThisPeriodTotalUserTime; public long ThisPeriodTotalKernelTime; public uint TotalPageFaultCount; public uint TotalProcesses; public uint ActiveProcesses; public uint TotalTerminatedProcesses; }
  [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern IntPtr CreateJobObject(IntPtr attrs, string name);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetInformationJobObject(IntPtr job, int infoClass, IntPtr info, uint len);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool TerminateJobObject(IntPtr job, uint exitCode);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool QueryInformationJobObject(IntPtr job, int infoClass, IntPtr info, uint len, out uint retLen);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr OpenProcess(uint access, bool inherit, uint pid);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool CloseHandle(IntPtr h);
}
'@
    }
    $jobHandle = [Ds1Job]::CreateJobObject([IntPtr]::Zero, $null)
    if ($jobHandle -eq [IntPtr]::Zero) { throw ('CreateJobObject failed, win32=' + [Runtime.InteropServices.Marshal]::GetLastWin32Error()) }
    $ext = New-Object Ds1Job+EXTENDED_LIMIT
    $ext.BasicLimitInformation.LimitFlags = 0x2000
    $extPtr = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($ext))
    [Runtime.InteropServices.Marshal]::StructureToPtr($ext, $extPtr, $false)
    $okLimits = [Ds1Job]::SetInformationJobObject($jobHandle, 9, $extPtr, [uint32][Runtime.InteropServices.Marshal]::SizeOf($ext))
    [Runtime.InteropServices.Marshal]::FreeHGlobal($extPtr)
    $summary.job.created = $true
    $summary.job.killOnClose = $okLimits
  } catch {
    $summary.job.error = $_.Exception.Message
    $jobHandle = [IntPtr]::Zero
  }
}
if ($jobHandle -eq [IntPtr]::Zero -and -not $allowTreeOnly) {
  Emit-And-Exit 9 ('job object unavailable and tree-only control not allowed; refusing to run without provable process control: ' + $summary.job.error)
}
if ($jobDisabled -and -not $allowTreeOnly) { Emit-And-Exit 9 'job object disabled but tree-only control was not explicitly allowed; refusing to run without provable process control' }
function Get-JobActive([IntPtr]$handle) {
  if ($handle -eq [IntPtr]::Zero) { return $null }
  $acc = New-Object Ds1Job+ACCOUNTING
  $p = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($acc))
  [Runtime.InteropServices.Marshal]::StructureToPtr($acc, $p, $false)
  $ret = [uint32]0
  $ok = [Ds1Job]::QueryInformationJobObject($handle, 1, $p, [uint32][Runtime.InteropServices.Marshal]::SizeOf($acc), [ref]$ret)
  $out = $null
  if ($ok) { $acc = [Runtime.InteropServices.Marshal]::PtrToStructure($p, [type]'Ds1Job+ACCOUNTING'); $out = [int]$acc.ActiveProcesses }
  [Runtime.InteropServices.Marshal]::FreeHGlobal($p)
  return $out
}
# ---------------- observation with explicit failure ----------------
function Get-ProcRowsStrict {
  $rows = Get-CimInstance Win32_Process -Property ProcessId, ParentProcessId, CreationDate, Name, CommandLine -ErrorAction Stop
  if ($null -eq $rows) { return @() }
  return @($rows)
}
function Get-ProcRowsOrFail {
  try {
    if ($env:DS1_R2_FAULT -eq 'process_query') { throw 'injected process-query failure (DS1_R2_FAULT=process_query)' }
    return [ordered]@{ ok = $true; rows = (Get-ProcRowsStrict); error = $null }
  } catch {
    return [ordered]@{ ok = $false; rows = @(); error = $_.Exception.Message }
  }
}
function Add-OwnedDescendants([hashtable]$owned, $rows, [ref]$unprovenRef, [ref]$rejectedRef) {
  $changed = $true
  while ($changed) {
    $changed = $false
    foreach ($row in $rows) {
      $candidate = [int]$row.ProcessId
      if ($owned.ContainsKey($candidate)) { continue }
      $parent = [int]$row.ParentProcessId
      if (-not $owned.ContainsKey($parent)) { continue }
      $parentRow = $null
      foreach ($r in $rows) { if ([int]$r.ProcessId -eq $parent) { $parentRow = $r; break } }
      if ($null -eq $parentRow) {
        $unprovenRef.Value += [ordered]@{ pid = $candidate; name = $row.Name; parent = $parent; why = 'parent-not-in-current-table' }
        continue
      }
      if ($parentRow.CreationDate -ne $owned[$parent].creation) {
        $rejectedRef.Value += [ordered]@{ pid = $candidate; name = $row.Name; parent = $parent; why = 'parent-generation-mismatch' }
        continue
      }
      if ($row.CreationDate -lt $owned[$parent].creation) {
        $rejectedRef.Value += [ordered]@{ pid = $candidate; name = $row.Name; parent = $parent; why = 'child-older-than-parent' }
        continue
      }
      $owned[$candidate] = [ordered]@{ pid = $candidate; parent = $parent; name = $row.Name; creation = $row.CreationDate; commandLine = $row.CommandLine }
      $changed = $true
    }
  }
}
function Get-OwnedAliveStates([hashtable]$owned, $rows, [hashtable]$protected) {
  $alive = @(); $recycled = @()
  foreach ($key in $owned.Keys) {
    if ($protected.ContainsKey([int]$key)) { continue }
    $rec = $owned[$key]; $found = $null
    foreach ($r in $rows) { if ([int]$r.ProcessId -eq [int]$key) { $found = $r; break } }
    if ($null -eq $found) { continue }
    if ($found.CreationDate -eq $rec.creation) { $alive += [ordered]@{ pid = $key; name = $rec.name; creation = ('' + $rec.creation) } }
    else { $recycled += [ordered]@{ pid = $key; name = $rec.name; why = 'pid-reused-different-generation' } }
  }
  return [ordered]@{ alive = $alive; recycled = $recycled }
}
# ---------------- launcher with handshake ----------------
$launcher = Join-Path $ResultDir ($Phase + '-' + $stamp + '.launcher.cmd')
$quotedArgv = @()
foreach ($a in @('test','--no-pub','--machine','--concurrency=1', $TestFile, '--name', ('^' + [regex]::Escape($NamePattern) + '$'))) {
  $quotedArgv += ('"' + ($a -replace '"', '""') + '"')
}
$runnerLine = '"' + $RunnerPath + '" ' + ($quotedArgv -join ' ')
$l = @(
  '@echo off',
  ('echo ready> "' + $readyFlag + '"'),
  'set /a n=0',
  ':waitgo',
  ('if exist "' + $goFlag + '" goto run'),
  'set /a n+=1',
  'if %n% GEQ 600 goto run',
  'ping -n 1 -w 100 127.0.0.1 >nul',
  'goto waitgo',
  ':run',
  $runnerLine,
  'exit /b %errorlevel%'
)
Set-Content -LiteralPath $launcher -Value $l -Encoding ascii
$summary.launcher = $launcher
$summary.argv = @($RunnerPath) + @('test','--no-pub','--machine','--concurrency=1', $TestFile, '--name', ('^' + [regex]::Escape($NamePattern) + '$'))
# ---------------- launch ----------------
$owned = @{}; $unproven = @(); $rejected = @()
$proc = $null
try {
  $proc = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c',$launcher -WorkingDirectory $AppDir -NoNewWindow -PassThru -RedirectStandardOutput $outLog -RedirectStandardError $errLog
} catch {
  $summary.identityFailure = $true
  Emit-And-Exit 8 ('failed to start the root process: ' + $_.Exception.Message)
}
$rootPid = [int]$proc.Id
$sw = [Diagnostics.Stopwatch]::StartNew()
$rootCreation = $null
$obs = Get-ProcRowsOrFail
if (-not $obs.ok) {
  $summary.observationFailed = $true; $summary.observationError = $obs.error
  try { & taskkill.exe /PID $rootPid /F | Out-Null } catch { }
  Emit-And-Exit 8 ('process observation failed immediately after launch: ' + $obs.error)
}
foreach ($r in $obs.rows) { if ([int]$r.ProcessId -eq $rootPid) { $rootCreation = $r.CreationDate; break } }
if ($null -eq $rootCreation) {
  $summary.identityFailure = $true
  try { & taskkill.exe /PID $rootPid /F | Out-Null } catch { }
  Emit-And-Exit 8 'root process creation time could not be observed; ownership cannot be proven'
}
$summary.rootProcess = [ordered]@{ pid = $rootPid; creation = ('' + $rootCreation) }
$owned[$rootPid] = [ordered]@{ pid = $rootPid; parent = 0; name = 'root'; creation = $rootCreation; commandLine = '' }
$runInfoPath = Join-Path $ResultDir ($Phase + '-' + $stamp + '.run-info.json')
[ordered]@{ rootPid = $rootPid; rootCreation = ('' + $rootCreation); startedAt = $summary.startedAt; machineLog = $outLog; launcher = $launcher; phase = $Phase } |
  ConvertTo-Json -Compress | Set-Content -LiteralPath $runInfoPath -Encoding utf8
$summary.runInfo = $runInfoPath
# handshake: wait for ready, assign the job, then let it run
$readyWait = (Get-Date).AddSeconds(15)
while (-not (Test-Path -LiteralPath $readyFlag) -and (Get-Date) -lt $readyWait -and -not $proc.HasExited) { Start-Sleep -Milliseconds 100 }
$summary.job.handshake = (Test-Path -LiteralPath $readyFlag)
if ($jobHandle -ne [IntPtr]::Zero -and $summary.job.handshake) {
  try {
    $h = [Ds1Job]::OpenProcess(0x0501, $false, [uint32]$rootPid)
    if ($h -eq [IntPtr]::Zero) { throw ('OpenProcess failed, win32=' + [Runtime.InteropServices.Marshal]::GetLastWin32Error()) }
    $assigned = [Ds1Job]::AssignProcessToJobObject($jobHandle, $h)
    [Ds1Job]::CloseHandle($h) | Out-Null
    if (-not $assigned) { throw ('AssignProcessToJobObject failed, win32=' + [Runtime.InteropServices.Marshal]::GetLastWin32Error()) }
    $summary.job.assigned = $true
  } catch { $summary.job.error = $_.Exception.Message }
}
if ($jobHandle -ne [IntPtr]::Zero -and $summary.job.handshake -and -not $summary.job.assigned -and -not $allowTreeOnly) {
  try { & taskkill.exe /PID $rootPid /T /F | Out-Null } catch { }
  Emit-And-Exit 9 ('job object could not be assigned to the root process; refusing to run without provable control: ' + $summary.job.error)
}
Set-Content -LiteralPath $goFlag -Value 'go' -Encoding ascii
# ---------------- poll ----------------
$protected = @{}; $protected[[int]$PID] = 'self'; $cursor = [int]$PID
for ($hop = 0; $hop -lt 16; $hop++) {
  $found = $null
  $o = Get-ProcRowsOrFail
  if (-not $o.ok) { break }
  foreach ($r in $o.rows) { if ([int]$r.ProcessId -eq $cursor) { $found = $r; break } }
  if ($null -eq $found) { break }
  $parentPid = [int]$found.ParentProcessId
  if ($parentPid -le 0 -or $protected.ContainsKey($parentPid)) { break }
  $protected[$parentPid] = 'ancestor'; $cursor = $parentPid
}
$summary.protectedProcesses = @($protected.Keys | ForEach-Object { [ordered]@{ pid = $_; role = $protected[$_] } })
$deadline = (Get-Date).AddSeconds($HardTimeoutSec)
$timedOut = $false
while ($true) {
  $exited = $false
  try { $exited = $proc.HasExited } catch { $exited = $true }
  if ($exited) { break }
  $remaining = ($deadline - (Get-Date)).TotalMilliseconds
  if ($remaining -le 0) { $timedOut = $true; break }
  $o = Get-ProcRowsOrFail
  if (-not $o.ok) { $summary.observationFailed = $true; $summary.observationError = $o.error; break }
  Add-OwnedDescendants $owned $o.rows ([ref]$unproven) ([ref]$rejected)
  Start-Sleep -Milliseconds ([int][Math]::Min(500, [Math]::Max(50, $remaining)))
}
$sw.Stop()
$summary.seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 3)
$summary.hardTimeoutHit = $timedOut
# ---------------- terminate only what we control ----------------
if ($timedOut) {
  if ($jobHandle -ne [IntPtr]::Zero -and $summary.job.assigned) {
    $summary.job.terminated = [Ds1Job]::TerminateJobObject($jobHandle, 124)
    Start-Sleep -Milliseconds 500
    $summary.job.activeAfterTerminate = Get-JobActive $jobHandle
  } else {
    $order = @($owned.Keys | Sort-Object -Descending)
    foreach ($key in $order) {
      if ($protected.ContainsKey([int]$key)) { $summary.killAttempts += [ordered]@{ pid = $key; action = 'skipped-self-or-ancestor' }; continue }
      $o = Get-ProcRowsOrFail
      if (-not $o.ok) { $summary.killAttempts += [ordered]@{ pid = $key; action = 'observation-failed'; error = $o.error }; break }
      $live = $null
      foreach ($r in $o.rows) { if ([int]$r.ProcessId -eq [int]$key) { $live = $r; break } }
      if ($null -eq $live) { $summary.killAttempts += [ordered]@{ pid = $key; action = 'already-gone' }; continue }
      if ($live.CreationDate -ne $owned[$key].creation) { $summary.killAttempts += [ordered]@{ pid = $key; action = 'skipped-pid-reused' }; continue }
      $ko = Join-Path $ResultDir ('taskkill-' + $key + '-' + $stamp + '.stdout.txt')
      $ke = Join-Path $ResultDir ('taskkill-' + $key + '-' + $stamp + '.stderr.txt')
      $kp = Start-Process -FilePath 'taskkill.exe' -ArgumentList '/PID', $key, '/F' -NoNewWindow -Wait -PassThru -RedirectStandardOutput $ko -RedirectStandardError $ke
      $kob = Get-Content -LiteralPath $ko -Raw -ErrorAction SilentlyContinue; if ($null -eq $kob) { $kob = '' }
      $keb = Get-Content -LiteralPath $ke -Raw -ErrorAction SilentlyContinue; if ($null -eq $keb) { $keb = '' }
      $summary.killAttempts += [ordered]@{ pid = $key; action = 'taskkill'; exit = $kp.ExitCode; stdout = ($kob -replace '\s+',' ').Trim(); stderr = ($keb -replace '\s+',' ').Trim() }
    }
  }
  try { $proc.WaitForExit(30000) | Out-Null } catch { }
}
try { $summary.exit = $proc.ExitCode } catch { $summary.exit = $null }
# leftover cleanup for normal exits too: only by job, never by unproven pid
if ($null -ne $summary.exit -and -not $timedOut -and $jobHandle -ne [IntPtr]::Zero -and $summary.job.assigned) {
  $summary.job.activeAfterRun = Get-JobActive $jobHandle
  if ($null -ne $summary.job.activeAfterRun -and [int]$summary.job.activeAfterRun -gt 0) {
    $summary.job.leftoverTerminated = [Ds1Job]::TerminateJobObject($jobHandle, 125)
    Start-Sleep -Milliseconds 500
    $summary.job.activeAfterLeftoverCleanup = Get-JobActive $jobHandle
  }
}
# ---------------- cleanup verification (explicit observation) ----------------
$summary.cleanupGraceSec = $CleanupGraceSec
$graceDeadline = (Get-Date).AddSeconds($CleanupGraceSec)
$cleanupSw = [Diagnostics.Stopwatch]::StartNew()
$alive = @()
while ($true) {
  $o = Get-ProcRowsOrFail
  if (-not $o.ok) {
    $summary.observationFailed = $true; $summary.observationError = $o.error
    $summary.cleanupVerified = $null
    break
  }
  $states = Get-OwnedAliveStates $owned $o.rows $protected
  $alive = @($states.alive)
  if ($alive.Count -eq 0) { break }
  if ((Get-Date) -ge $graceDeadline) { break }
  Start-Sleep -Milliseconds 250
}
$cleanupSw.Stop()
$summary.cleanupWaitSeconds = [Math]::Round($cleanupSw.Elapsed.TotalSeconds, 3)
$summary.stillAliveAfterCleanup = $alive
if (-not $summary.observationFailed) { $summary.cleanupVerified = ($alive.Count -eq 0) }
if ($env:DS1_R2_FAULT -eq 'cleanup_verification') {
  $summary.injectedFault = 'cleanup_verification'
  $summary.cleanupVerified = $false
  $summary.stillAliveAfterCleanup = @([ordered]@{ pid = -1; name = 'injected-fault'; note = 'no real process; gate-path test only' })
}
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
$summary.gates.observation = $(if ($summary.observationFailed) { 'failed' } else { 'ok' })
$summary.gates.controlScope = $(if ($summary.job.assigned) { 'job-object' } elseif ($summary.job.created) { 'job-created-not-assigned' } else { 'tree-only' })
$summary.ownedProcesses = @($owned.Values | ForEach-Object { [ordered]@{ pid = $_.pid; parent = $_.parent; name = $_.name; creation = ('' + $_.creation) } })
$summary.unprovenDescendants = @($unproven)
$summary.rejectedReusedParents = @($rejected)
# ---------------- exit gates ----------------
if ($summary.observationFailed) { Emit-And-Exit 8 ('process observation failed during the run: ' + $summary.observationError) }
if ($summary.job.assigned) {
  if ($summary.job.killOnClose -ne $true) { Emit-And-Exit 9 'job kill-on-close was not confirmed; process control is not accepted' }
  if ($timedOut) {
    if ($summary.job.terminated -ne $true -or $null -eq $summary.job.activeAfterTerminate -or [int]$summary.job.activeAfterTerminate -ne 0 -or $summary.cleanupVerified -ne $true) {
      Emit-And-Exit 7 'hard-timeout cleanup was not confirmed by successful job termination, zero active processes and owned-process verification'
    }
  } else {
    if ($null -eq $summary.job.activeAfterRun) { Emit-And-Exit 8 'final job active-process query was unavailable' }
    if ([int]$summary.job.activeAfterRun -gt 0 -and ($summary.job.leftoverTerminated -ne $true -or $null -eq $summary.job.activeAfterLeftoverCleanup -or [int]$summary.job.activeAfterLeftoverCleanup -ne 0)) {
      Emit-And-Exit 7 'leftover job processes were not confirmed terminated and absent'
    }
  }
}

if ($timedOut -and -not $summary.job.assigned) { Emit-And-Exit 9 ('hard timeout under tree-only scope: reparented or short-lived-parent descendants cannot be enumerated, so the timeout is NOT claimed as handled (unproven=' + $unproven.Count + ')') }
if ($unproven.Count -gt 0 -and -not $summary.job.assigned) { Emit-And-Exit 9 ('unproven descendants and no job object: the run scope cannot be proven, refusing to claim control (unproven=' + $unproven.Count + ')') }
if ($timedOut) { Emit-And-Exit 124 ('hard timeout after ' + $HardTimeoutSec + ' s; job terminated and verified empty; controlScope=' + $summary.gates.controlScope) }
if (-not $summary.cleanupVerified) { Emit-And-Exit 7 ('owned processes still alive or not observable after cleanup; unproven=' + $unproven.Count) }
if ($business.Count -eq 0) { Emit-And-Exit 3 'no test matched the exact name; nothing was verified' }
if ($business.Count -gt 1) { Emit-And-Exit 4 ('the exact name matched ' + $business.Count + ' tests; refusing an ambiguous run') }
$case = $business[0]
if ($case.name -cne $NamePattern) { Emit-And-Exit 5 'the single matched case name differs from the requested one' }
if ($null -eq $case.doneMs) { Emit-And-Exit 6 'the case started but produced no testDone event (missing terminal state)' }
if ($case.result -ne 'success') { Emit-And-Exit 1 ('the case did not pass: ' + $case.result) }
if ($null -eq $machineDone) { Emit-And-Exit 6 'the run produced no machine done event' }
if (-not [bool]$machineDone.success) { Emit-And-Exit 6 'the machine done event reports success=false' }
if ($null -eq $summary.exit -or [int]$summary.exit -ne 0) { Emit-And-Exit 6 'the root process exit was missing or nonzero despite successful machine events' }
if (-not $summary.job.assigned) { Emit-And-Exit 9 ('tree-only scope: reparented descendants cannot be proven, so this run does not claim success (jobCreated=' + $summary.job.created + ', unproven=' + $unproven.Count + ')') }
Emit-And-Exit 0 'exactly one requested case ran in its own process, passed, and the job-owned tree was verified gone'