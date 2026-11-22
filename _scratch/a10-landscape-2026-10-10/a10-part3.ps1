# A10 补测 part3（修正坐标：横屏 3200×2136，所有 y ≤ 2096）
param([string]$Dir = 'F:\workspace\pi-mobile\_scratch\a10-landscape-2026-10-10')
$d = '02888C1205441540'
function Dump([string]$n) {
  adb -s $d shell uiautomator dump /sdcard/$n.xml | Out-Null
  adb -s $d shell cat /sdcard/$n.xml > "$Dir\$n.xml"
  return Get-Content "$Dir\$n.xml" -Raw
}
function Anchors([string]$xml) {
  $parts = @()
  foreach ($k in @('已加载扩展与技能', '引擎日志', '工作区', '内嵌引擎自检')) {
    $m = [regex]::Match($xml, 'content-desc="' + $k + '[^"]*"[^>]*bounds="\[(-?\d+),(-?\d+)\]')
    $parts += ("$k=" + $(if ($m.Success) { $m.Groups[2].Value } else { '-' }))
  }
  return ($parts -join ' ')
}

# 0) 把 App 拉回前台 + 确认横屏尺寸
$sz = (adb -s $d shell wm size) -join ' '
Write-Output "wm size: $sz"
adb -s $d shell am start -n com.pipocket.pipoc/com.pipocket.pipocket.MainActivity | Out-Null
Start-Sleep 12
adb -s $d shell input tap 96 322 | Out-Null
Start-Sleep 6
$t = Dump 'a10_p3_top'
Write-Output ("展开态? " + ($t -match '收起日志'))
Write-Output ("顶态锚点: " + (Anchors $t))

# 1) 滚到底（起点在卡外 x=250；屏内 y 1900→300，手指上滑）
1..6 | ForEach-Object { adb -s $d shell input swipe 250 1900 250 300 220 | Out-Null; Start-Sleep 1 }
$b = Dump 'a10_p3_bottom'
Write-Output ("到底态锚点: " + (Anchors $b))

# 2) Test A：起点在**内层卡内**（y=1700）、回顶方向（手指下滑到 2080，屏内）⇒ 期望外层零位移
1..2 | ForEach-Object { adb -s $d shell input swipe 1000 1700 1000 2080 220 | Out-Null; Start-Sleep 1 }
$a = Dump 'a10_p3_testA'
Write-Output ("Test A 后锚点: " + (Anchors $a))

# 3) Test B：起点在**卡外**（x=250）、回顶方向（400→2000）×10 ⇒ 期望回顶
1..10 | ForEach-Object { adb -s $d shell input swipe 250 400 250 2000 220 | Out-Null; Start-Sleep 1 }
$t2 = Dump 'a10_p3_top2'
Write-Output ("Test B 后锚点: " + (Anchors $t2))
Write-Output ("顶态 sha=" + (Get-FileHash "$Dir\a10_p3_top.xml" -Algorithm SHA256).Hash.Substring(0, 12) +
              "  回顶后 sha=" + (Get-FileHash "$Dir\a10_p3_top2.xml" -Algorithm SHA256).Hash.Substring(0, 12))
Write-Output 'done'
