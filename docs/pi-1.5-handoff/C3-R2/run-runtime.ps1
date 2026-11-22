param([string]$Log='runtime-final.log')
$r=(Get-Content (Join-Path $PSScriptRoot 'temp-path.txt') -Raw).Trim()
$env:FLUTTER_ROOT="$r/flutter-sdk"
$env:USERPROFILE="$r/tool-home"; $env:HOME="$r/tool-home"
$env:APPDATA="$r/tool-home/Roaming"; $env:LOCALAPPDATA="$r/tool-home/Local"
$env:TEMP="$r/test-tmp"; $env:TMP="$r/test-tmp"; $env:TMPDIR="$r/test-tmp"
$env:PUB_CACHE='C:\Users\12648\AppData\Local\Pub\Cache'; $env:DART_SUPPRESS_ANALYTICS='true'
New-Item -ItemType Directory -Force "$r/tool-home/Roaming","$r/tool-home/Local" | Out-Null
Push-Location "$r/repo/app"
try {
  & "$r/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe" "$r/flutter-sdk/bin/cache/flutter_tools.snapshot" test --no-pub test/runtime/engine_lifecycle_test.dart test/runtime/engine_temp_test.dart --reporter expanded *>&1 | Tee-Object -FilePath (Join-Path $PSScriptRoot $Log)
  $code=$LASTEXITCODE
  "exit=$code" | Add-Content (Join-Path $PSScriptRoot $Log)
  exit $code
} finally { Pop-Location }
