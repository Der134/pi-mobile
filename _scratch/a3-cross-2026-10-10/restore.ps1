# 设备还原：关诊断帧 → 删探针会话 → 清临时文件 → 重启引擎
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

# 1) 诊断帧关回 OFF
adb -s $d shell input tap 95 772 | Out-Null
Start-Sleep 5
$xml = Dump 'j1'
$row = Center $xml 'content-desc="压缩与重试&#10;'
adb -s $d shell input tap $row.x $row.y | Out-Null
Start-Sleep 5
$xml = Dump 'j2'
$sw = [regex]::Matches($xml, 'class="android.widget.Switch"[^>]*checked="(true|false)"[^>]*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"')
foreach ($s in $sw) {
  $sy = [int]$s.Groups[3].Value
  if ($sy -ge 700 -and $sy -le 900 -and $s.Groups[1].Value -eq 'true') {
    $sx = [int](([int]$s.Groups[2].Value + [int]$s.Groups[4].Value) / 2)
    $cyy = [int](($sy + [int]$s.Groups[5].Value) / 2)
    adb -s $d shell input tap $sx $cyy | Out-Null
    Write-Output "诊断帧已关 ($sx,$cyy)"
  }
}
Start-Sleep 4

# 2) 删探针会话（标题含 Part 1 of the A3 / A3SMALL 的行，逐个长按删除）
for ($round = 1; $round -le 4; $round++) {
  adb -s $d shell input tap 95 472 | Out-Null
  Start-Sleep 4
  $xml = Dump ("k{0}" -f $round)
  $rows = [regex]::Matches($xml, 'content-desc="(Part 1 of the A3[^"]{0,2500}?|A3SMALL[^"]{0,200}?)"[^>]*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"')
  if ($rows.Count -eq 0) { Write-Output "第 $round 轮：无探针会话残留"; break }
  $t = $rows[0]
  $ty = [int](([int]$t.Groups[3].Value + [int]$t.Groups[5].Value) / 2)
  adb -s $d shell input swipe 1163 $ty 1163 $ty 900 | Out-Null
  Start-Sleep 3
  $xml2 = Dump ("k{0}b" -f $round)
  $del = Center $xml2 'content-desc="删除会话"'
  if (-not $del) { Write-Output "第 $round 轮：菜单未出"; break }
  adb -s $d shell input tap $del.x $del.y | Out-Null
  Start-Sleep 3
  $xml3 = Dump ("k{0}c" -f $round)
  $ok = Center $xml3 'content-desc="删除"'
  if (-not $ok) { Write-Output "第 $round 轮：确认未出"; break }
  adb -s $d shell input tap $ok.x $ok.y | Out-Null
  Start-Sleep 5
  Write-Output "第 $round 轮：已删一个探针会话"
}

# 3) 重启引擎（使诊断帧关闭生效）
adb -s $d shell input tap 95 322 | Out-Null
Start-Sleep 5
$xml = Dump 'j3'
$rr = Center $xml 'content-desc="强制重启"'
if ($rr) { adb -s $d shell input tap $rr.x $rr.y | Out-Null; Write-Output '已强制重启'; Start-Sleep 22 }
Write-Output 'done'
