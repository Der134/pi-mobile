# 实时时延路径验证（修正版）：按「输入消息」占位符定位聊天输入框，而非搜索框
param([string]$Dir = 'F:\workspace\pi-mobile\_scratch\stats-ui-2026-10-10')
$d = '02888C1205441540'
function Dump([string]$name) {
  adb -s $d shell uiautomator dump /sdcard/$name.xml | Out-Null
  adb -s $d shell cat /sdcard/$name.xml > "$Dir\$name.xml"
  return Get-Content "$Dir\$name.xml" -Raw
}
function Center([string]$xml, [string]$pat) {
  $m = [regex]::Match($xml, $pat + '[^>]*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"')
  if (-not $m.Success) { return $null }
  return @{ x = [int](([int]$m.Groups[1].Value + [int]$m.Groups[3].Value) / 2); y = [int](([int]$m.Groups[2].Value + [int]$m.Groups[4].Value) / 2) }
}

# 1) 关面板
$xml = Dump 'v0'
$close = Center $xml 'content-desc="关闭"'
if ($close) { adb -s $d shell input tap $close.x $close.y | Out-Null; Start-Sleep 4; Write-Output '面板已关' }

# 2) 定位聊天输入框：占位符含「输入消息」
$xml = Dump 'v1'
$ph = Center $xml 'content-desc="输入消息[^"]*"'
if (-not $ph) { $ph = Center $xml 'text="输入消息[^"]*"' }
if (-not $ph) { Write-Output '未找到聊天输入框占位符'; exit 1 }
Write-Output "聊天输入框 = ($($ph.x),$($ph.y))"
adb -s $d shell input tap $ph.x $ph.y | Out-Null
Start-Sleep 2
foreach ($w in 'reply', '%s', 'with', '%s', 'exactly', '%s', 'STATSOK') { adb -s $d shell input text $w | Out-Null; Start-Sleep 1 }
Start-Sleep 1
adb -s $d shell input keyevent 66 | Out-Null
Write-Output "已发送 $(Get-Date -Format HH:mm:ss)"
Start-Sleep 35

# 3) 读底栏 + 回复
$xml = Dump 'v2'
$strip = [regex]::Match($xml, '(?:content-desc|text)="([^"]*\u8f6e[^"]*\u6b65[^"]*)"').Groups[1].Value
Write-Output ("底栏 = " + ($strip -replace '&#10;', ' | '))
$reply = [regex]::Match($xml, '(?:content-desc|text)="([^"]*STATSOK[^"]*)"').Groups[1].Value
Write-Output ("回复/回显 = " + $reply)
adb -s $d shell screencap -p /sdcard/v3.png | Out-Null
adb -s $d pull /sdcard/v3.png "$Dir\c_strip_live.png" | Out-Null

# 4) 点状态条 → 面板
if ($strip) {
  $sc = Center $xml 'content-desc="[^"]*\u8f6e[^"]*\u6b65'
  if ($sc) { adb -s $d shell input tap $sc.x $sc.y | Out-Null; Start-Sleep 5; Write-Output "已点状态条 ($($sc.x),$($sc.y))" }
}
$xml2 = Dump 'v4'
Write-Output '--- 面板条目 ---'
[regex]::Matches($xml2, '(?:content-desc|text)="([^"]{2,60})"') | ForEach-Object { $_.Groups[1].Value -replace '&#10;', ' | ' } |
  Where-Object { $_ -match '\u6a21\u578b\u7528\u65f6|\u5de5\u5177\u8c03\u7528\u7528\u65f6|TTFT|TPS|\u603b\u91cf|\u7f13\u5b58\u547d\u4e2d|\u8f93\u51fa|\u8f6e\u6b21|\u79d2' } |
  Select-Object -First 14
adb -s $d shell screencap -p /sdcard/v5.png | Out-Null
adb -s $d pull /sdcard/v5.png "$Dir\d_panel_live.png" | Out-Null
Write-Output 'done'
