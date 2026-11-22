# A11 收尾：取 02 的名称（选择器顶行）+ 把主题还原为 21（PiPoC）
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

$xml = Dump 'z0'
$sel = Center $xml 'content-desc="选择主题"'
if (-not $sel) { Write-Output 'FAIL 设置页未见「选择主题」'; exit 1 }
adb -s $p shell input tap $sel.x $sel.y | Out-Null
Start-Sleep 4
1..8 | ForEach-Object { adb -s $p shell input swipe 720 1200 720 2800 200 | Out-Null; Start-Sleep -Milliseconds 250 }
$xml = Dump 'z1'
Write-Output '--- 选择器顶屏的全部 编号/名称 瓦片 ---'
foreach ($m in [regex]::Matches($xml, 'content-desc="(\d{2})&#10;([^"]{0,60})"')) {
  Write-Output ("  " + $m.Groups[1].Value + ' = ' + ($m.Groups[2].Value -replace '&#10;', ' / '))
}
$t02 = Center $xml 'content-desc="02&#10;'
Write-Output ("02 瓦片: " + $(if ($t02) { "($($t02.x),$($t02.y))" } else { '未定位' }))

# 还原 21：滚到目标行再点
$hit = $null
for ($try = 1; $try -le 8; $try++) {
  $x2 = Dump ("zr{0}" -f $try)
  $hit = Center $x2 'content-desc="21&#10;'
  if ($hit) { break }
  adb -s $p shell input swipe 720 2800 720 1600 300 | Out-Null
  Start-Sleep -Milliseconds 600
}
if ($hit) {
  adb -s $p shell input tap $hit.x $hit.y | Out-Null
  Start-Sleep 2
  adb -s $p shell input tap 1312 524 | Out-Null
  Start-Sleep 3
  $after = Dump 'z_final'
  Write-Output ("还原后 当前主题 = " + ([regex]::Match($after, 'App 主题（当前：([^）]{1,24})）').Groups[1].Value))
} else { Write-Output 'FAIL 未定位 21 瓦片' }
Write-Output 'done'
