$expected = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds3-after-lead16-20261106T0236'
$p = [System.IO.Path]::GetFullPath($expected)
$tmp = [System.IO.Path]::GetFullPath($env:TEMP)
$inside = $p.StartsWith($tmp, [System.StringComparison]::OrdinalIgnoreCase) -and $p -ne $tmp
$out = @{ root=$p; systemTemp=$tmp; insideOwnTemp=$inside; outcome='not-attempted'; exit=$null; error=$null; verifiedAfter=$null; cwd=(Get-Location).Path }
if (-not $inside) { $out.outcome='REFUSED-NOT-UNDER-TEMP'; $out | ConvertTo-Json | Set-Content -Encoding utf8 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS3-after-lead16\checks\cleanup.json'; exit 2 }
try {
  Remove-Item -LiteralPath $p -Recurse -Force -ErrorAction Stop
  $out.outcome = 'deleted'
  $out.exit = 0
} catch {
  $out.outcome = 'DENIED-OR-FAILED'
  $out.exit = 1
  $out.error = $_.Exception.Message
}
$out.verifiedAfter = Test-Path -LiteralPath $p
$out | ConvertTo-Json | Set-Content -Encoding utf8 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS3-after-lead16\checks\cleanup.json'
Write-Output ($out | ConvertTo-Json -Compress)