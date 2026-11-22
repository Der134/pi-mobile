# A10 补测 part4：**展开态**行为判据（Test A 起点动态取自卡内 bounds；Test B 卡外回顶）
param([string]$Dir = 'F:\workspace\pi-mobile\_scratch\a10-landscape-2026-10-10')
$d = '02888C1205441540'
function Dump([string]$n) {
  adb -s $d shell uiautomator dump /sdcard/$n.xml | Out-Null
  adb -s $d shell cat /sdcard/$n.xml > "$Dir\$n.xml"
  return Get-Content "$Dir\$n.xml" -Raw
}
function Anchors([string]$xml) {
  $p = @()
  foreach ($k in @('已加载扩展与技能', '引擎日志', '工作区', '内嵌引擎自检')) {
    $m = [regex]::Match($xml, 'content-desc="' + $k + '[^"]*"[^>]*bounds="\[(-?\d+),(-?\d+)\]')
    $p += ("$k=" + $(if ($m.Success) { $m.Groups[2].Value } else { '-' }))
  }
  return ($p -join ' ')
}
function CardBounds([string]$xml) {
  # 展开态内层日志 = 唯一高度 > 300 的 scrollable 节点（折叠态为 280）
  $best = $null
  foreach ($n in [regex]::Matches($xml, '<node[^>]*>') | ForEach-Object { $_.Value }) {
    if ($n -match 'scrollable="true"') {
      $b = [regex]::Match($n, 'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"')
      if ($b.Success) {
        $h = [int]$b.Groups[4].Value - [int]$b.Groups[2].Value
        if ($h -gt 300 -and ($best -eq $null -or $h -gt $best.h)) {
          $best = @{ x1 = [int]$b.Groups[1].Value; y1 = [int]$b.Groups[2].Value; x2 = [int]$b.Groups[3].Value; y2 = [int]$b.Groups[4].Value; h = $h }
        }
      }
    }
  }
  return $best
}

# 1) 回顶 + 展开
adb -s $d shell input tap 96 322 | Out-Null
Start-Sleep 5
$t = Dump 'a10_p4_pre'
if ($t -notmatch '收起日志') {
  $m = [regex]::Match($t, 'content-desc="(展开完整日志[^"]*)"[^>]*bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"')
  if ($m.Success) {
    $ex = @{ x = [int](([int]$m.Groups[2].Value + [int]$m.Groups[4].Value) / 2); y = [int](([int]$m.Groups[3].Value + [int]$m.Groups[5].Value) / 2) }
    adb -s $d shell input tap $ex.x $ex.y | Out-Null
    Write-Output "已展开 ($($ex.x),$($ex.y))"
    Start-Sleep 6
  }
}
$t0 = Dump 'a10_p4_top'
Write-Output ("展开态? " + ($t0 -match '收起日志') + "   顶态锚点: " + (Anchors $t0))
$card0 = CardBounds $t0
if ($card0) { Write-Output ("顶态内层卡 bounds: [$($card0.x1),$($card0.y1)][$($card0.x2),$($card0.y2)] h=$($card0.h)") }

# 2) 滚到底（卡外起点 x=250）
1..6 | ForEach-Object { adb -s $d shell input swipe 250 1900 250 300 220 | Out-Null; Start-Sleep 1 }
$b = Dump 'a10_p4_bottom'
Write-Output ("到底态锚点: " + (Anchors $b))
$cardB = CardBounds $b
if ($cardB) { Write-Output ("到底态内层卡 bounds: [$($cardB.x1),$($cardB.y1)][$($cardB.x2),$($cardB.y2)] h=$($cardB.h)") }

# 3) Test A：起点取**到底态卡内**（x 取卡中线，y 取卡内 60% 处），回顶方向、终点仍在屏内
if ($cardB) {
  $ax = [int](($cardB.x1 + $cardB.x2) / 2)
  $ay = [int]($cardB.y1 + ($cardB.y2 - $cardB.y1) * 0.6)
  $ay2 = [Math]::Min(2090, $ay + 380)
  Write-Output "Test A swipe: ($ax,$ay) -> ($ax,$ay2)"
  1..2 | ForEach-Object { adb -s $d shell input swipe $ax $ay $ax $ay2 220 | Out-Null; Start-Sleep 1 }
  $a = Dump 'a10_p4_testA'
  Write-Output ("Test A 后锚点: " + (Anchors $a))
}

# 4) Test B：卡外起点、回顶方向 ×10
1..10 | ForEach-Object { adb -s $d shell input swipe 250 400 250 2000 220 | Out-Null; Start-Sleep 1 }
$t2 = Dump 'a10_p4_top2'
Write-Output ("Test B 后锚点(应回到顶态): " + (Anchors $t2))
Write-Output 'done'
