# 实时时延路径验证（v3）：直接按 dump 里找到的 EditText 坐标操作
param([string]$Dir = 'F:\workspace\pi-mobile\_scratch\stats-ui-2026-10-10')
$d = '02888C1205441540'
function Dump([string]$name) {
  adb -s $d shell uiautomator dump /sdcard/$name.xml | Out-Null
  adb -s $d shell cat /sdcard/$name.xml > "$Dir\$name.xml"
  return Get-Content "$Dir\$name.xml" -Raw
}
# 输入框（dump 实测 [1060,1891][2270,1930]）
adb -s $d shell input tap 1665 1910 | Out-Null
Start-Sleep 2
foreach ($w in 'reply', '%s', 'with', '%s', 'exactly', '%s', 'STATSOK') { adb -s $d shell input text $w | Out-Null; Start-Sleep 1 }
Start-Sleep 1
adb -s $d shell input keyevent 66 | Out-Null
Write-Output "已发送 $(Get-Date -Format HH:mm:ss)"
Start-Sleep 40
$xml = Dump 'w1'
$strip = [regex]::Match($xml, 'content-desc="([^"]*\u8f6e[^"]*\u6b65[^"]*)"').Groups[1].Value
Write-Output ("底栏 = " + ($strip -replace '&#10;', ' | '))
$echo = [regex]::Match($xml, 'content-desc="([^"]*STATSOK[^"]*)"').Groups[1].Value
Write-Output ("回显 = " + $echo)
adb -s $d shell screencap -p /sdcard/w2.png | Out-Null
adb -s $d pull /sdcard/w2.png "$Dir\c_strip_live.png" | Out-Null
$sc = [regex]::Match($xml, 'content-desc="[^"]*\u8f6e[^"]*\u6b65[^"]*"[^>]*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"')
if ($sc.Success) {
  $sx = [int](([int]$sc.Groups[1].Value + [int]$sc.Groups[3].Value) / 2)
  $sy = [int](([int]$sc.Groups[2].Value + [int]$sc.Groups[4].Value) / 2)
  adb -s $d shell input tap $sx $sy | Out-Null
  Start-Sleep 5
  Write-Output "已点状态条 ($sx,$sy)"
}
$xml2 = Dump 'w3'
Write-Output '--- 面板条目 ---'
[regex]::Matches($xml2, '(?:content-desc|text)="([^"]{2,60})"') | ForEach-Object { $_.Groups[1].Value -replace '&#10;', ' | ' } |
  Where-Object { $_ -match '\u6a21\u578b\u7528\u65f6|\u5de5\u5177\u8c03\u7528\u7528\u65f6|TTFT|TPS|\u603b\u91cf|\u7f13\u5b58\u547d\u4e2d|\u8f93\u51fa|\u8f6e\u6b21|\u79d2|\u6b21' } |
  Select-Object -First 16
adb -s $d shell screencap -p /sdcard/w4.png | Out-Null
adb -s $d pull /sdcard/w4.png "$Dir\d_panel_live.png" | Out-Null
Write-Output 'done'
