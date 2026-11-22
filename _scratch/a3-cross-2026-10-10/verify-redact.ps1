# 真机验证 ISSUE-089 脱敏修复：重开诊断面 → 重启 → kimi-k3 触发失败压缩 → 读日志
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

# 1) 设置 → 压缩与重试
adb -s $d shell am start -n com.pipocket.pipoc/com.pipocket.pipocket.MainActivity | Out-Null
Start-Sleep 14
adb -s $d shell input tap 95 772 | Out-Null
Start-Sleep 5
$xml = Dump 'g1'
$row = Center $xml 'content-desc="压缩与重试&#10;'
adb -s $d shell input tap $row.x $row.y | Out-Null
Start-Sleep 5
# 2) 把 y 700-900 之间未开的开关打开（= 诊断帧）
$xml = Dump 'g2'
$sw = [regex]::Matches($xml, 'class="android.widget.Switch"[^>]*checked="(true|false)"[^>]*bounds="\[([0-9]+),([0-9]+)\]\[([0-9]+),([0-9]+)\]"')
foreach ($s in $sw) {
  $sy = [int]$s.Groups[3].Value
  if ($sy -ge 700 -and $sy -le 900 -and $s.Groups[1].Value -eq 'false') {
    $sx = [int](([int]$s.Groups[2].Value + [int]$s.Groups[4].Value) / 2)
    $cyy = [int](($sy + [int]$s.Groups[5].Value) / 2)
    adb -s $d shell input tap $sx $cyy | Out-Null
    Write-Output "诊断开关已打开 ($sx,$cyy)"
  }
}
Start-Sleep 4
$xml = Dump 'g3'
$states = ([regex]::Matches($xml, 'Switch"[^>]*checked="(true|false)"[^>]*bounds="\[[0-9]+,(\d+)\]') | ForEach-Object { "y$($_.Groups[2].Value)=$($_.Groups[1].Value)" }) -join ' '
Write-Output "开关状态: $states"

# 3) 引擎页 → 强制重启
adb -s $d shell input tap 95 322 | Out-Null
Start-Sleep 5
$xml = Dump 'g4'
$rr = Center $xml 'content-desc="强制重启"'
if ($rr) { adb -s $d shell input tap $rr.x $rr.y | Out-Null; Write-Output '已强制重启'; Start-Sleep 25 }

# 4) 聊天 → 模型切 kimi-k3
adb -s $d shell input tap 95 622 | Out-Null
Start-Sleep 5
$xml = Dump 'g5'
$chip = Center $xml 'content-desc="[a-z\-]+ · [a-z0-9.\-]+"'
if ($chip) { adb -s $d shell input tap $chip.x $chip.y | Out-Null; Start-Sleep 5 }
$xml = Dump 'g6'
$k = Center $xml 'content-desc="moonshotai-cn/kimi-k3'
if ($k) { adb -s $d shell input tap $k.x $k.y | Out-Null; Write-Output '已切 kimi-k3'; Start-Sleep 6 } else { Write-Output '未找到 kimi-k3 行' }
$xml = Dump 'g7'
$cur = [regex]::Match($xml, 'content-desc="([a-z\-]+ · [a-z0-9.\-]+)"').Groups[1].Value
Write-Output "当前模型 = $cur"

# 5) 更多 → 立即压缩上下文 → 压缩
$more = Center $xml 'content-desc="更多"'
if ($more) { adb -s $d shell input tap $more.x $more.y | Out-Null; Start-Sleep 4 }
$xml = Dump 'g8'
$item = Center $xml 'content-desc="立即压缩上下文"'
if ($item) { adb -s $d shell input tap $item.x $item.y | Out-Null; Start-Sleep 4 }
$xml = Dump 'g9'
$btn = Center $xml 'content-desc="压缩"'
if ($btn) { adb -s $d shell input tap $btn.x $btn.y | Out-Null; Write-Output "已触发压缩 $(Get-Date -Format HH:mm:ss)"; Start-Sleep 25 }

# 6) 引擎页 → 展开日志 → 截图
adb -s $d shell input tap 95 322 | Out-Null
Start-Sleep 5
$xml = Dump 'g10'
if ($xml -notmatch '收起日志') {
  $ex = Center $xml 'content-desc="展开完整日志'
  if ($ex) { adb -s $d shell input tap $ex.x $ex.y | Out-Null; Start-Sleep 4 }
}
1..7 | ForEach-Object { adb -s $d shell input swipe 1163 2300 1163 700 300 | Out-Null; Start-Sleep 2 }
adb -s $d shell screencap -p /sdcard/g11.png | Out-Null
adb -s $d pull /sdcard/g11.png "$Dir\log_redact_v1211.png" | Out-Null
Write-Output 'done'
