# Public DS2-R2 no-device entry (PowerShell wrapper).
# Exit code is propagated from run-ds2r2-cases.py; set DS2R2_PYTHON to override the interpreter.
$ErrorActionPreference = 'Continue'
$python = $env:DS2R2_PYTHON
if (-not $python) { $python = 'F:\Program Files\Python314\python.exe' }
if (-not (Test-Path -LiteralPath $python)) {
    Write-Output "python not found: $python"
    exit 1
}
$runner = Join-Path $PSScriptRoot 'run-ds2r2-cases.py'
& $python -B -X utf8 $runner
exit $LASTEXITCODE
