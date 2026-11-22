# A11：打开主题选择器，逐屏 dump ⇒ 建「编号 ↔ 主题名」身份表（并顺便把主题恢复成 21）
$p = '3B1647011PA00000'
$dir = 'F:\workspace\pi-mobile\_scratch\a11-phone-themes-2026-10-10'
function Dump([string]$name) {
  adb -s $p shell uiautomator dump /sdcard/$name.xml | Out-Null
  adb -s $p shell cat /sdcard/$name.xml > "$dir\$name.xml"
  return Get-Content "$dir\$name.xml" -Raw
}
function Center([string]$xml, [string]$pat) {
  $m = [regex]::Match($xml, $pat + '[^>]*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"')
  if (-not $m.Success) { return $null }
  return @{ x = [int](([int]$m.Groups[1].Value + [int]$m.Groups[3].Value) / 2); y = [int](([int]$m.Groups[2].Value + [int]$m.Groups[4].Value) / 2) }
}
function Names([string]$xml) {
  $out = @{}
  foreach ($m in [regex]::Matches($xml, 'content-desc="(\d{2})&#10;([^"]{0,40})"')) {
    $out[$m.Groups[1].Value] = ($m.Groups[2].Value -replace '&#10;', ' / ')
  }
  return $out
}

# 打开选择器
$xml = Dump 'm0'
$sel = Center $xml 'content-desc="选择主题"'
if (-not $sel) { Write-Output 'FAIL 找不到「选择主题」行（先确保在设置页）'; exit 1 }
adb -s $p shell input tap $sel.x $sel.y | Out-Null
Start-Sleep 4
1..8 | ForEach-Object { adb -s $p shell input swipe 720 1200 720 2800 200 | Out-Null; Start-Sleep -Milliseconds 250 }   # 滚到顶

$table = @{}
for ($i = 1; $i -le 8; $i++) {
  $xml = Dump ("m{0}" -f $i)
  foreach ($k in (Names $xml).Keys) { $table[$k] = (Names $xml)[$k] }
  adb -s $p shell input swipe 720 2800 720 1400 300 | Out-Null
  Start-Sleep -Milliseconds 600
}
Write-Output '--- 编号 ↔ 主题名（本机 dump 实测）---'
$table.Keys | Sort-Object | ForEach-Object { "$_ = $($table[$_])" }
Write-Output ("共 " + $table.Count + " 套")

# 恢复主题 21
1..8 | ForEach-Object { adb -s $p shell input swipe 720 1200 720 2800 200 | Out-Null; Start-Sleep -Milliseconds 250 }
$hit = $null
for ($try = 1; $try -le 6; $try++) {
  $xml = Dump ("r{0}" -f $try)
  $hit = Center $xml 'content-desc="21&#10;'
  if ($hit) { break }
  adb -s $p shell input swipe 720 2800 720 1700 300 | Out-Null
  Start-Sleep -Milliseconds 600
}
if ($hit) {
  adb -s $p shell input tap $hit.x $hit.y | Out-Null
  Start-Sleep 2
  adb -s $p shell input tap 1312 524 | Out-Null
  Start-Sleep 3
  $after = Dump 'r_final'
  Write-Output ("已点 21 并关闭；页面签名标记 = " + ([regex]::Match($after, 'content-desc="(PiPoC|PiPoG)[^"]{0,24}"').Groups[1].Value))
} else { Write-Output 'FAIL 未定位到 21 瓦片' }
Write-Output 'done'
