# A11 收尾校验：滚到「外观」卡片，读「App 主题（当前：X）」确证当前主题
$p = '3B1647011PA00000'
$dir = 'F:\workspace\pi-mobile\_scratch\a11-phone-themes-2026-10-10'
function Dump([string]$name) {
  adb -s $p shell uiautomator dump /sdcard/$name.xml | Out-Null
  adb -s $p shell cat /sdcard/$name.xml > "$dir\$name.xml"
  return Get-Content "$dir\$name.xml" -Raw
}
$found = $null
for ($dirn = 0; $dirn -lt 2; $dirn++) {
  for ($i = 0; $i -lt 10; $i++) {
    $xml = Dump 'vfy'
    $m = [regex]::Match($xml, 'App 主题（当前：([^）]{1,24})）')
    if ($m.Success) { $found = $m.Groups[1].Value; break }
    if ($dirn -eq 0) { adb -s $p shell input swipe 720 2400 720 900 300 | Out-Null } else { adb -s $p shell input swipe 720 900 720 2400 300 | Out-Null }
    Start-Sleep -Milliseconds 700
  }
  if ($found) { break }
}
Write-Output ("当前主题 = " + $(if ($found) { $found } else { '未读到（页面未含外观卡片）' }))
