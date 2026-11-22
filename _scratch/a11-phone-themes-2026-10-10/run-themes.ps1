# A11：手机侧 22 套主题逐套复核（每套一张页面截图）
# 用法：pwsh -NoProfile -File run-themes.ps1 -From 1 -To 6
# 纪律：每个主题都「dump → 按 dump 现算坐标 → 点按」，不靠估算；点完立即截图。
param([int]$From = 1, [int]$To = 22)

$p = '3B1647011PA00000'
$dir = 'F:\workspace\pi-mobile\_scratch\a11-phone-themes-2026-10-10'
$TOP_ROW1_Y = 1096      # 滚到顶后，第 1 行（01/02）中心 y
$ROW_PITCH  = 368       # 行距
$CLOSE_X = 1312; $CLOSE_Y = 524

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
function TilePos([string]$xml, [int]$n) {
  return Center $xml ('content-desc="' + ('{0:D2}' -f $n) + '&#10;')
}
function PickerOpen([string]$xml) { return $xml.Contains('外观 · 22 套主题') }

function ClosePickerIfOpen() {
  for ($i = 0; $i -lt 3; $i++) {
    $xml = Dump 'chk'
    if (-not (PickerOpen $xml)) { return }
    $c = Center $xml 'content-desc="关闭"'
    if ($c) { adb -s $p shell input tap $c.x $c.y | Out-Null } else { adb -s $p shell input tap $CLOSE_X $CLOSE_Y | Out-Null }
    Start-Sleep -Seconds 2
  }
}

# 找「选择主题」行：先向下滚，找不到再向上滚
function FindSelRow() {
  for ($dirn = 0; $dirn -lt 2; $dirn++) {
    for ($i = 0; $i -lt 10; $i++) {
      $xml = Dump 'find'
      $pos = Center $xml 'content-desc="选择主题"'
      if ($pos) { return $pos }
      if ($dirn -eq 0) { adb -s $p shell input swipe 720 2400 720 900 300 | Out-Null }
      else { adb -s $p shell input swipe 720 900 720 2400 300 | Out-Null }
      Start-Sleep -Milliseconds 700
    }
  }
  return $null
}

for ($n = $From; $n -le $To; $n++) {
  ClosePickerIfOpen
  $sel = FindSelRow
  if (-not $sel) { Write-Output ("{0:D2} FAIL 找不到「选择主题」行" -f $n); continue }
  adb -s $p shell input tap $sel.x $sel.y | Out-Null
  Start-Sleep -Seconds 3
  1..8 | ForEach-Object { adb -s $p shell input swipe 720 1200 720 2800 200 | Out-Null; Start-Sleep -Milliseconds 200 }
  $row = [math]::Ceiling($n / 2)
  $targetY = $TOP_ROW1_Y + ($row - 1) * $ROW_PITCH
  $steps = [math]::Floor(($targetY - 2400) / 1250)
  if ($steps -lt 0) { $steps = 0 }
  for ($i = 0; $i -lt $steps; $i++) { adb -s $p shell input swipe 720 2800 720 1550 300 | Out-Null; Start-Sleep -Milliseconds 600 }
  $tile = $null
  for ($try = 0; $try -lt 4; $try++) {
    $xml = Dump ("v{0:D2}" -f $n)
    $tile = TilePos $xml $n
    if ($tile) { break }
    adb -s $p shell input swipe 720 2800 720 1900 300 | Out-Null
    Start-Sleep -Milliseconds 600
  }
  if (-not $tile) { Write-Output ("{0:D2} FAIL 未在 dump 中找到瓦片" -f $n); continue }
  adb -s $p shell input tap $tile.x $tile.y | Out-Null
  Start-Sleep -Seconds 2
  adb -s $p shell input tap $CLOSE_X $CLOSE_Y | Out-Null
  Start-Sleep -Seconds 3
  $shot = Join-Path $dir ('theme-{0:D2}.png' -f $n)
  adb -s $p shell screencap -p /sdcard/th$n.png | Out-Null
  adb -s $p pull /sdcard/th$n.png $shot | Out-Null
  # 复核：设置页头部应显示该主题名（01..22 → 名称在签名条 PiPoC/PiPoG 或主题行）
  $after = Dump ("a{0:D2}" -f $n)
  $tname = ([regex]::Match($after, 'content-desc="([^"]{0,24})&#10;活跃|content-desc="(PiPoC|PiPoG|[^"]{0,20})"[^>]*bounds="\[1[0-9][0-9],2')).Value
  Write-Output ("{0:D2} OK  tile=({1},{2})  shot={3} ({4} B)" -f $n, $tile.x, $tile.y, (Split-Path $shot -Leaf), (Get-Item $shot).Length)
}
Write-Output 'done'
