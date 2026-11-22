# DS3 device cases wrapper for DS6.
# Usage:
#   .\tools\run-ds3-cases.ps1 -Action dry-run
#   .\tools\run-ds3-cases.ps1 -Action case-a -Config device-config.json -Tag A-20261106-01
#   .\tools\run-ds3-cases.ps1 -Action case-b -Config device-config.json -Tag B-20261106-01
# Preconditions: DS5 frozen candidate APK installed on a debug-only package; fake provider
# fixture staged; config filled with the verified APK sha256 and fake model.
param(
  [Parameter(Mandatory=$true)][ValidateSet('dry-run','case-a','case-b')][string]$Action,
  [string]$Config = 'device-config.json',
  [string]$Tag = '',
  [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
switch ($Action) {
  'dry-run' {
    & $Python -X utf8 tools/ds3_case_a.py --dry-run
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Python -X utf8 tools/ds3_case_b.py --dry-run
    exit $LASTEXITCODE
  }
  'case-a' { & $Python -X utf8 tools/ds3_case_a.py --config $Config --tag $Tag; exit $LASTEXITCODE }
  'case-b' { & $Python -X utf8 tools/ds3_case_b.py --config $Config --tag $Tag; exit $LASTEXITCODE }
}
