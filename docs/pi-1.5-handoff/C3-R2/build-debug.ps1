param([string]$Log='build-debug.log')
$ErrorActionPreference='Stop'
$r=(Get-Content (Join-Path $PSScriptRoot 'temp-path.txt') -Raw).Trim()
if (-not (Test-Path -LiteralPath 'F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore')) { throw 'project keystore precondition missing' }
$app="$r/build-mirror/app"
if (-not (Test-Path -LiteralPath $app)) { throw 'isolated build mirror missing' }
New-Item -ItemType Directory -Force "$app/.dart_tool","$r/tool-home/Roaming","$r/tool-home/Local","$r/gradle-home" | Out-Null
Copy-Item -LiteralPath "$r/repo/app/.dart_tool/package_config.json" -Destination "$app/.dart_tool/package_config.json"
# The release signing block expects strings even for debug; these are dummy values
# in the disposable mirror. The release signing config is not used by this build.
@'
keyAlias=debug-placeholder
keyPassword=debug-placeholder
storeFile=debug-placeholder.keystore
storePassword=debug-placeholder
'@ | Set-Content -Encoding ascii "$app/android/key.properties"
$env:FLUTTER_ROOT="$r/flutter-sdk"; $env:USERPROFILE="$r/tool-home"; $env:HOME="$r/tool-home"
$env:APPDATA="$r/tool-home/Roaming"; $env:LOCALAPPDATA="$r/tool-home/Local"
$env:TEMP="$r/test-tmp"; $env:TMP="$r/test-tmp"; $env:TMPDIR="$r/test-tmp"
$env:PUB_CACHE='C:\Users\12648\AppData\Local\Pub\Cache'; $env:DART_SUPPRESS_ANALYTICS='true'
$env:ANDROID_HOME='D:\Android\sdk'; $env:ANDROID_SDK_ROOT='D:\Android\sdk'
$env:JAVA_HOME='D:\Android\Android Studio\jbr'; $env:GRADLE_USER_HOME="$r/gradle-home"
Push-Location $app
try {
  & "$r/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe" "$r/flutter-sdk/bin/cache/flutter_tools.snapshot" build apk --debug --no-pub --target-platform android-arm64 *>&1 | Tee-Object -FilePath (Join-Path $PSScriptRoot $Log)
  $code=$LASTEXITCODE
  "exit=$code" | Add-Content (Join-Path $PSScriptRoot $Log)
  exit $code
} finally { Pop-Location }
