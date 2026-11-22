# A10 补测 part2：横屏展开态的行为判据（Test A 起点在内层内 / Test B 起点在外）+ 回顶
param([string]$Dir = 'F:\workspace\pi-mobile\_scratch\a10-landscape-2026-10-10')
$d = '02888C1205441540'
function Dump([string]$name) {
  adb -s $d shell uiautomator dump /sdcard/$name.xml | Out-Null
  adb -s $d shell cat /sdcard/$name.xml > "$Dir\$name.xml"
  return Get-Content "$Dir\$name.xml" -Raw
}
function AnchorYs([string]$xml) {
  $o = [ordered]@{}
  foreach ($k in @('已加载扩展与技能', '引擎日志', '工作区', '内嵌引擎自检')) {
    $m = [regex]::Match($xml, 'content-desc="' + $k + '[^"]*"[^>]*bounds="\[(-?\d+),(-?\d+)\]')
    $o[$k] = if ($m.Success) { [int]$m.Groups[2].Value } else { -1 }
  }
  return $o
}
function FirstLogLine([string]$xml) {
  # 日志首行形如 `HH:MM:SS ════ 引擎启动…` 或 `[diag …]`
  $m = [regex]::Match($xml, 'text="(\d\d:\d\d:\d\d[^"]{0,60})"')
  if (-not $m.Success) { $m = [regex]::Match($xml, 'content-desc="(\d\d:\d\d:\d\d[^"]{0,60})"') }
  return $m.Groups[1].Value
}
function Show([string]$tag, [string]$xml) {
  $a = AnchorYs $xml
  Write-Output ("$tag 锚点: " + (($a.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join ' ') + "  首行='" + (FirstLogLine $xml) + "'")
}

# 当前应仍是展开态（part1 结尾展开过）
$e0 = Dump 'a10_p2_e0'
Show '顶态(展开)' $e0

# 1) 滚到底：起点在内层之外（y=2050，卡下方）、手指上滑 ×6
1..6 | ForEach-Object { adb -s $d shell input swipe 1000 2050 1000 400 250 | Out-Null; Start-Sleep 1 }
$bot = Dump 'a10_p2_bottom'
Show '到底态' $bot

# 2) Test A：起点**在内层内**（y=1800）、回顶方向（手指下滑）×2 ⇒ 期望外层零位移
1..2 | ForEach-Object { adb -s $d shell input swipe 1000 1800 1000 2400 250 | Out-Null; Start-Sleep 1 }
$a = Dump 'a10_p2_testA'
Show 'Test A 后' $a

# 3) Test B：起点**在内层之外**（y=2050）、回顶方向 ×8 ⇒ 期望回顶（锚点回到顶态）
1..8 | ForEach-Object { adb -s $d shell input swipe 1000 2050 1000 300 250 | Out-Null; Start-Sleep 1 }
$top = Dump 'a10_p2_top'
Show 'Test B 后(应回顶)' $top

# 4) 与启动态顶态比对（sha256）
Write-Output ("顶态 dump sha256 = " + (Get-FileHash "$Dir\a10_p2_e0.xml" -Algorithm SHA256).Hash.Substring(0, 16))
Write-Output ("回顶后 dump sha256 = " + (Get-FileHash "$Dir\a10_p2_top.xml" -Algorithm SHA256).Hash.Substring(0, 16))
Write-Output 'done'
