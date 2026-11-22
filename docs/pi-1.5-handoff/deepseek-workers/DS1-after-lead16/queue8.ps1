$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
$raw = "$D\checks\raw"
Set-Location $D
# leftover node holders from the aborted run are this worker's own; they hold no suite3 path
Get-Process node -ErrorAction SilentlyContinue | Where-Object { $_.StartTime -lt (Get-Date '2026-11-06 03:40:00') } | ForEach-Object { try { Stop-Process -Id $_.Id -Force -ErrorAction Stop; Write-Output ("stopped node " + $_.Id) } catch {} }
foreach ($f in @('leader_engine_first_create_test.dart','leader_auth_first_create_test.dart','leader_auth_lock_test.dart','leader_settings_closeout_test.dart')) {
  $tag = $f.Replace('.dart','')
  Write-Output ("### per-file " + $f + " at " + (Get-Date -Format 'HH:mm:ss') + " ###")
  python -X utf8 run-host-file.py $T suite3-host $f $raw
  Write-Output ("EXIT " + $LASTEXITCODE)
  python -X utf8 parse-machine.py "$raw\perfile-$tag.stdout.jsonl" "$raw\perfile-$tag-PARSED.json"
}
Write-Output '### QUEUE8 DONE ###'
