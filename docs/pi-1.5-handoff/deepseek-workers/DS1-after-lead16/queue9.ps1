$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
$raw = "$D\checks\raw"
Set-Location $D
Write-Output '### case 47 ALONE in a fresh process (the decisive pollution test) ###'
python -X utf8 run-host-file.py $T suite3-host leader_settings_closeout_test.dart $raw 'first save fails closed if bundled runtime cannot be prepared'
Write-Output '### case 18 ALONE in a fresh process ###'
python -X utf8 run-host-file.py $T suite3-host ds1_r2_exception_host.dart $raw 'fresh case fresh-bad-manifest keeps the common settings lock contract'
Get-ChildItem $raw -Filter '*__*.stdout.jsonl' | Select-Object Length,Name | Format-Table -AutoSize | Out-String -Width 170
Write-Output '### QUEUE9 DONE ###'
