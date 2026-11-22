$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
$raw = "$D\checks\raw"
Set-Location $D
python -X utf8 ensure-fixtures.py $T "$D\checks" 'D:/Programs/nodejs/node.exe' | Out-Null
python -X utf8 mk-suite-root.py $T suite3-host 'D:/Programs/nodejs/node.exe'
foreach ($f in @('leader_engine_first_create_test.dart','leader_auth_first_create_test.dart','leader_auth_lock_test.dart','leader_settings_closeout_test.dart')) {
  Write-Output ("### per-file " + $f + " ###")
  python -X utf8 run-host-file.py $T suite3-host $f $raw
  python -X utf8 parse-machine.py "$raw\perfile-$($f.Replace('.dart','')).stdout.jsonl" "$raw\perfile-$($f.Replace('.dart',''))-PARSED.json"
}
Write-Output '### QUEUE7 DONE ###'
