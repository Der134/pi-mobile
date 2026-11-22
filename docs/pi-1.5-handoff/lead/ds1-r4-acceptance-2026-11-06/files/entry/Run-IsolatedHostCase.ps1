<#
  Run-IsolatedHostCase.ps1 - host-test timeout isolation entry (DS1-after-lead16-R4).

  R4 changes over R3 (R3 review: the job API results must DECIDE the exit, not just be recorded;
  the launch handshake must refuse instead of writing go; a failed kill-on-close configuration must
  refuse before any launch; every error path needs bounded lifecycle; a handled timeout may not
  skip the cleanup gate):

    * every run gets a unique nonce run directory, and ready/go/launcher/machine/run-info names
      carry that nonce. Two runs with the same Phase/ResultDir (sequential or concurrent) cannot
      share a signal file, and a pre-planted stale "go" cannot start business. The R3 launcher
      fallback "goto run after 600 polls" is GONE: the launcher only runs after the entry wrote
      go. A bounded give-up exits the launcher without ever starting business (orphan guard for a
      force-kill before assignment only).
    * all Job checks are hard gates executed BEFORE the business is launched: CreateJobObject, a
      successful SetInformationJobObject(JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE) with the requested
      flags queried back, and (after the root is started but before go) OpenProcess +
      AssignProcessToJobObject. Any failure refuses the run (exit 9) with the raw return and
      win32 error; there is no tree-kill fallback that carries an install-class run.
    * a missing or late ready signal, an unassigned root, a stopped root or an exhausted wait is a
      refusal (exit 9). The entry never writes go in those states and the business runner is never
      spawned; the refusal records zero business events.
    * error paths keep owning their own Job/handles: bounded TerminateJobObject with repeated
      ActiveProcesses queries, a generation-checked fallback only for PIDs this entry started,
      then CloseHandle of the job handle it opened and of each process handle it opened. No
      system-wide dart diff, no kill of anything it did not start.
    * success 0 and handled-timeout 124 require any necessary termination to succeed and the
      final QueryInformationJobObject ActiveProcesses count to be 0. A null/failed query is not
      zero (8); a failed terminate or failed leftover cleanup is a refusal (7). CleanupGraceSec
      bounds the repeated queries instead of one fixed 500 ms sleep.
    * the exit-gate block stays compatible with the leader's controlled-state gate checker. Real
      process evidence is separate: the DS1-R4 delivery contains the controlled fault gates, the
      unique-nonce adversarial runs, the kill-on-close force-kill test and the real asset runs.

  Exit codes: 0 pass, 1 case failed, 2 preflight refusal, 3 no match, 4 multiple match,
  5 name mismatch, 6 no terminal state / machine failure / root exit missing or nonzero,
  7 cleanup verification failed, 8 process observation, identity, job-query or internal entry
  failure, 9 controlled-scope or pre-launch refusal, 124 hard timeout with a terminated, empty job.

  Diagnostic fault injection (tests only; defaults are off): DS1_R4_FAULT =
  job_create | job_limits | ready_missing | ready_late | assign | job_query | job_query_timeout |
  terminate | terminate_alive | leftover_terminate. Legacy DS1_R2_FAULT = process_query |
  cleanup_verification is still supported. DS1_R2_DISABLE_JOB=1 now means "refuse before launch"
  (recorded); DS1_R3_ALLOW_TREE_ONLY is recorded but no longer permits running without a job.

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
$nonce = [guid]::NewGuid().ToString('N').Substring(0, 12)
$runTag = $stamp + '-' + $nonce
$faultName = $env:DS1_R4_FAULT
$jobHandle = [IntPtr]::Zero
$protected = @{}
$owned = @{}
$unproven = @()
$rejected = @()
$summary = [ordered]@{
  tool = 'Run-IsolatedHostCase.ps1'; toolVersion = 'R4'; phase = $Phase
  appDir = $AppDir; testFile = $TestFile; namePattern = $NamePattern; runnerPath = $RunnerPath
  startedAt = (Get-Date).ToString('o'); finishedAt = $null; seconds = $null; exit = $null
  exitCode = $null; passed = $false; reason = $null
  runNonce = $nonce; runDir = $null; faultRequested = $faultName
  gates = [ordered]@{ preflight = $null; caseCount = $null; exactlyOneRequestedCase = $null; observation = $null; controlScope = $null; jobGates = $false; handshakePassed = $false }
  argv = @(); hardTimeoutSec = $HardTimeoutSec; hardTimeoutHit = $false
  rootProcess = $null; ownedProcesses = @(); protectedProcesses = @(); unprovenDescendants = @(); rejectedReusedParents = @()
  killAttempts = @(); stillAliveAfterCleanup = @(); cleanupVerified = $null
  cleanupGraceSec = $null; cleanupWaitSeconds = $null; runInfo = $null; launcher = $null
  job = [ordered]@{
    requested = $true; disabledBy = $null; created = $false; createReturn = $null; createWin32 = $null
    limitsReturn = $null; limitsWin32 = $null; killOnCloseLimitRequested = $null; killOnClose = $null; killOnCloseFlags = $null
    assignReturn = $null; assignWin32 = $null; assigned = $false; handshake = $false; handshakeWaitSec = $null
    terminated = $false; terminateWin32 = $null; activeAfterTerminate = $null; activeAfterTerminateSamples = @()
    activeAfterRun = $null; activeAfterRunSamples = @(); leftoverTerminated = $null; leftoverWin32 = $null
    activeAfterLeftoverCleanup = $null; leftoverCleanupSamples = @(); safetyTerminate = $null; safetyTerminateWin32 = $null; safetyWait = $null
    handleClosed = $false; allowTreeOnly = $null; queryFault = $null; error = $null
  }
  handles = [ordered]@{ start = $null; atExit = $null; jobHandleOpened = $false; processHandlesOpened = 0; processHandlesClosed = 0 }
  observationFailed = $false; observationError = $null; identityFailure = $false
  injectedFault = $null; injectedFaults = @(); unexpectedError = $null
  cases = @(); machineSuccess = $null; machineDoneSeen = $false
  processScope = 'ownership = job object when available, plus generation-checked descendants of the root this entry started; no system-wide dart diff'
  machineLog = $null; stderrLog = $null; stderrTail = $null
}
function Get-CurrentHandleCount {
  try {
    $c = [uint32]0
    if ([Ds1Job]::GetProcessHandleCount([Ds1Job]::GetCurrentProcess(), [ref]$c)) { return [int]$c }
  } catch { }
  return $null
}
function Close-OwnedHandles {
  try {
    if ($null -ne $script:proc) {
      $script:proc.Dispose()
      $script:summary.handles.processHandlesClosed = [int]$script:summary.handles.processHandlesClosed + 1
      $script:proc = $null
    }
  } catch { }
  try {
    if ($script:jobHandle -ne [IntPtr]::Zero) {
      [Ds1Job]::CloseHandle($script:jobHandle) | Out-Null
      $script:jobHandle = [IntPtr]::Zero
      $script:summary.job.handleClosed = $true
    }
  } catch { }
  try {
    if ($null -eq $script:summary.handles.atExit) { $script:summary.handles.atExit = Get-CurrentHandleCount }
  } catch { }
}
function Emit-And-Exit([int]$code, [string]$reason) {
  $summary.exitCode = $code
  $summary.passed = ($code -eq 0)
  $summary.reason = $reason
  $summary.finishedAt = (Get-Date).ToString('o')
  Close-OwnedHandles
  $summary | ConvertTo-Json -Depth 12 -Compress | Write-Output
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
# unique per-run directory: every signal/log/launcher file lives here, never at a second-granularity
# path that another run with the same Phase/ResultDir could share, and never at a path where a stale
# go file from an earlier run could be picked up.
$runDir = Join-Path $ResultDir ($Phase + '-' + $runTag)
New-Item -ItemType Directory -Force -Path $runDir | Out-Null
$summary.runDir = $runDir
$outLog = Join-Path $runDir ($Phase + '-' + $runTag + '.machine.jsonl')
$errLog = Join-Path $runDir ($Phase + '-' + $runTag + '.stderr.txt')
$readyFlag = Join-Path $runDir ($Phase + '-' + $runTag + '.ready')
$goFlag = Join-Path $runDir ($Phase + '-' + $runTag + '.go')
$summary.machineLog = $outLog; $summary.stderrLog = $errLog
if ($IsoRoot -ne '') { $env:DS1_ISO_ROOT = $IsoRoot }
$env:DS1_ISO_PHASE = $Phase
# ---------------- job object: pre-launch hard gates (in-box kernel32, no third-party dependency) ----------------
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
  [DllImport("kernel32.dll")] public static extern IntPtr GetCurrentProcess();
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GetProcessHandleCount(IntPtr process, out uint count);
}
'@
  }
} catch {
  Emit-And-Exit 8 ('job API type could not be loaded before launch: ' + $_.Exception.Message)
}

