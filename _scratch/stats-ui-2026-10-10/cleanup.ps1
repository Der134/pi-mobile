# 清理：关面板 → 清搜索框 → 删测试会话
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

$xml = Dump 'x0'
$close = Center $xml 'content-desc="关闭"'
if ($close) { adb -s $d shell input tap $close.x $close.y | Out-Null; Start-Sleep 4; Write-Output '面板已关' }

# 清搜索框
$xml = Dump 'x1'
$clr = Center $xml 'content-desc="清空"'
if ($clr) { adb -s $d shell input tap $clr.x $clr.y | Out-Null; Start-Sleep 3; Write-Output '搜索框已清空' }

# 删测试会话（标题 reply with exactly STATSOK）
for ($i = 1; $i -le 3; $i++) {
  $xml = Dump ("x{0}" -f (10 + $i))
  $row = [regex]::Match($xml, 'content-desc="(reply with exactly STATSOK[^"]{0,80})"[^>]*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"')
  if (-not $row.Success) { Write-Output "第 $i 轮：无该会话残留"; break }
  $ry = [int](([int]$row.Groups[3].Value + [int]$row.Groups[5].Value) / 2)
  adb -s $d shell input swipe 1665 $ry 1665 $ry 900 | Out-Null
  Start-Sleep 3
  $xml2 = Dump ("x{0}b" -f (10 + $i))
  $del = Center $xml2 'content-desc="删除会话"'
  if (-not $del) { Write-Output "第 $i 轮：菜单未出"; break }
  adb -s $d shell input tap $del.x $del.y | Out-Null
  Start-Sleep 3
  $xml3 = Dump ("x{0}c" -f (10 + $i))
  $ok = Center $xml3 'content-desc="删除"'
  if (-not $ok) { Write-Output "第 $i 轮：确认未出"; break }
  adb -s $d shell input tap $ok.x $ok.y | Out-Null
  Start-Sleep 5
  Write-Output "第 $i 轮：已删一个测试会话"
}
$xml = Dump 'x99'
Write-Output ("残留 STATSOK = " + ([regex]::Matches($xml, 'STATSOK').Count))
Write-Output 'done'
