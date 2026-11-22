# A10 补测 part5：补齐两个空白格 —— ① 展开态行为判据 ② Test A（起点在卡内 ⇒ 外层零位移）
# 定位法改进：内层卡 = scrollable 节点中**排除页面级**（页面 = 近似 [190,82][3200,2096]）后剩下的那个。
param([string]$Dir = 'F:\workspace\pi-mobile\_scratch\a10-landscape-2026-10-10')
$d = '02888C1205441540'
$PAGE = @{ x1 = 190; y1 = 82; x2 = 3200; y2 = 2096 }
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
function InnerCard([string]$xml) {
  $best = $null
  foreach ($n in [regex]::Matches($xml, '<node[^>]*>') | ForEach-Object { $_.Value }) {
    if ($n -match 'scrollable="true"') {
      $b = [regex]::Match($n, 'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"')
      if ($b.Success) {
        $x1 = [int]$b.Groups[1].Value; $y1 = [int]$b.Groups[2].Value
        $x2 = [int]$b.Groups[3].Value; $y2 = [int]$b.Groups[4].Value
        $isPage = ([Math]::Abs($x1 - $PAGE.x1) -lt 20) -and ([Math]::Abs($y1 - $PAGE.y1) -lt 20) -and ([Math]::Abs($y2 - $PAGE.y2) -lt 20)
        if (-not $isPage -and ($y2 - $y1) -ge 150) {
          return @{ x1 = $x1; y1 = $y1; x2 = $x2; y2 = $y2; h = ($y2 - $y1) }
        }
      }
    }
  }
  return $best
}
function FirstLogText([string]$xml, $card) {
  # 卡内第一条可见日志行（内容含 `⏱` 形式的时间戳）
  $best = $null
  foreach ($n in [regex]::Matches($xml, '<node[^>]*>') | ForEach-Object { $_.Value }) {
    $t = [regex]::Match($n, '(?:text|content-desc)="(\d\d:\d\d:\d\d[^"]{0,70})"')
    if ($t.Success) {
      $b = [regex]::Match($n, 'bounds="\[(-?\d+),(-?\d+)\]')
      if ($b.Success -and $card -and [int]$b.Groups[2].Value -ge $card.y1 -and [int]$b.Groups[2].Value -le $card.y2) {
        return $t.Groups[1].Value
      }
    }
  }
  return ''
}

# 0) 前台 + 引擎页
adb -s $d shell am start -n com.pipocket.pipoc/com.pipocket.pipocket.MainActivity | Out-Null
Start-Sleep 12
adb -s $d shell input tap 96 322 | Out-Null
Start-Sleep 5

# 1) 确保在顶部（卡外起点，手指下滑）
1..6 | ForEach-Object { adb -s $d shell input swipe 250 400 250 2000 200 | Out-Null; Start-Sleep 1 }

# 2) 展开日志（最多 3 次尝试，每次 dump 确认）
$expanded = $false
for ($i = 1; $i -le 3; $i++) {
  $x = Dump ("a10_p5_try$i")
  if ($x -match '收起日志') { $expanded = $true; Write-Output "第 $i 次：已处于展开态"; break }
  $m = [regex]::Match($x, 'content-desc="(展开完整日志[^"]*)"[^>]*bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"')
  if (-not $m.Success) { Write-Output "第 $i 次：未找到展开入口"; break }
  $ex = @{ x = [int](([int]$m.Groups[2].Value + [int]$m.Groups[4].Value) / 2); y = [int](([int]$m.Groups[3].Value + [int]$m.Groups[5].Value) / 2) }
  adb -s $d shell input tap $ex.x $ex.y | Out-Null
  Start-Sleep 6
  $y = Dump ("a10_p5_after$i")
  if ($y -match '收起日志') { $expanded = $true; Write-Output "第 $i 次：展开成功 ($($ex.x),$($ex.y))"; break }
  Write-Output "第 $i 次：仍为折叠态 ($($ex.x),$($ex.y))"
}
if (-not $expanded) { Write-Output '⚠️ 展开未成功，后续以折叠态记录（如实标注）' }

# 3) 顶态
$top = Dump 'a10_p5_top'
$card0 = InnerCard $top
Write-Output ("顶态锚点: " + (Anchors $top))
if ($card0) { Write-Output ("顶态内层卡: [$($card0.x1),$($card0.y1)][$($card0.x2),$($card0.y2)] h=$($card0.h)") }

# 4) 滚到底（卡外起点 x=250）
1..6 | ForEach-Object { adb -s $d shell input swipe 250 1900 250 300 200 | Out-Null; Start-Sleep 1 }
$bot = Dump 'a10_p5_bottom'
$cardB = InnerCard $bot
Write-Output ("到底态锚点: " + (Anchors $bot))
if ($cardB) { Write-Output ("到底态内层卡: [$($cardB.x1),$($cardB.y1)][$($cardB.x2),$($cardB.y2)] h=$($cardB.h)") }
$innerBefore = FirstLogText $bot $cardB
Write-Output "到底态卡内首行='$innerBefore'"

# 5) Test A：起点**取自卡内 bounds**，回顶方向（手指下滑），终点钳制在屏内
if ($cardB) {
  $ax = [int](($cardB.x1 + $cardB.x2) / 2)
  $ay = [int]($cardB.y1 + ($cardB.y2 - $cardB.y1) * 0.55)
  $ay2 = [Math]::Min(2090, $ay + 300)
  Write-Output "Test A: ($ax,$ay) -> ($ax,$ay2)  [卡内]"
  1..2 | ForEach-Object { adb -s $d shell input swipe $ax $ay $ax $ay2 220 | Out-Null; Start-Sleep 1 }
  $ta = Dump 'a10_p5_testA'
  $innerAfter = FirstLogText $ta $cardB
  Write-Output ("Test A 后锚点: " + (Anchors $ta))
  Write-Output "Test A 后卡内首行='$innerAfter'  （变化 ⇒ 内层确实滚了）"
  $outerSame = ((Anchors $ta) -eq (Anchors $bot))
  Write-Output "Test A 外层锚点是否与到底态全同（期望 True）: $outerSame"
  Write-Output "Test A 内层首行是否变化（期望 True）: $($innerAfter -ne $innerBefore)"
}

# 6) Test B：卡外起点回顶 ×10 ⇒ 期望回到顶态锚点
1..10 | ForEach-Object { adb -s $d shell input swipe 250 400 250 2000 200 | Out-Null; Start-Sleep 1 }
$t2 = Dump 'a10_p5_top2'
Write-Output ("Test B 后锚点: " + (Anchors $t2))
Write-Output "是否回到顶态锚点（期望 True）: $((Anchors $t2) -eq (Anchors $top))"
Write-Output 'done'
