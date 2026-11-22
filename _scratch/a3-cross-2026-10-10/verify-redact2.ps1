# 用「新会话 + 会失败的供应商」验脱敏：导入夹具 → kimi-k3 压缩（429，不计费）→ 读日志
param([string]$Dir = 'F:\workspace\a3-cross-2026-10-10')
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

adb -s $d push 'F:\workspace\pi-mobile\_scratch\a3-stall-2026-10-10\a3session.jsonl' /sdcard/Download/a3b.jsonl | Out-Null
adb -s $d shell input tap 95 622 | Out-Null
Start-Sleep 5
$xml = Dump 'h1'
$box = Center $xml 'class="android.widget.EditText"'
if (-not $box) { Write-Output '未找到输入框'; exit 1 }
adb -s $d shell input tap $box.x $box.y | Out-Null
Start-Sleep 2
foreach ($w in '/import', '%s', '/sdcard/Download/a3b.jsonl') { adb -s $d shell input text $w | Out-Null; Start-Sleep 1 }
Start-Sleep 1
adb -s $d shell input keyevent 66 | Out-Null
Write-Output "导入已发送 $(Get-Date -Format HH:mm:ss)"
Start-Sleep 30
$xml = Dump 'h2'
Write-Output ("已上屏 = " + ($xml -match 'Part 1 of the A3'))
$cur = [regex]::Match($xml, 'content-desc="([a-z\-]+ · [a-z0-9.\-]+)"').Groups[1].Value
Write-Output "模型 = $cur"

# 触发压缩
$more = Center $xml 'content-desc="更多"'
if ($more) { adb -s $d shell input tap $more.x $more.y | Out-Null; Start-Sleep 4 }
$xml = Dump 'h3'
$item = Center $xml 'content-desc="立即压缩上下文"'
if ($item) { adb -s $d shell input tap $item.x $item.y | Out-Null; Start-Sleep 4 }
$xml = Dump 'h4'
$btn = Center $xml 'content-desc="压缩"'
if ($btn) { adb -s $d shell input tap $btn.x $btn.y | Out-Null; Write-Output "已触发压缩 $(Get-Date -Format HH:mm:ss)"; Start-Sleep 25 }

# 读日志
adb -s $d shell input tap 95 322 | Out-Null
Start-Sleep 5
$xml = Dump 'h5'
if ($xml -notmatch '收起日志') {
  $ex = Center $xml 'content-desc="展开完整日志'
  if ($ex) { adb -s $d shell input tap $ex.x $ex.y | Out-Null; Start-Sleep 4 }
}
1..8 | ForEach-Object { adb -s $d shell input swipe 1163 2300 1163 700 300 | Out-Null; Start-Sleep 2 }
adb -s $d shell screencap -p /sdcard/h6.png | Out-Null
adb -s $d pull /sdcard/h6.png "$Dir\log_redact2.png" | Out-Null
Write-Output 'done'
