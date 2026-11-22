$ErrorActionPreference='Continue'
$src='D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd\work\source\app'
Copy-Item 'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd\work\local.properties' "$src\android\local.properties" -Force
Write-Output "local.properties copied"
Set-Location $src
& 'F:\flutter-sdk\bin\flutter.bat' --no-version-check pub get 2>&1 | Select-Object -Last 8
& 'F:\flutter-sdk\bin\flutter.bat' --no-version-check build apk --debug 2>&1 | Select-Object -Last 25
Write-Output ("BUILD_EXIT=" + $LASTEXITCODE)
Get-ChildItem "$src\build\app\outputs\flutter-apk" -ErrorAction SilentlyContinue | Select-Object Name,Length
