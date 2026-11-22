# A10 补测：平板**横屏（wide）**引擎页 + 日志卡**展开态**的死区 % 与「可正常回顶」判据
# 口径对齐 ISSUE-076：死区 = 内层日志 SingleChildScrollView 高度 / 页面视口高度；整卡/视口另列。
# 锚点 4 个（与竖屏那轮同名）：已加载扩展与技能 / 引擎日志 / 工作区 / 内嵌引擎自检
param([string]$Dir = 'F:\workspace\pi-mobile\_scratch\a10-landscape-2026-10-10')
$d = '02888C1205441540'
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
function Dump([string]$name) {
  adb -s $d shell uiautomator dump /sdcard/$name.xml | Out-Null
  adb -s $d shell cat /sdcard/$name.xml > "$Dir\$name.xml"
  return Get-Content "$Dir\$name.xml" -Raw
}
function Nodes([string]$xml) {
  return [regex]::Matches($xml, '<node[^>]*>') | ForEach-Object { $_.Value }
}
function Bounds($node) {
  $b = [regex]::Match($node, 'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"')
  if (-not $b.Success) { return $null }
  return @{ x1 = [int]$b.Groups[1].Value; y1 = [int]$b.Groups[2].Value; x2 = [int]$b.Groups[3].Value; y2 = [int]$b.Groups[4].Value }
}
function AnchorYs([string]$xml) {
  $out = @{}
  foreach ($k in @('已加载扩展与技能', '引擎日志', '工作区', '内嵌引擎自检')) {
    $m = [regex]::Match($xml, 'content-desc="' + $k + '[^"]*"[^>]*bounds="\[(-?\d+),(-?\d+)\]')
    if ($m.Success) { $out[$k] = [int]$m.Groups[2].Value } else { $out[$k] = -1 }
  }
  return $out
}

# 0) 确认横屏
$wm = (adb -s $d shell wm size) -join ' '
Write-Output "wm size: $wm"
adb -s $d shell am force-stop com.pipocket.pipoc | Out-Null
Start-Sleep 3
adb -s $d shell am start -n com.pipocket.pipoc/com.pipocket.pipocket.MainActivity | Out-Null
Start-Sleep 16
adb -s $d shell input tap 96 322 | Out-Null   # 引擎页（rail）
Start-Sleep 6

# 1) 折叠态 dump（记视口与折叠尺寸）
$t0 = Dump 'a10_t0'
$n0 = Nodes $t0
$scrollables = @()
foreach ($n in $n0) {
  if ($n -match 'scrollable="true"') {
    $b = Bounds $n
    if ($b) { $scrollables += ("scrollable [{0},{1}][{2},{3}] h={4}" -f $b.x1, $b.y1, $b.x2, $b.y2, ($b.y2 - $b.y1)) }
  }
}
Write-Output "折叠态 scrollable 节点数 = $($scrollables.Count)"
$scrollables | Select-Object -First 6 | ForEach-Object { Write-Output "  $_" }
$anchorTop = AnchorYs $t0
Write-Output ("折叠态锚点: " + (($anchorTop.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join ' '))

# 2) 展开日志
$ex = $null
$m = [regex]::Match($t0, 'content-desc="(展开完整日志[^"]*)"[^>]*bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"')
if ($m.Success) {
  $ex = @{ x = [int](([int]$m.Groups[2].Value + [int]$m.Groups[4].Value) / 2); y = [int](([int]$m.Groups[3].Value + [int]$m.Groups[5].Value) / 2) }
  adb -s $d shell input tap $ex.x $ex.y | Out-Null
  Write-Output "已展开日志 ($($ex.x),$($ex.y))"
  Start-Sleep 6
} else { Write-Output '未找到展开入口'; exit 1 }

$e0 = Dump 'a10_e0'
$ne = Nodes $e0
$scrE = @()
foreach ($n in $ne) {
  if ($n -match 'scrollable="true"') {
    $b = Bounds $n
    if ($b) { $scrE += @{ x1 = $b.x1; y1 = $b.y1; x2 = $b.x2; y2 = $b.y2; h = ($b.y2 - $b.y1) } }
  }
}
Write-Output "展开态 scrollable 节点数 = $($scrE.Count)"
$scrE | Sort-Object { -$_.h } | Select-Object -First 6 | ForEach-Object { Write-Output ("  [{0},{1}][{2},{3}] h={4}" -f $_.x1, $_.y1, $_.x2, $_.y2, $_.h) }
$anchorE = AnchorYs $e0
Write-Output ("展开态锚点(顶): " + (($anchorE.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join ' '))

Write-Output 'done-part1'
