
$Root = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754'
$iso = Join-Path $Root 'iso'
$lines = @(
  '@echo off',
  'set "A=' + $Root + '"',
  'set "B=' + $iso + '"'
)
Write-Output ('rootLen=' + $Root.Length + ' isoLen=' + $iso.Length + ' count=' + $lines.Count)
for ($i = 0; $i -lt $lines.Count; $i++) {
  $l = [string]$lines[$i]
  $hasCr = $l.Contains([char]13); $hasLf = $l.Contains([char]10)
  Write-Output ("[$i] len=" + $l.Length + " cr=" + $hasCr + " lf=" + $hasLf + " text=" + $l)
}
Set-Content -LiteralPath (Join-Path $Root 'checks\debug-lines.cmd') -Value $lines -Encoding ascii
Write-Output '---- written file ----'
Get-Content -LiteralPath (Join-Path $Root 'checks\debug-lines.cmd') -Raw