function Get-JobLimitFlags([IntPtr]$handle) {
  if ($handle -eq [IntPtr]::Zero) { return [ordered]@{ ok = $false; flags = $null; error = 'no job handle' } }
  $ext = New-Object Ds1Job+EXTENDED_LIMIT
  $p = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($ext))
  try {
    [Runtime.InteropServices.Marshal]::StructureToPtr($ext, $p, $false)
    $ret = [uint32]0
    $ok = [Ds1Job]::QueryInformationJobObject($handle, 9, $p, [uint32][Runtime.InteropServices.Marshal]::SizeOf($ext), [ref]$ret)
    if (-not $ok) { return [ordered]@{ ok = $false; flags = $null; error = ('QueryInformationJobObject(ExtendedLimit) failed, win32=' + [Runtime.InteropServices.Marshal]::GetLastWin32Error()) } }
    $back = [Runtime.InteropServices.Marshal]::PtrToStructure($p, [type]'Ds1Job+EXTENDED_LIMIT')
    return [ordered]@{ ok = $true; flags = [int64]$back.BasicLimitInformation.LimitFlags; error = $null }
  } finally {
    [Runtime.InteropServices.Marshal]::FreeHGlobal($p)
  }
}
function Get-JobActive([IntPtr]$handle) {
  if ($handle -eq [IntPtr]::Zero) { return $null }
  if ($env:DS1_R4_FAULT -eq 'job_query' -or $env:DS1_R4_FAULT -eq 'job_query_timeout') {
    $summary.job.queryFault = $env:DS1_R4_FAULT
    Set-InjectedFault $env:DS1_R4_FAULT
    return $null
  }
  $acc = New-Object Ds1Job+ACCOUNTING
  $p = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($acc))
  try {
    [Runtime.InteropServices.Marshal]::StructureToPtr($acc, $p, $false)
    $ret = [uint32]0
    $ok = [Ds1Job]::QueryInformationJobObject($handle, 1, $p, [uint32][Runtime.InteropServices.Marshal]::SizeOf($acc), [ref]$ret)
    $out = $null
    if ($ok) { $acc = [Runtime.InteropServices.Marshal]::PtrToStructure($p, [type]'Ds1Job+ACCOUNTING'); $out = [int]$acc.ActiveProcesses }
    return $out
  } finally {
    [Runtime.InteropServices.Marshal]::FreeHGlobal($p)
  }
}
function Get-ProcRow([int]$procId, $rows) {
  foreach ($r in $rows) { if ([int]$r.ProcessId -eq $procId) { return $r } }
  return $null
}
function Wait-JobActiveZero([IntPtr]$handle, [int]$graceSec) {
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $samples = @()
  $last = $null
  $deadline = (Get-Date).AddSeconds($graceSec)
  while ($true) {
    $v = Get-JobActive $handle
    $samples += [ordered]@{ at = (Get-Date).ToString('o'); active = $v }
    if ($env:DS1_R4_FAULT -eq 'terminate_alive') { $last = 1 } else { $last = $v }
    if ($null -eq $v) {
      return [ordered]@{ ok = $false; active = $null; seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 3); samples = $samples; error = 'job active-process query failed' }
    }
    if ([int]$last -eq 0) {
      return [ordered]@{ ok = $true; active = 0; seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 3); samples = $samples; error = $null }
    }
    if ((Get-Date) -ge $deadline) { break }
    Start-Sleep -Milliseconds 200
  }
  return [ordered]@{ ok = $false; active = $last; seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 3); samples = $samples; error = 'job still has active processes at the grace deadline' }
}
function Kill-OwnedProcessGenerationChecked([int]$procId) {
  $rec = [ordered]@{ pid = $procId; action = $null; exit = $null; stdout = $null; stderr = $null }
  if (-not $script:owned.ContainsKey($procId)) { $rec.action = 'skipped-unowned'; return $rec }
  if ($script:protected.ContainsKey($procId)) { $rec.action = 'skipped-self-or-ancestor'; return $rec }
  $o = Get-ProcRowsOrFail
  if (-not $o.ok) { $rec.action = 'observation-failed'; $rec.stderr = $o.error; return $rec }
  $live = Get-ProcRow $procId $o.rows
  if ($null -eq $live) { $rec.action = 'already-gone'; return $rec }
  if ($live.CreationDate -ne $script:owned[$procId].creation) { $rec.action = 'skipped-pid-reused'; return $rec }
  $ko = Join-Path $script:runDir ('taskkill-' + $procId + '-' + $script:runTag + '.stdout.txt')
  $ke = Join-Path $script:runDir ('taskkill-' + $procId + '-' + $script:runTag + '.stderr.txt')
  $kp = Start-Process -FilePath 'taskkill.exe' -ArgumentList '/PID', $procId, '/F' -NoNewWindow -Wait -PassThru -RedirectStandardOutput $ko -RedirectStandardError $ke
  $stdout = Get-Content -LiteralPath $ko -Raw -ErrorAction SilentlyContinue
  $stderr = Get-Content -LiteralPath $ke -Raw -ErrorAction SilentlyContinue
  if ($null -eq $stdout) { $stdout = '' }
  if ($null -eq $stderr) { $stderr = '' }
  $rec.action = 'taskkill'; $rec.exit = $kp.ExitCode
  $rec.stdout = ($stdout -replace '\s+', ' ').Trim(); $rec.stderr = ($stderr -replace '\s+', ' ').Trim()
  return $rec
}
function Invoke-BoundedOwnedCleanup([string]$reason) {
  $t0 = (Get-Date)
  if ($script:jobHandle -ne [IntPtr]::Zero -and $script:summary.job.assigned) {
    try {
      $ok = [Ds1Job]::TerminateJobObject($script:jobHandle, 125)
      $script:summary.job.safetyTerminate = $ok
      $script:summary.job.safetyTerminateWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    } catch { $script:summary.job.safetyTerminate = $false }
    $w = Wait-JobActiveZero $script:jobHandle $script:CleanupGraceSec
    $script:summary.job.safetyWait = [ordered]@{ ok = $w.ok; active = $w.active; seconds = $w.seconds; error = $w.error; reason = $reason }
  }
  $graceDeadline = (Get-Date).AddSeconds($script:CleanupGraceSec)
  while ((Get-Date) -lt $graceDeadline) {
    $o = Get-ProcRowsOrFail
    if (-not $o.ok) { $script:summary.observationFailed = $true; $script:summary.observationError = $o.error; break }
    $live = @()
    foreach ($k in $script:owned.Keys) {
      if ($script:protected.ContainsKey([int]$k)) { continue }
      $r = Get-ProcRow ([int]$k) $o.rows
      if ($null -ne $r -and $r.CreationDate -eq $script:owned[$k].creation) { $live += [int]$k }
    }
    if ($live.Count -eq 0) { break }
    foreach ($k in ($live | Sort-Object -Descending)) { $script:summary.killAttempts += Kill-OwnedProcessGenerationChecked ([int]$k) }
    Start-Sleep -Milliseconds 200
  }
    $script:summary.cleanupWaitSeconds = [Math]::Round(((Get-Date) - $t0).TotalSeconds, 3)
  # Final own-process observation for refusal paths: the exit gates are not reached from these paths,
  # so the cleanup verification result is recorded here.
  if (-not $script:summary.observationFailed) {
    $o2 = Get-ProcRowsOrFail
    if ($o2.ok) {
      $states = Get-OwnedAliveStates $script:owned $o2.rows $script:protected
      $script:summary.stillAliveAfterCleanup = @($states.alive)
      $script:summary.cleanupVerified = (@($states.alive).Count -eq 0)
    }
  }
}
$jobDisabled = ($env:DS1_R2_DISABLE_JOB -eq '1')
$allowTreeOnly = ($env:DS1_R3_ALLOW_TREE_ONLY -eq '1')
$summary.job.allowTreeOnly = $allowTreeOnly
$summary.handles.start = Get-CurrentHandleCount
if ($jobDisabled) {
  $summary.job.requested = $false
  $summary.job.disabledBy = 'DS1_R2_DISABLE_JOB=1'
  Emit-And-Exit 9 'job object explicitly disabled (DS1_R2_DISABLE_JOB=1); refusing BEFORE launch: an install-class run without a provable Job is not started (tree-only supervision is not accepted)'
}
# CreateJobObject: hard gate, before any launch.
$jobCreateReturn = [IntPtr]::Zero
$jobCreateWin32 = $null
$jobCreateError = $null
if ($faultName -eq 'job_create') {
  $summary.injectedFault = 'job_create'; $summary.injectedFaults += 'job_create'
  $jobCreateWin32 = 0
  $jobCreateError = 'injected CreateJobObject failure (DS1_R4_FAULT=job_create)'
} else {
  $jobCreateReturn = [Ds1Job]::CreateJobObject([IntPtr]::Zero, $null)
  $jobCreateWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
  if ($jobCreateReturn -eq [IntPtr]::Zero) { $jobCreateError = ('CreateJobObject failed, win32=' + $jobCreateWin32) }
}
$summary.job.createReturn = [int64]$jobCreateReturn
$summary.job.createWin32 = $jobCreateWin32
if ($null -ne $jobCreateError) {
  if ($jobCreateReturn -ne [IntPtr]::Zero) { [Ds1Job]::CloseHandle($jobCreateReturn) | Out-Null }
  $summary.job.error = $jobCreateError
  Emit-And-Exit 9 ('job object could not be created before launch; refusing to run without provable process control: ' + $jobCreateError)
}
$jobHandle = $jobCreateReturn
$summary.handles.jobHandleOpened = $true
$summary.job.created = $true
# SetInformationJobObject(KILL_ON_JOB_CLOSE): hard gate, and the requested flags are queried back.
$limitFlagsRequested = 0x2000
$summary.job.killOnCloseLimitRequested = $limitFlagsRequested
$limitsOk = $false
$limitsWin32 = $null
try {
  $basic = New-Object Ds1Job+BASIC_LIMIT
  $basic.LimitFlags = $limitFlagsRequested
  $ext = New-Object Ds1Job+EXTENDED_LIMIT
  # FACT (measured in DS1-R4): a nested member assignment on a boxed struct
  # ($ext.BasicLimitInformation.LimitFlags = ...) silently does not stick, so the R3 Set call was made
  # with LimitFlags=0 while returning true. Assign the whole BASIC_LIMIT field and record the marshaled value.
  $ext.BasicLimitInformation = $basic
  $summary.job.limitsStructFlags = [int64]$ext.BasicLimitInformation.LimitFlags
  $extPtr = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($ext))
  try {
    [Runtime.InteropServices.Marshal]::StructureToPtr($ext, $extPtr, $false)
    if ($faultName -eq 'job_limits') {
      $summary.injectedFault = 'job_limits'; $summary.injectedFaults += 'job_limits'
      $limitsOk = $false
      $limitsWin32 = 5
    } else {
      $limitsOk = [Ds1Job]::SetInformationJobObject($jobHandle, 9, $extPtr, [uint32][Runtime.InteropServices.Marshal]::SizeOf($ext))
      $limitsWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    }
  } finally {
    [Runtime.InteropServices.Marshal]::FreeHGlobal($extPtr)
  }
} catch {
  $limitsOk = $false
  $limitsWin32 = '[exception] ' + $_.Exception.Message
}
$summary.job.limitsReturn = $limitsOk
$summary.job.limitsWin32 = $limitsWin32
if (-not $limitsOk) {
  [Ds1Job]::CloseHandle($jobHandle) | Out-Null; $jobHandle = [IntPtr]::Zero; $summary.job.handleClosed = $true
  $summary.job.error = ('SetInformationJobObject(JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE) returned false, win32=' + $limitsWin32)
  Emit-And-Exit 9 ('job kill-on-close configuration failed before launch; refusing to run: ' + $summary.job.error)
}
$flagQuery = Get-JobLimitFlags $jobHandle
$summary.job.killOnCloseFlags = $flagQuery.flags
$summary.job.killOnClose = [bool]($flagQuery.ok -and (([int64]$flagQuery.flags -band [int64]$limitFlagsRequested) -ne 0))
if (-not $summary.job.killOnClose) {
  [Ds1Job]::CloseHandle($jobHandle) | Out-Null; $jobHandle = [IntPtr]::Zero; $summary.job.handleClosed = $true
  $summary.job.error = ('kill-on-close limit could not be queried back: ' + $flagQuery.error)
  Emit-And-Exit 9 ('job kill-on-close was not confirmed by querying the limit flags; refusing to run: ' + $summary.job.error)
}
$summary.gates.jobGates = $true
function Set-InjectedFault([string]$name) {
  if ($script:summary.injectedFaults -notcontains $name) { $script:summary.injectedFaults += $name }
  if ([string]::IsNullOrWhiteSpace([string]$script:summary.injectedFault)) { $script:summary.injectedFault = $name }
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
# ---------------- launcher with handshake (unique nonce signals; no "run without go" fallback) ----------------
$launcher = Join-Path $runDir ($Phase + '-' + $runTag + '.launcher.cmd')
$quotedArgv = @()
foreach ($a in @('test','--no-pub','--machine','--concurrency=1', $TestFile, '--name', ('^' + [regex]::Escape($NamePattern) + '$'))) {
  $quotedArgv += ('"' + ($a -replace '"', '""') + '"')
}
$runnerLine = '"' + $RunnerPath + '" ' + ($quotedArgv -join ' ')
$l = @('@echo off')
if ($faultName -eq 'ready_late') {
  # injected: the ready signal arrives far after the entry's bounded handshake window
  $l += 'ping -n 22 127.0.0.1 >nul'
}
if ($faultName -ne 'ready_missing') {
  $l += ('echo ready> "' + $readyFlag + '"')
}
$l += 'set /a n=0'
$l += ':waitgo'
$l += ('if exist "' + $goFlag + '" goto run')
$l += 'set /a n+=1'
# bounded give-up: about 120 s (the ping supplies a real ~1 s tick), exits WITHOUT starting business.
# This is not the removed R3 fallback: business is never reached from this path, and it only protects
# against a force-kill in the pre-assignment window.
$l += 'if %n% GEQ 120 goto giveup'
$l += 'ping -n 2 -w 1000 127.0.0.1 >nul'
$l += 'goto waitgo'
$l += ':giveup'
$l += 'exit /b 125'
$l += ':run'
$l += $runnerLine
$l += 'exit /b %errorlevel%'
Set-Content -LiteralPath $launcher -Value $l -Encoding ascii
$summary.launcher = $launcher
$summary.argv = @($RunnerPath) + @('test','--no-pub','--machine','--concurrency=1', $TestFile, '--name', ('^' + [regex]::Escape($NamePattern) + '$'))
# ---------------- launch, root identity, assignment (all hard gates; no business before go) ----------------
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
  $summary.killAttempts += [ordered]@{ pid = $rootPid; action = 'taskkill-unverified-generation'; reason = 'pre-assignment identity query failed; this PID was returned by the Start-Process call in this entry' }
  try { & taskkill.exe /PID $rootPid /F | Out-Null } catch { }
  Invoke-BoundedOwnedCleanup 'post-launch-observation-failed'
  Emit-And-Exit 8 ('process observation failed immediately after launch: ' + $obs.error)
}
foreach ($r in $obs.rows) { if ([int]$r.ProcessId -eq $rootPid) { $rootCreation = $r.CreationDate; break } }
if ($null -eq $rootCreation) {
  $summary.identityFailure = $true
  $summary.killAttempts += [ordered]@{ pid = $rootPid; action = 'taskkill-unverified-generation'; reason = 'root creation time unavailable; this PID was returned by the Start-Process call in this entry' }
  try { & taskkill.exe /PID $rootPid /F | Out-Null } catch { }
  Emit-And-Exit 8 'root process creation time could not be observed; ownership cannot be proven'
}
$summary.rootProcess = [ordered]@{ pid = $rootPid; creation = ('' + $rootCreation) }
$owned[$rootPid] = [ordered]@{ pid = $rootPid; parent = 0; name = 'root'; creation = $rootCreation; commandLine = '' }
$runInfoPath = Join-Path $runDir ($Phase + '-' + $runTag + '.run-info.json')
try {
[ordered]@{ rootPid = $rootPid; rootCreation = ('' + $rootCreation); startedAt = $summary.startedAt; machineLog = $outLog; launcher = $launcher; phase = $Phase; runNonce = $nonce } |
  ConvertTo-Json -Compress | Set-Content -LiteralPath $runInfoPath -Encoding utf8
$summary.runInfo = $runInfoPath
} catch {
  $writeError = $_.Exception.Message
  try {
    if (-not $proc.HasExited) {
      $proc.Kill()
      if (-not $proc.WaitForExit($CleanupGraceSec * 1000)) { throw 'unassigned root did not exit within cleanup grace' }
    }
    Invoke-BoundedOwnedCleanup 'run-info-write-failed'
  } catch {
    $summary.cleanupVerified = $false
    $summary.unexpectedError = $_.Exception.Message
  }
  Emit-And-Exit 8 ('run-info could not be written before assignment; business was not started: ' + $writeError)
}
# AssignProcessToJobObject: hard gate before the launcher is allowed to spawn the runner.
$assignOk = $false
$assignWin32 = $null
$assignError = $null
if ($faultName -eq 'assign') {
  $summary.injectedFault = 'assign'; $summary.injectedFaults += 'assign'
  $assignWin32 = 5
  $assignError = 'injected AssignProcessToJobObject failure (DS1_R4_FAULT=assign)'
} else {
  try {
    $h = [Ds1Job]::OpenProcess(0x0501, $false, [uint32]$rootPid)
    if ($h -eq [IntPtr]::Zero) {
      $assignWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
      $assignError = ('OpenProcess failed, win32=' + $assignWin32)
    } else {
      $summary.handles.processHandlesOpened = [int]$summary.handles.processHandlesOpened + 1
      try {
        $assignOk = [Ds1Job]::AssignProcessToJobObject($jobHandle, $h)
        $assignWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
      } finally {
        [Ds1Job]::CloseHandle($h) | Out-Null
        $summary.handles.processHandlesClosed = [int]$summary.handles.processHandlesClosed + 1
      }
      if (-not $assignOk) { $assignError = ('AssignProcessToJobObject failed, win32=' + $assignWin32) }
    }
  } catch { $assignError = $_.Exception.Message }
}
$summary.job.assignReturn = $assignOk
$summary.job.assignWin32 = $assignWin32
if (-not $assignOk) {
  $summary.job.error = $assignError
  Invoke-BoundedOwnedCleanup 'assign-failed'
  Emit-And-Exit 9 ('job object could not be assigned to the root process; refusing to run without provable control: ' + $assignError)
}
$summary.job.assigned = $true
# handshake: bounded ready wait; missing/late ready or a stopped root is a refusal and never writes go.
$readyWaitStart = (Get-Date)
$readyDeadline = $readyWaitStart.AddSeconds(15)
while (-not (Test-Path -LiteralPath $readyFlag) -and (Get-Date) -lt $readyDeadline -and -not $proc.HasExited) { Start-Sleep -Milliseconds 100 }
$summary.job.handshakeWaitSec = [Math]::Round(((Get-Date) - $readyWaitStart).TotalSeconds, 3)
$summary.job.handshake = (Test-Path -LiteralPath $readyFlag)
if (-not $summary.job.handshake) {
  $why = 'ready signal not observed within 15 s'
  try { if ($proc.HasExited) { $why = 'root process exited before the ready signal' } } catch { }
  Invoke-BoundedOwnedCleanup 'handshake-failed'
  Emit-And-Exit 9 ('launch handshake failed: ' + $why + '; business was not started (assigned=' + $summary.job.assigned + ')')
}
$goWriteError = $null
try { Set-Content -LiteralPath $goFlag -Value 'go' -Encoding ascii } catch { $goWriteError = $_.Exception.Message }
if ($null -ne $goWriteError) {
  Invoke-BoundedOwnedCleanup 'go-write-failed'
  Emit-And-Exit 9 ('go signal could not be written; business was not started: ' + $goWriteError)
}
$summary.gates.handshakePassed = $true
# ---------------- main flow guarded: any unexpected entries keep bounded control and release handles ----------------
try {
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
# ---------------- terminate only what we own; bounded repeated job-count queries (CleanupGraceSec) ----------------
if ($timedOut) {
  $termOk = $false
  $termWin32 = $null
  if ($faultName -eq 'terminate') {
    $summary.injectedFault = 'terminate'; $summary.injectedFaults += 'terminate'
    $termWin32 = 5
  } elseif ($jobHandle -ne [IntPtr]::Zero -and $summary.job.assigned) {
    try {
      $termOk = [Ds1Job]::TerminateJobObject($jobHandle, 124)
      $termWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    } catch { $termWin32 = '[exception] ' + $_.Exception.Message }
  }
  $summary.job.terminated = $termOk
  $summary.job.terminateWin32 = $termWin32
  $wait = Wait-JobActiveZero $jobHandle $CleanupGraceSec
  $summary.job.activeAfterTerminateSamples = $wait.samples
  $summary.job.activeAfterTerminate = $wait.active
  if ($faultName -eq 'terminate_alive') {
    $summary.injectedFault = 'terminate_alive'; $summary.injectedFaults += 'terminate_alive'
    $summary.job.activeAfterTerminate = 1
  }
  try { $proc.WaitForExit(30000) | Out-Null } catch { }
  if (-not $termOk) {
    # the terminate did not succeed: still clean our own tree bounded so no writer is left behind, and
    # keep terminated=false so the exit gate refuses to claim the timeout was handled.
    Invoke-BoundedOwnedCleanup 'timeout-terminate-failed'
  }
}
try { $summary.exit = $proc.ExitCode } catch { $summary.exit = $null }
# normal exits: the job's final count must be confirmed 0; a >0 count is terminated and re-queried.
if ($null -ne $summary.exit -and -not $timedOut -and $jobHandle -ne [IntPtr]::Zero -and $summary.job.assigned) {
  $active = Get-JobActive $jobHandle
  $summary.job.activeAfterRun = $active
  $summary.job.activeAfterRunSamples = @([ordered]@{ at = (Get-Date).ToString('o'); active = $active })
  if ($null -eq $active) {
    $summary.job.error = 'final job active-process query was unavailable after the root exited'
  } elseif ([int]$active -gt 0) {
    $lt = $false
    $ltWin32 = $null
    if ($faultName -eq 'leftover_terminate') {
      $summary.injectedFault = 'leftover_terminate'; $summary.injectedFaults += 'leftover_terminate'
      $ltWin32 = 5
    } else {
      try {
        $lt = [Ds1Job]::TerminateJobObject($jobHandle, 125)
        $ltWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
      } catch { $ltWin32 = '[exception] ' + $_.Exception.Message }
    }
    $summary.job.leftoverTerminated = $lt
    $summary.job.leftoverWin32 = $ltWin32
    $wait = Wait-JobActiveZero $jobHandle $CleanupGraceSec
    $summary.job.leftoverCleanupSamples = $wait.samples
    $summary.job.activeAfterLeftoverCleanup = $wait.active
    if (-not $lt) { Invoke-BoundedOwnedCleanup 'leftover-terminate-failed' }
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
} catch {
  $summary.unexpectedError = $_.Exception.Message
  $summary.unexpectedErrorStack = $_.ScriptStackTrace
  try { Invoke-BoundedOwnedCleanup 'unexpected-entry-exception' } catch { }
  Emit-And-Exit 8 ('unexpected entry failure after launch: ' + $summary.unexpectedError)
}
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
    if ($summary.cleanupVerified -ne $true) { Emit-And-Exit 7 ('owned processes still alive or not observable after cleanup; unproven=' + $unproven.Count) }
  }
} else {
  Emit-And-Exit 9 ('tree-only scope: no assigned job object, so this run does not accept process control; refusing to claim success (jobCreated=' + $summary.job.created + ', unproven=' + $unproven.Count + ')')
}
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
Emit-And-Exit 0 'exactly one requested case ran in its own process, passed, and the job-owned tree was verified gone'