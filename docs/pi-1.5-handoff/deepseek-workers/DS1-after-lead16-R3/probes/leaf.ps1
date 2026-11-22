# Controlled leaf process for the short-lived-intermediate-parent scenario.
# Writes its own pid/creation plus periodic ticks so an observer can prove it stops.
param([Parameter(Mandatory=$true)][string]$LogPath, [int]$Seconds = 60, [int]$IntervalMs = 100)
$me = Get-Process -Id $PID
$dir = Split-Path -Parent $LogPath
if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
Add-Content -LiteralPath $LogPath -Value ('pid=' + $PID + ' creation=' + $me.StartTime.ToString('o'))
$deadline = (Get-Date).AddSeconds($Seconds)
$i = 0
while ((Get-Date) -lt $deadline) {
  $i++
  Add-Content -LiteralPath $LogPath -Value ('tick ' + $i + ' ' + (Get-Date).ToString('o'))
  Start-Sleep -Milliseconds $IntervalMs
}
