# ISSUE-090 真机验证（实时时延路径）：新建会话 → 发一条极小真实调用 → 读底栏与面板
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

# 关掉可能还开着的统计面板（点「关闭」或空白）
$xml = Dump 't0'
$close = Center $xml 'content-desc="关闭"'
if (-not $close) { $close = Center $xml 'content-desc="\u5173\u95ed"' }
if ($close) { adb -s $d shell input tap $close.x $close.y | Out-Null; Start-Sleep 3; Write-Output '已关闭统计面板' }

# 新建会话
$xml = Dump 't1'
$new = Center $xml 'content-desc="新建'
if (-not $new) { $new = Center $xml 'content-desc="\+ 新建' }
if ($new) { adb -s $d shell input tap $new.x $new.y | Out-Null; Write-Output "已点新建会话 ($($new.x),$($new.y))"; Start-Sleep 8 }
else { Write-Output '未找到新建会话按钮'; exit 1 }

# 输入框 → 发一条极小提示
$xml = Dump 't2'
$box = Center $xml 'class="android.widget.EditText"'
if (-not $box) { Write-Output '未找到输入框'; exit 1 }
adb -s $d shell input tap $box.x $box.y | Out-Null
Start-Sleep 2
foreach ($w in 'reply', '%s', 'with', '%s', 'exactly', '%s', 'STATSOK') { adb -s $d shell input text $w | Out-Null; Start-Sleep 1 }
Start-Sleep 1
adb -s $d shell input keyevent 66 | Out-Null
Write-Output "已发送 $(Get-Date -Format HH:mm:ss)"
Start-Sleep 30

# 读底栏
$xml = Dump 't3'
$strip = [regex]::Match($xml, '(?:content-desc|text)="([^"]*\u8f6e[^"]*\u6b65[^"]*)"').Groups[1].Value
Write-Output ("底栏 = " + ($strip -replace '&#10;', ' | '))
$reply = [regex]::Match($xml, 'content-desc="([^"]*STATSOK[^"]*)"').Groups[1].Value
Write-Output ("回复 = " + $reply)
adb -s $d shell screencap -p /sdcard/t4.png | Out-Null
adb -s $d pull /sdcard/t4.png "$Dir\c_strip_live.png" | Out-Null

# 点底栏开面板
$sc = Center $xml 'content-desc="[^"]*\u8f6e[^"]*\u6b65'
if ($sc) { adb -s $d shell input tap $sc.x $sc.y | Out-Null; Start-Sleep 5; Write-Output "已点状态条 ($($sc.x),$($sc.y))" }
$xml2 = Dump 't5'
$rows = [regex]::Matches($xml2, '(?:content-desc|text)="([^"]{2,60})"') | ForEach-Object { $_.Groups[1].Value -replace '&#10;', ' | ' }
Write-Output '--- 面板条目 ---'
$rows | Where-Object { $_ -match '\u6a21\u578b\u7528\u65f6|\u5de5\u5177\u8c03\u7528\u7528\u65f6|TTFT|TPS|\u603b\u91cf|\u7f13\u5b58\u547d\u4e2d|\u8f93\u51fa|\u8f6e\u6b21' } | Select-Object -First 12
adb -s $d shell screencap -p /sdcard/t6.png | Out-Null
adb -s $d pull /sdcard/t6.png "$Dir\d_panel_live.png" | Out-Null
Write-Output 'done'
