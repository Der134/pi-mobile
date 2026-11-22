param([string]$Entry = (Join-Path (Split-Path -Parent $PSScriptRoot) 'entry\Run-IsolatedHostCase-R3.ps1'), [string]$OutJson = (Join-Path (Split-Path -Parent $PSScriptRoot) 'checks\ROOT-EXIT-R3.json'))
$ErrorActionPreference = 'Stop'
$tokens = $null; $errors = $null
[void][Management.Automation.Language.Parser]::ParseFile($Entry, [ref]$tokens, [ref]$errors)
if ($errors.Count -ne 0) { throw ($errors | Out-String) }
function Emit-And-Exit([int]$code, [string]$reason) {
  $script:observed = [ordered]@{ exitCode = $code; reason = $reason }
  throw 'CONTROLLED_GATE_STOP'
}
function Check-Gate([string]$path, [object]$processExit) {
  $text = Get-Content -LiteralPath $path -Encoding utf8 -Raw
  $mark = '# ---------------- exit gates ----------------'
  if (-not $text.Contains($mark)) { throw 'Gate marker missing' }
  $tail = [scriptblock]::Create($text.Substring($text.IndexOf($mark)))
  $summary = @{ observationFailed = $false; cleanupVerified = $true; exit = $processExit; exitCode = $null; passed = $false; reason = $null; gates = @{ controlScope = 'job-object' } }
  $unproven = @(); $job = @{ assigned = $true }; $timedOut = $false; $HardTimeoutSec = 1
  $NamePattern = 'controlled case'
  $business = @(@{ name = 'controlled case'; doneMs = 10; result = 'success' })
  $case = $business[0]
  $machineDone = @{ success = $true }
  $script:observed = $null
  try { & $tail } catch { if ($_.Exception.Message -ne 'CONTROLLED_GATE_STOP') { throw } }
  return $script:observed
}
$nonzero = Check-Gate $Entry 99
$missing = Check-Gate $Entry $null
$zero = Check-Gate $Entry 0
$result = [ordered]@{
  entry = $Entry
  nonzeroRootExit = $nonzero
  missingRootExit = $missing
  zeroRootExit = $zero
  expectations = [ordered]@{ nonzero = 6; missing = 6; zero = 0 }
  passed = ($nonzero.exitCode -eq 6 -and $missing.exitCode -eq 6 -and $zero.exitCode -eq 0)
  parserErrors = 0
  scope = 'exact R3 exit-gate script block with controlled event state; null root exit is a controlled observation because a started Windows process always reports an exit code'
}
[IO.File]::WriteAllText($OutJson, ($result | ConvertTo-Json -Depth 8), [Text.UTF8Encoding]::new($false))
$result | ConvertTo-Json -Depth 8 -Compress
