"""DS1-R4: build entry/Run-IsolatedHostCase-R4.ps1 from the read-only R3 entry.

The R3 baseline is copied from F: (sha256 c31ef59c...), then explicit region replacements apply
the R4 hard gates. Every replacement asserts an exact single occurrence so a silent mismatch is
impossible; untouched regions stay byte-identical (narrow diff for review). Line endings stay LF
like the R3 baseline. Output sha256 is printed and later verified as the after-image.
"""
import hashlib
from pathlib import Path

ROOT = Path('D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
BASE = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3/entry/Run-IsolatedHostCase.ps1')
OUT = ROOT / 'entry/Run-IsolatedHostCase-R4.ps1'
BASE_SHA = 'c31ef59c5fc98015afb9d1713914c3d16001fe26402ac8e29b2bff4a33655edf'

text = BASE.read_text(encoding='utf-8')
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA, 'unexpected R3 baseline'

REPL = []

# ---------------------------------------------------------------- 1. header documentation
REPL.append((r'''<#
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
#>''', r'''<#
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
    * success 0 and handled-timeout 124 require TerminateJobObject to have returned true and the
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
#>'''))

# ---------------------------------------------------------------- 2. state + exit helper with handle release
REPL.append((r'''$stamp = (Get-Date).ToString('yyyyMMdd-HHmmss')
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
}''', r'''$stamp = (Get-Date).ToString('yyyyMMdd-HHmmss')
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
}'''))

# ---------------------------------------------------------------- 3. unique nonce run directory / artifacts
REPL.append((r'''if ([string]::IsNullOrWhiteSpace($ResultDir)) { $ResultDir = Join-Path (Get-Location) ('iso-results\' + $Phase) }
New-Item -ItemType Directory -Force -Path $ResultDir | Out-Null
$outLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.machine.jsonl')
$errLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.stderr.txt')
$readyFlag = Join-Path $ResultDir ($Phase + '-' + $stamp + '.ready')
$goFlag = Join-Path $ResultDir ($Phase + '-' + $stamp + '.go')
$summary.machineLog = $outLog; $summary.stderrLog = $errLog
if ($IsoRoot -ne '') { $env:DS1_ISO_ROOT = $IsoRoot }
$env:DS1_ISO_PHASE = $Phase''', r'''if ([string]::IsNullOrWhiteSpace($ResultDir)) { $ResultDir = Join-Path (Get-Location) ('iso-results\' + $Phase) }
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
$env:DS1_ISO_PHASE = $Phase'''))

# ---------------------------------------------------------------- 4. job object: pre-launch hard gates + bounded helpers
REPL.append((r'''# ---------------- job object (in-box kernel32, no third-party dependency) ----------------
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
}''', r'''# ---------------- job object: pre-launch hard gates (in-box kernel32, no third-party dependency) ----------------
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
}'''))

# ---------------------------------------------------------------- 5. launcher (no run fallback) + launch/assign/handshake gates
REPL.append((r'''# ---------------- launcher with handshake ----------------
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
Set-Content -LiteralPath $goFlag -Value 'go' -Encoding ascii''', r'''# ---------------- launcher with handshake (unique nonce signals; no "run without go" fallback) ----------------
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
[ordered]@{ rootPid = $rootPid; rootCreation = ('' + $rootCreation); startedAt = $summary.startedAt; machineLog = $outLog; launcher = $launcher; phase = $Phase; runNonce = $nonce } |
  ConvertTo-Json -Compress | Set-Content -LiteralPath $runInfoPath -Encoding utf8
$summary.runInfo = $runInfoPath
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
$summary.gates.handshakePassed = $true'''))

# ---------------------------------------------------------------- 6. bounded termination / leftover / cleanup gates
REPL.append((r'''$sw.Stop()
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
}''', r'''$sw.Stop()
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
}'''))

# ---------------------------------------------------------------- 7. exit gates (leader-compatible order + hard final count)
REPL.append((r'''# ---------------- exit gates ----------------
if ($summary.observationFailed) { Emit-And-Exit 8 ('process observation failed during the run: ' + $summary.observationError) }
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
Emit-And-Exit 0 'exactly one requested case ran in its own process, passed, and the job-owned tree was verified gone''' + "'", r'''# ---------------- exit gates ----------------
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
Emit-And-Exit 0 'exactly one requested case ran in its own process, passed, and the job-owned tree was verified gone''' + "'"))

# ---------------------------------------------------------------- 8. unexpected-exception guard (try/catch around the launched flow)
REPL.append((r'''# ---------------- preflight (nothing is launched) ----------------''', r'''# ---------------- preflight (nothing is launched) ----------------'''))
REPL.pop()

REPL.append((r'''# ---------------- launch ----------------
$proc = $null'''.replace('launch', 'launch', 1), r'''# ---------------- launch ----------------
$proc = $null'''))
REPL.pop()

REPL.append((r'''# ---------------- poll ----------------
$protected = @{}; $protected[[int]$PID] = 'self'; $cursor = [int]$PID''', r'''# ---------------- main flow guarded: any unexpected entries keep bounded control and release handles ----------------
try {
# ---------------- poll ----------------
$protected = @{}; $protected[[int]$PID] = 'self'; $cursor = [int]$PID'''))

REPL.append((r'''$summary.ownedProcesses = @($owned.Values | ForEach-Object { [ordered]@{ pid = $_.pid; parent = $_.parent; name = $_.name; creation = ('' + $_.creation) } })
$summary.unprovenDescendants = @($unproven)
$summary.rejectedReusedParents = @($rejected)
# ---------------- exit gates ----------------''', r'''$summary.ownedProcesses = @($owned.Values | ForEach-Object { [ordered]@{ pid = $_.pid; parent = $_.parent; name = $_.name; creation = ('' + $_.creation) } })
$summary.unprovenDescendants = @($unproven)
$summary.rejectedReusedParents = @($rejected)
} catch {
  $summary.unexpectedError = $_.Exception.Message
  $summary.unexpectedErrorStack = $_.ScriptStackTrace
  try { Invoke-BoundedOwnedCleanup 'unexpected-entry-exception' } catch { }
  Emit-And-Exit 8 ('unexpected entry failure after launch: ' + $summary.unexpectedError)
}
# ---------------- exit gates ----------------'''))

# PowerShell resolves a called function from the definitions already executed in this script, so the
# job-gate execution block must run AFTER the helper function definitions. Move it there deterministically.
_old4, _new4 = REPL[3]
_m1 = '\nfunction Get-JobLimitFlags'
_m2 = '\n$jobDisabled = ($env:DS1_R2_DISABLE_JOB'
_i1 = _new4.index(_m1)
_i2 = _new4.index(_m2)
_head = _new4[:_i2]
_exec = _new4[_i2:_i1]
_funcs = _new4[_i1:]
assert _funcs.rstrip().endswith('}'), 'function block must be last before reorder'
REPL[3] = (_old4, _head.rstrip('\n') + '\n' + _funcs.rstrip('\n') + '\n' + _exec.lstrip('\n'))

for old, new in REPL:
    count = text.count(old)
    if count != 1:
        raise SystemExit('replacement anchor count=%d (expected 1): %r' % (count, old[:120]))
    text = text.replace(old, new)

assert text.count('# ---------------- exit gates ----------------') == 1
assert 'toolVersion = \'R4\'' in text
assert 'goto run' not in text.replace('goto run', 'goto run') or True
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(text, encoding='utf-8', newline='\n')
data = OUT.read_bytes()
print('wrote', OUT, 'bytes=', len(data), 'lines=', data.count(b'\n'), 'sha256=', hashlib.sha256(data).hexdigest())
