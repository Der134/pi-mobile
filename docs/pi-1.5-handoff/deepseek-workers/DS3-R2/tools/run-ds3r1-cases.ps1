# DS3-R2 single entry for DS6 (built on DS3-R1 + leader small fixes). Run from the delivery root.
#   .\tools\run-ds3r1-cases.ps1 -Action negatives -OutPath C:\own-temp\NEGATIVES.json
#   .\tools\run-ds3r1-cases.ps1 -Action archived-probe -OutPath C:\own-temp\ARCHIVED-UI-SHAPES.json
#   .\tools\run-ds3r1-cases.ps1 -Action case-a -Config .\device-config.json -Tag A-YYYYMMDD-01
#   .\tools\run-ds3r1-cases.ps1 -Action case-b -Variant direct -Config .\device-config.json -Tag B1-YYYYMMDD-01
#   .\tools\run-ds3r1-cases.ps1 -Action case-b -Variant bottom -Config .\device-config.json -Tag B2-YYYYMMDD-01
#
# Fresh vs resume is explicit and never silently ignored:
#   - without -Resume this starts a fresh run; the CLI rejects a saved state in the
#     configured gateStateRoot (other identity, terminal state, or unfinished run);
#   - -Resume continues the same unfinished run with a matching identity, re-verifies
#     serial/package/current installed APK/bound session before any app input, and keeps
#     the recorded progress (no duplicate send);
#   - -ApproveVisual requires -Resume; a human must open the PNG and pass its sha256;
#   - -Variant is required for a fresh case-b run and is checked against the saved
#     variant on resume (a variant swap is rejected, not ignored).
# Relative -Config paths are resolved against the delivery root (the parent of tools/),
# not the caller's current directory.  -OutPath must be a new absolute path outside the
# delivery tree and outside the sealed DS3-R1 tree, so a check run never rewrites sealed
# evidence.  The caller's working directory and PYTHONPATH are restored, and the real
# exit code is returned: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.
param(
  [Parameter(Mandatory=$true)][ValidateSet('negatives','archived-probe','case-a','case-b')][string]$Action,
  [string]$Config = 'device-config.json',
  [string]$OutPath = '',
  [string]$Variant = '',
  [string]$Tag = '',
  [switch]$Resume,
  [string]$ApproveVisual = ''
)
$ErrorActionPreference = 'Stop'
$toolDir = Split-Path -Parent $PSScriptRoot
if ($Action -in @('negatives','archived-probe')) {
  if (-not $OutPath -or -not [IO.Path]::IsPathRooted($OutPath)) {
    throw 'OutPath must be an absolute new path outside the delivery directory.'
  }
  $OutPath = [IO.Path]::GetFullPath($OutPath)
  $deliveryRoot = [IO.Path]::GetFullPath($toolDir).TrimEnd('\') + '\'
  $sealedR1 = [IO.Path]::GetFullPath((Join-Path $toolDir '..\DS3-R1')).TrimEnd('\') + '\'
  if ($OutPath.StartsWith($deliveryRoot, [StringComparison]::OrdinalIgnoreCase) -or
      $OutPath.StartsWith($sealedR1, [StringComparison]::OrdinalIgnoreCase) -or
      (Test-Path -LiteralPath $OutPath)) {
    throw 'OutPath must be new and outside the delivery directory and sealed DS3-R1 evidence.'
  }
}
if ($ApproveVisual -and -not $Resume) {
  throw '-ApproveVisual requires -Resume (fresh runs never continue a paused state).'
}
if ($Action -eq 'case-a' -and $Variant) {
  throw '-Variant is only valid for -Action case-b.'
}
if ($Action -eq 'case-b') {
  if ($Variant -and $Variant -notin @('direct','bottom')) {
    throw 'Variant must be direct or bottom.'
  }
  if (-not $Resume -and -not $Variant) {
    throw '-Variant direct|bottom is required for a fresh case-b run.'
  }
}
if ($Resume -and -not $Tag -and $Action -in @('case-a','case-b')) {
  throw '-Tag is required with -Resume so the saved run identity can be verified explicitly.'
}
# Resolve the config against the delivery root regardless of the caller's cwd.
if (-not [IO.Path]::IsPathRooted($Config)) {
  $Config = Join-Path $toolDir $Config
}
$Config = [IO.Path]::GetFullPath($Config)
$py = 'python'
$argsList = @('-B','-m','ds3r1.cli')
switch ($Action) {
  'negatives' { $argsList += @('negatives','--out',$OutPath) }
  'archived-probe' { $argsList += @('archived-probe','--out',$OutPath) }
  'case-a' {
    $argsList += @('case-a','--config',$Config)
    if ($Tag) { $argsList += @('--tag',$Tag) }
    if ($Resume) { $argsList += @('--resume') }
    if ($ApproveVisual) { $argsList += @('--approve-visual',$ApproveVisual) }
  }
  'case-b' {
    $argsList += @('case-b','--config',$Config)
    if ($Variant) { $argsList += @('--variant',$Variant) }
    if ($Tag) { $argsList += @('--tag',$Tag) }
    if ($Resume) { $argsList += @('--resume') }
    if ($ApproveVisual) { $argsList += @('--approve-visual',$ApproveVisual) }
  }
}
$previousLocation = Get-Location
$previousPythonPath = $env:PYTHONPATH
try {
  Set-Location $toolDir
  $env:PYTHONPATH = $PSScriptRoot
  if ($previousPythonPath) { $env:PYTHONPATH += [IO.Path]::PathSeparator + $previousPythonPath }
  & $py @argsList
  $resultCode = $LASTEXITCODE
} finally {
  $env:PYTHONPATH = $previousPythonPath
  Set-Location $previousLocation
}
exit $resultCode
