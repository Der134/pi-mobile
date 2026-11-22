# DS1-R4: offline pub resolution for the extracted app copy (own D tree only).
$ErrorActionPreference = 'Stop'
$app = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3/repo/app'
$runner = 'F:\flutter-sdk\bin\flutter.bat'
$started = (Get-Date).ToString('o')
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $runner, 'pub', 'get', '--offline' -WorkingDirectory $app -NoNewWindow -Wait -PassThru
$sw.Stop()
Write-Output ('PUBGET cwd=' + $app + ' exit=' + $p.ExitCode + ' seconds=' + [math]::Round($sw.Elapsed.TotalSeconds, 3) + ' startedAt=' + $started)
Write-Output ('TEMP=' + $env:TEMP + ' TMP=' + $env:TMP + ' TMPDIR=' + $env:TMPDIR)
if (Test-Path -LiteralPath (Join-Path $app '.dart_tool/package_config.json')) {
  Write-Output ('PACKAGE-CONFIG present bytes=' + (Get-Item -LiteralPath (Join-Path $app '.dart_tool/package_config.json')).Length)
}
exit $p.ExitCode
