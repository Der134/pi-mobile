$ErrorActionPreference='Stop'
$r=(Get-Content (Join-Path $PSScriptRoot 'temp-path.txt') -Raw).Trim()
$app=Join-Path $r 'repo/app'
$temp=Join-Path $r 'test-tmp'
if (-not (Test-Path "$app/.dart_tool/package_config.json")) { throw 'Resolve the baseline lock in the isolated app first; no package_config.json' }
New-Item -ItemType Directory -Force $temp | Out-Null
$env:TEMP=$temp; $env:TMP=$temp; $env:TMPDIR=$temp
$env:PUB_CACHE='C:\Users\12648\AppData\Local\Pub\Cache'; $env:DART_SUPPRESS_ANALYTICS='true'
$dart='F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe'
Push-Location $app
try {
  & $dart analyze *>&1 | Tee-Object -FilePath (Join-Path $PSScriptRoot 'rerun-analyze.log')
  $analyze=$LASTEXITCODE
  "exit=$analyze" | Add-Content (Join-Path $PSScriptRoot 'rerun-analyze.log')
  & 'F:\Program Files\PowerShell\7\pwsh.exe' -NoProfile -File '../tools/run-logic-tests.ps1' *>&1 | Tee-Object -FilePath (Join-Path $PSScriptRoot 'rerun-logic.log')
  $logic=$LASTEXITCODE
  "exit=$logic" | Add-Content (Join-Path $PSScriptRoot 'rerun-logic.log')
  if($analyze -ne 0 -or $logic -ne 0){exit 1}
  exit 0
} finally { Pop-Location }
