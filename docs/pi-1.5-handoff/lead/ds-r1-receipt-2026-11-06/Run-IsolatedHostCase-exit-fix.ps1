<#
  Run-IsolatedHostCase.ps1 - host-test timeout isolation entry (DS1-after-lead16-R1).

  Why: package:test does NOT cancel a case's pending async work when the case's own
  timeout fires. Every later case in the same process/isolate can then read the same
  in-process installation state. This entry runs ONE install-touching host case in its
  own process, with a hard wall-clock kill, so a timed-out sample cannot reach later
  cases. It only manages the process tree it starts.

  Usage:
    & .\Run-IsolatedHostCase.ps1 -AppDir 'D:\task\repo\app' -TestFile 'test/host/x.dart' -NamePattern 'exact case name' -Phase p1 -IsoRoot 'D:\task\iso' -HardTimeoutSec 300

  Output: one JSON object on stdout; machine events are kept next to it.
#>
param(
  [Parameter(Mandatory=$true)][string]$AppDir,
  [Parameter(Mandatory=$true)][string]$TestFile,
  [string]$NamePattern = '',
  [string]$Phase = 'iso',
  [string]$IsoRoot = '',
  [int]$HardTimeoutSec = 300,
  [string]$ResultDir = ''
)
$ErrorActionPreference = 'Stop'
if ([string]::IsNullOrWhiteSpace($NamePattern)) { throw 'An exact nonempty case name is required; whole-file execution is refused' }
$flutter = 'F:\flutter-sdk\bin\flutter.bat'
if (-not (Test-Path -LiteralPath $flutter)) { throw "flutter not found: $flutter" }
if (-not (Test-Path -LiteralPath $AppDir)) { throw "app dir not found: $AppDir" }
if ([string]::IsNullOrWhiteSpace($ResultDir)) { $ResultDir = Join-Path (Get-Location) ('iso-results\' + $Phase) }
New-Item -ItemType Directory -Force -Path $ResultDir | Out-Null
$stamp = (Get-Date).ToString('yyyyMMdd-HHmmss')
$outLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.machine.jsonl')
$errLog = Join-Path $ResultDir ($Phase + '-' + $stamp + '.stderr.txt')
if ($IsoRoot -ne '') { $env:DS1_ISO_ROOT = $IsoRoot }
$env:DS1_ISO_PHASE = $Phase
$argv = @('test','--no-pub','--machine','--concurrency=1', $TestFile)
if ($NamePattern -ne '') { $argv += @('--name', ('^' + [regex]::Escape($NamePattern) + '$')) }
$before = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match 'flutter_tester|^dart$' } | ForEach-Object { $_.Id }
$sw = [Diagnostics.Stopwatch]::StartNew()
# Quote any argument that contains whitespace: Start-Process joins the list with spaces.
$quoted = @()
foreach ($a in $argv) {
  if ($a -match '\s') { $quoted += ('"' + $a + '"') } else { $quoted += $a }
}
$p = Start-Process -FilePath $flutter -ArgumentList $quoted -WorkingDirectory $AppDir -NoNewWindow -PassThru -RedirectStandardOutput $outLog -RedirectStandardError $errLog
$timedOut = $false
if (-not $p.WaitForExit($HardTimeoutSec * 1000)) {
  $timedOut = $true
  & taskkill.exe /PID $p.Id /T /F | Out-Null
  $p.WaitForExit(30000) | Out-Null
}
$sw.Stop()
$after = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match 'flutter_tester|^dart$' } | ForEach-Object { $_.Id }
$leaked = @($after | Where-Object { $before -notcontains $_ })
$events = @()
if (Test-Path -LiteralPath $outLog) {
  foreach ($line in Get-Content -LiteralPath $outLog) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    try { $events += ($line | ConvertFrom-Json) } catch { }
  }
}
$cases = @()
foreach ($e in $events) {
  if ($e.type -eq 'testStart' -and $e.test) {
    $cases += [ordered]@{ id = $e.test.id; name = $e.test.name; startMs = $e.time; result = $null; doneMs = $null; hidden = $false }
  }
}
foreach ($e in $events) {
  if ($e.type -eq 'testDone') {
    foreach ($c in $cases) { if ($c.id -eq $e.testID) { $c.result = $e.result; $c.doneMs = $e.time; $c.hidden = [bool]$e.hidden } }
  }
}
$success = $false
foreach ($e in $events) { if ($e.type -eq 'done') { $success = [bool]$e.success } }
$summary = [ordered]@{
  tool = 'Run-IsolatedHostCase.ps1'
  purpose = 'one install-touching host case per process; a timed-out sample cannot reach later cases'
  appDir = $AppDir
  testFile = $TestFile
  namePattern = $NamePattern
  phase = $Phase
  argv = @($flutter) + $argv
  finishedAt = (Get-Date).ToString('o')
  seconds = [math]::Round($sw.Elapsed.TotalSeconds, 3)
  hardTimeoutSec = $HardTimeoutSec
  hardTimeoutHit = $timedOut
  processId = $p.Id
  exit = $p.ExitCode
  machineSuccess = $success
  cases = $cases
  leakedProcesses = $leaked
  machineLog = $outLog
  stderrLog = $errLog
  env = [ordered]@{ DS1_ISO_ROOT = $env:DS1_ISO_ROOT; DS1_ISO_PHASE = $env:DS1_ISO_PHASE }
}
$visibleCases = @($cases | Where-Object { -not $_.hidden })
$singleCase = $visibleCases.Count -eq 1 -and $visibleCases[0].name -ceq $NamePattern
$casePassed = $singleCase -and $visibleCases[0].result -eq 'success' -and $null -ne $visibleCases[0].doneMs
$passed = -not $timedOut -and $p.ExitCode -eq 0 -and $success -and $casePassed -and $leaked.Count -eq 0
$summary['exactlyOneRequestedCase'] = $singleCase
$summary['passed'] = $passed
$summary['processScope'] = 'Global new Dart PID observations are not proof of owned descendant termination; that audit gate remains open'
$summary | ConvertTo-Json -Depth 6 -Compress
if ($timedOut) { exit 124 }
if (-not $passed) { exit 1 }
exit 0