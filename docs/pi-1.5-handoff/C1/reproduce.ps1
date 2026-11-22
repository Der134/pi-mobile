param([string]$Workspace='F:\workspace\pi-mobile')
$ErrorActionPreference='Stop'
$packet=$PSScriptRoot
$work=Join-Path ([System.IO.Path]::GetTempPath()) ('pipocket-C1-repro-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work | Out-Null
Copy-Item -LiteralPath (Join-Path $packet 'scripts') -Destination (Join-Path $work 'scripts') -Recurse
Get-ChildItem -LiteralPath (Join-Path $work 'scripts') -File | Copy-Item -Destination $work
& python -X utf8 (Join-Path $work 'bootstrap.py') $packet $Workspace
if($LASTEXITCODE -ne 0){throw "Initialization failed; preserved at $work"}
Write-Output "Initialized isolation: $work"
Write-Output "Run only the selected commands in REPRO.md. Historical scripts are preserved as evidence."
