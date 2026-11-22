$ErrorActionPreference = 'Stop'
$original = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16-R2\entry\Run-IsolatedHostCase.ps1'
$candidate = Join-Path $PSScriptRoot 'Run-IsolatedHostCase-root-exit-fix.ps1'
$tokens = $null; $errors = $null
[Management.Automation.Language.Parser]::ParseFile($candidate,[ref]$tokens,[ref]$errors) | Out-Null
if ($errors.Count -ne 0) { throw ($errors | Out-String) }
function Emit-And-Exit([int]$code,[string]$reason) {
    $script:observed = @{ exitCode = $code; reason = $reason }
    throw 'CONTROLLED_GATE_STOP'
}
function Check-Gate([string]$path,[object]$processExit) {
    $text = Get-Content -LiteralPath $path -Encoding utf8 -Raw
    $mark = '# ---------------- exit gates ----------------'
    if (-not $text.Contains($mark)) { throw 'Gate marker missing' }
    $tail = [scriptblock]::Create($text.Substring($text.IndexOf($mark)))
    $summary = @{ cleanupVerified = $true; exit = $processExit }
    $timedOut = $false
    $NamePattern = 'controlled case'
    $business = @(@{ name='controlled case'; doneMs=10; result='success' })
    $machineDone = @{ success=$true }
    $script:observed = $null
    try { & $tail } catch { if ($_.Exception.Message -ne 'CONTROLLED_GATE_STOP') { throw } }
    return $script:observed
}
$red = Check-Gate $original 99
$green = Check-Gate $candidate 99
$missing = Check-Gate $candidate $null
$success = Check-Gate $candidate 0
if ($red.exitCode -ne 0 -or $green.exitCode -ne 6 -or $missing.exitCode -ne 6 -or $success.exitCode -ne 0) { throw 'Exit gate expectations failed' }
$result = @{ originalNonzeroExit=$red; correctedNonzeroExit=$green; correctedMissingExit=$missing; correctedZeroExit=$success; parserErrors=0; scope='Exact exit-gate script blocks with controlled event state; no Flutter/CIM/process kill/device run' }
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'ROOT-EXIT-CHECK.json'),($result | ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
$result | ConvertTo-Json -Depth 5 -Compress
