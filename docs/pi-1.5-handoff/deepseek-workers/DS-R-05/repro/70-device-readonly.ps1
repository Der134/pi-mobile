$ErrorActionPreference='Continue'
$out = [ordered]@{ generatedLocal = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz'); targetSerial='02888C1205441540'; readOnly = $true; note='DS-R read-only device identity probes; no input/install/setting/collection' }
function RunTool([string]$name, [string]$exe, [string[]]$argList) {
  $raw = & $exe @argList 2>&1 | Out-String
  $code = $LASTEXITCODE
  return [ordered]@{ name=$name; argv=(@($exe)+$argList); exit=$code; stdout=$raw.Trim(); stdoutLength=$raw.Length }
}
$adb = 'D:/Android/sdk/platform-tools/adb.exe'
$out.adbDevices = RunTool 'adb-devices-l' $adb @('devices','-l')
$props = [ordered]@{}
foreach ($p in @('ro.product.model','ro.product.device','ro.build.version.release','ro.build.version.sdk','ro.product.cpu.abi','ro.serialno')) {
  $props[$p] = RunTool ('getprop-'+$p) $adb @('-s','02888C1205441540','shell','getprop',$p)
}
$out.props = $props
$out.wmSize = RunTool 'wm-size' $adb @('-s','02888C1205441540','shell','wm','size')
$out.currentFocus = RunTool 'dumpsys-window-focus' $adb @('-s','02888C1205441540','shell','dumpsys','window','windows')
$out | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 'D:/PiAndroidTemp/workspaces/DS-R-20261106161157-76f1/logs/70-device-readonly.json'
Write-Output 'WROTE'
