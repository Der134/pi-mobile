# DS3-R1 single entry for DS6. Run from this directory.
#   .\tools\run-ds3r1-cases.ps1 -Action negatives
#   .\tools\run-ds3r1-cases.ps1 -Action archived-probe
#   .\tools\run-ds3r1-cases.ps1 -Action case-a -Config .\device-config.json -Tag A-YYYYMMDD-01
#   .\tools\run-ds3r1-cases.ps1 -Action case-b -Variant direct -Config .\device-config.json -Tag B1-YYYYMMDD-01
#   .\tools\run-ds3r1-cases.ps1 -Action case-b -Variant bottom -Config .\device-config.json -Tag B2-YYYYMMDD-01
# Visual review: the case exits 3 (PAUSED) after each screenshot. A human opens the
# PNG, then re-runs with -Resume -ApproveVisual <sha256> from the PAUSED output.
param(
  [Parameter(Mandatory=$true)][ValidateSet('negatives','archived-probe','case-a','case-b')][string]$Action,
  [string]$Config = 'device-config.json',
  [ValidateSet('direct','bottom')][string]$Variant = 'direct',
  [string]$Tag = '',
  [switch]$Resume,
  [string]$ApproveVisual = ''
)
$ErrorActionPreference = 'Stop'
$toolDir = Split-Path -Parent $PSScriptRoot
Set-Location $toolDir
$py = 'python'
$argsList = @('-B','-m','ds3r1.cli')
switch ($Action) {
  'negatives' { $argsList += @('negatives','--out','checks/NEGATIVES.json') }
  'archived-probe' { $argsList += @('archived-probe','--out','checks/ARCHIVED-UI-SHAPES.json') }
  'case-a' {
    $argsList += @('case-a','--config',$Config)
    if ($Tag) { $argsList += @('--tag',$Tag) }
    if ($Resume) { $argsList += @('--resume') }
    if ($ApproveVisual) { $argsList += @('--approve-visual',$ApproveVisual) }
  }
  'case-b' {
    $argsList += @('case-b','--config',$Config,'--variant',$Variant)
    if ($Tag) { $argsList += @('--tag',$Tag) }
    if ($Resume) { $argsList += @('--resume') }
    if ($ApproveVisual) { $argsList += @('--approve-visual',$ApproveVisual) }
  }
}
& $py @argsList
exit $LASTEXITCODE
