# DS1-R4: real asset runs on the final entry bytes, one new process per case.
#   1. install-class singleton: "first save prepares bundled runtime then takes the common lock" (job-object)
#   2. new process afterwards: "first save fails closed if bundled runtime cannot be prepared"
# The product/test 120 s per-test gate is untouched; the entry hard-timeout budget is only the outer
# isolation bound. The 9-file suite is NOT run here and is not claimed.
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
$entry = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$appDir = Join-Path $Root 'repo/app'
$resDir = Join-Path $Root 'checks/real-runs'
New-Item -ItemType Directory -Force -Path $resDir | Out-Null
$runner = 'F:\flutter-sdk\bin\flutter.bat'
$realTest = 'test/host/leader_settings_closeout_test.dart'
function Read-Squash([string]$path) {
  if (-not (Test-Path -LiteralPath $path)) { return '' }
  $raw = Get-Content -LiteralPath $path -Raw -ErrorAction SilentlyContinue
  if ($null -eq $raw) { return '' }
  return (($raw -replace '\s+', ' ').Trim())
}
function Read-Summary([string]$path) { $raw = Read-Squash $path; if ($raw -eq '') { return $null }; try { return ($raw | ConvertFrom-Json) } catch { return $null } }
function Invoke-Real([string]$id, [string]$name, [int]$hardSec, [string]$phase) {
  $cmd = Join-Path $Root ('ops/real-' + $id + '.cmd')
  $lines = @(
    '@echo off',
    ('set "DS1_CLOSEOUT_ROOT=' + $Root + '"'),
    'set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"',
    ('set "DS1_CLOSEOUT_PHASE=' + $phase + '"'),
    ('set "DS1_ISO_ROOT=' + (Join-Path $Root 'iso') + '"'),
    ('pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "{2}" -NamePattern "{3}" -Phase {4} -HardTimeoutSec {5} -CleanupGraceSec 15 -ResultDir "{6}" -RunnerPath "{7}"' -f $entry, $appDir, $realTest, $name, $phase, $hardSec, $resDir, $runner),
    'exit /b %errorlevel%'
  )
  Set-Content -LiteralPath $cmd -Value $lines -Encoding ascii
  $summaryFile = Join-Path $resDir ($id + '.summary.json')
  $errFile = Join-Path $resDir ($id + '.entry-stderr.txt')
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $cmd -NoNewWindow -Wait -PassThru -RedirectStandardOutput $summaryFile -RedirectStandardError $errFile
  $sw.Stop()
  $s = Read-Summary $summaryFile
  $case = $null
  if ($s) { $case = @($s.cases | Where-Object { $_.name -notlike 'loading *' -and $_.name -ne '(tearDownAll)' }) | Select-Object -First 1 }
  return [ordered]@{
    id = $id; exit = $p.ExitCode; wallSeconds = [math]::Round($sw.Elapsed.TotalSeconds, 3)
    caseName = $(if ($case) { $case.name } else { $null }); caseResult = $(if ($case) { $case.result } else { $null })
    caseDurationMs = $(if ($case) { ($case.doneMs - $case.startMs) } else { $null })
    reason = $(if ($s) { $s.reason } else { 'NO_SUMMARY' })
    cleanupVerified = $(if ($s) { $s.cleanupVerified } else { $null }); controlScope = $(if ($s) { $s.gates.controlScope } else { $null })
    jobAssigned = $(if ($s) { $s.job.assigned } else { $null }); killOnClose = $(if ($s) { $s.job.killOnClose } else { $null })
    finalActive = $(if ($s) { $s.job.activeAfterRun } else { $null }); rootExit = $(if ($s) { $s.exit } else { $null })
    ownedCount = $(if ($s) { @($s.ownedProcesses).Count } else { $null }); stillAlive = $(if ($s) { @($s.stillAliveAfterCleanup).Count } else { $null })
    injectedFault = $(if ($s) { $s.injectedFault } else { $null }); unexpectedError = $(if ($s) { $s.unexpectedError } else { $null })
    summaryPath = $summaryFile; entryStderrPath = $errFile; cmdPath = $cmd
    machineLog = $(if ($s) { $s.machineLog } else { $null }); handles = $(if ($s) { $s.handles } else { $null })
  }
}
$out = @()
$install = Invoke-Real 'r4-real-install-singleton' 'first save prepares bundled runtime then takes the common lock' 300 'realinstall'
$out += $install
Write-Output ('{0,-30} exit={1} wall={2}s case={3} dur={4}ms scope={5} cleanup={6} finalActive={7}' -f $install.id, $install.exit, $install.wallSeconds, $install.caseResult, $install.caseDurationMs, $install.controlScope, $install.cleanupVerified, $install.finalActive)
$victim = Invoke-Real 'r4-real-victim-after-install' 'first save fails closed if bundled runtime cannot be prepared' 180 'realvictim'
$out += $victim
Write-Output ('{0,-30} exit={1} wall={2}s case={3} dur={4}ms scope={5} cleanup={6} finalActive={7}' -f $victim.id, $victim.exit, $victim.wallSeconds, $victim.caseResult, $victim.caseDurationMs, $victim.controlScope, $victim.cleanupVerified, $victim.finalActive)
$fail = @()
if ($install.exit -ne 0) { $fail += ('install singleton exit=' + $install.exit) }
if ($install.caseResult -ne 'success') { $fail += ('install caseResult=' + $install.caseResult) }
if (-not [bool]$install.cleanupVerified) { $fail += 'install cleanup not verified' }
if (-not [bool]$install.jobAssigned) { $fail += 'install not job-controlled' }
if ($null -ne $install.finalActive -and [int]$install.finalActive -ne 0) { $fail += ('install finalActive=' + $install.finalActive) }
if ($victim.exit -ne 0) { $fail += ('victim exit=' + $victim.exit) }
if ($victim.caseResult -ne 'success') { $fail += ('victim caseResult=' + $victim.caseResult) }
if (-not [bool]$victim.cleanupVerified) { $fail += 'victim cleanup not verified' }
$datasets = [ordered]@{ runs = $out; failures = $fail; ok = ($fail.Count -eq 0)
  scope = 'real asset runs in one new process per case on the final entry bytes; install singleton and the later victim are reported separately; this does NOT run or claim the 9-file suite, product performance, Android or device behaviour'
  nineFileSuite = [ordered]@{ run = $false; claim = 'NOT RUN / NOT CLAIMED'; reason = 'DS1-R4 scope is the host entry gate; the full 9-file suite is a separate DS4/DS5/DS6 acceptance item (OPEN-ITEMS)' }
  productPerformance = [ordered]@{ claimed = $false; note = 'caseDurationMs is this host run only; no 240 s or other product-performance claim is made and no staged flush was changed' }
}
$datasets | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $Root 'checks/REAL-CASE-RUNS-R4.json') -Encoding utf8
foreach ($f in $fail) { Write-Output ('  FAIL ' + $f) }
if ($fail.Count -gt 0) { exit 1 }
