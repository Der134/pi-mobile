# DS3-R2 portable re-run entry: executes every no-device check into a caller-provided
# directory OUTSIDE this delivery (never rewrites sealed evidence).
#   .\tools\run-ds3r2-checks.ps1 -OutDir C:\Users\me\AppData\Local\Temp\ds3r2-rerun
# Prints per-step exit codes and a RERUN-SUMMARY.json; exits non-zero if any step fails.
# No device, model or paid call happens here.  Relative config paths used by the CLI
# checks are resolved against the delivery root, not the caller's cwd.
param(
  [Parameter(Mandatory=$true)][string]$OutDir,
  [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$toolsDir = $PSScriptRoot
$delivery = Split-Path -Parent $toolsDir
if (-not [IO.Path]::IsPathRooted($OutDir)) {
  throw 'OutDir must be an absolute path.'
}
$OutDir = [IO.Path]::GetFullPath($OutDir)
if (-not (Test-Path -LiteralPath $OutDir)) {
  throw 'OutDir must already exist (create your own temp directory first).'
}
$deliveryRoot = [IO.Path]::GetFullPath($delivery).TrimEnd('\') + '\'
$sealedR1 = [IO.Path]::GetFullPath((Join-Path $delivery '..\DS3-R1')).TrimEnd('\') + '\'
if ($OutDir.StartsWith($deliveryRoot, [StringComparison]::OrdinalIgnoreCase) -or
    $OutDir.StartsWith($sealedR1, [StringComparison]::OrdinalIgnoreCase)) {
  throw 'OutDir must be outside the delivery tree and sealed DS3-R1 evidence.'
}
$previousLocation = Get-Location
$previousPythonPath = $env:PYTHONPATH
$steps = @(
  @{ name = 'negatives'; kind = 'cli'; args = @('negatives', '--out', (Join-Path $OutDir 'NEGATIVES-R2.json')) },
  @{ name = 'archived-probe'; kind = 'cli'; args = @('archived-probe', '--out', (Join-Path $OutDir 'ARCHIVED-UI-SHAPES-R2.json')) },
  @{ name = 'pre-patch-reds'; kind = 'script'; script = 'check-pre-patch-reds.py'; out = (Join-Path $OutDir 'PRE-PATCH-RED-R2.json') },
  @{ name = 'timestamp-binding'; kind = 'script'; script = 'check-timestamp-binding.py'; out = (Join-Path $OutDir 'TIMESTAMP-RED-GREEN-R2.json') },
  @{ name = 'focus-parser'; kind = 'script'; script = 'check-focus-parser.py'; out = (Join-Path $OutDir 'FOCUS-PARSER-R2.json') },
  @{ name = 'static-safety'; kind = 'script'; script = 'check-static-safety.py'; out = (Join-Path $OutDir 'STATIC-SAFETY-R2.json') },
  @{ name = 'cli-entry'; kind = 'script'; script = 'check-cli-entry.py'; out = (Join-Path $OutDir 'CLI-ENTRY-R2.json') }
)
$rows = @()
$failed = @()
try {
  Set-Location $delivery
  $env:PYTHONPATH = $toolsDir
  foreach ($step in $steps) {
    if ($step.kind -eq 'cli') {
      $target = $step.args[2]
      if (Test-Path -LiteralPath $target) { throw ("refusing to overwrite existing output: " + $target) }
      & $Python -B -m ds3r1.cli @($step.args)
    } else {
      $scriptPath = Join-Path $toolsDir $step.script
      if (Test-Path -LiteralPath $step.out) { throw ("refusing to overwrite existing output: " + $step.out) }
      & $Python -B $scriptPath $step.out
    }
    $code = $LASTEXITCODE
    $rows += [ordered]@{ step = $step.name; exit = $code }
    if ($code -ne 0) { $failed += $step.name }
  }
} finally {
  $env:PYTHONPATH = $previousPythonPath
  Set-Location $previousLocation
}
$summary = [ordered]@{
  scope = 'no-device script checks re-run from the DS3-R2 delivery; zero device/model/paid calls'
  outDir = $OutDir
  python = $Python
  delivery = $delivery
  steps = $rows
  failed = $failed
  pass = ($failed.Count -eq 0)
}
$summaryPath = Join-Path $OutDir 'RERUN-SUMMARY.json'
$summary | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $summaryPath -Encoding utf8
Write-Output ($summary | ConvertTo-Json -Depth 5 -Compress)
if ($failed.Count -gt 0) { exit 1 }
exit 0
