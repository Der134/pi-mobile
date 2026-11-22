$ErrorActionPreference='Continue'
$bt='D:/Android/sdk/build-tools/36.0.0'
function Check($label,$apk){
  Write-Output ('=== ' + $label + ' ===')
  & "$bt/aapt2.exe" dump badging $apk 2>&1 | Select-String 'package:|native-code|minSdkVersion|targetSdkVersion' | Select-Object -First 4
  & "$bt/apksigner.bat" verify --print-certs $apk 2>&1 | Select-String 'certificate DN|certificate SHA-256 digest' | Select-Object -First 3
  Write-Output ('aapt2 exit=' + $LASTEXITCODE)
}
Check 'PRECHECK-APK' 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16/artifacts/pipocket-engine17-ds5precheck-debug.apk'
Check 'RELEASE-APK' 'F:/workspace/pi-mobile/pipocket/releases/pipocket-v1.4.4-reviewed-arm64-release.apk'
