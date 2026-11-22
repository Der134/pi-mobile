$env:PUB_CACHE='C:\Users\12648\AppData\Local\Pub\Cache'
Set-Location 'C:\Users\12648\AppData\Local\Temp\pipocket-ds3-20261105-150917\src\app'
$dart='F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe'
$log='F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3\checks\logs\asset-tests-long.log'
"start $(Get-Date -Format o)" | Out-File $log -Encoding utf8
$sw=[Diagnostics.Stopwatch]::StartNew()
& $dart run 'test\logic\asset_bundle_test.dart' 2>&1 | Out-File $log -Encoding utf8 -Append
"EXIT_BUNDLE=$LASTEXITCODE secs=$([math]::Round($sw.Elapsed.TotalSeconds,1))" | Out-File $log -Encoding utf8 -Append
$sw.Restart()
& $dart run 'test\logic\asset_transaction_test.dart' 2>&1 | Out-File $log -Encoding utf8 -Append
"EXIT_TRANSACTION=$LASTEXITCODE secs=$([math]::Round($sw.Elapsed.TotalSeconds,1))" | Out-File $log -Encoding utf8 -Append
"done $(Get-Date -Format o)" | Out-File $log -Encoding utf8 -Append
