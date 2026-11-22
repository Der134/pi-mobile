$ErrorActionPreference = 'Continue'
$apk = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk'
$bt = 'D:/Android/sdk/build-tools/36.0.0'
Write-Output '=== AAPT2 BADGING ==='
& "$bt/aapt2.exe" dump badging $apk 2>&1 | Select-Object -First 4
Write-Output ('aapt2 exit=' + $LASTEXITCODE)
Write-Output '=== APKSIGNER VERIFY ==='
& "$bt/apksigner.bat" verify --print-certs $apk 2>&1 | Select-Object -First 12
Write-Output ('apksigner exit=' + $LASTEXITCODE)
