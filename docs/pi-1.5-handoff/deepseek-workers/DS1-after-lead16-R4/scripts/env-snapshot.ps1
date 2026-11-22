$ErrorActionPreference = 'Stop'
$root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3'
$out = [ordered]@{}
$out.when = (Get-Date).ToString('o')
$out.cwd = (Get-Location).Path
$out.env = [ordered]@{ TEMP = $env:TEMP; TMP = $env:TMP; TMPDIR = $env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT = $env:PI_ANDROID_WORKSPACE_ROOT }
$out.drive = [ordered]@{ D_freeGB = [math]::Round((Get-PSDrive D).Free / 1GB, 2); D_usedGB = [math]::Round((Get-PSDrive D).Used / 1GB, 2) }
$paths = [ordered]@{
  candidateZip = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
  baselineApk  = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk'
  flutter      = 'F:/flutter-sdk/bin/flutter.bat'
  dart         = 'F:/flutter-sdk/bin/dart.bat'
  node         = 'D:/Programs/nodejs/node.exe'
  outputDir    = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4'
  r3dir        = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3'
  r2dir        = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2'
  dispatchDir  = 'D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2'
}
$out.paths = [ordered]@{}
foreach ($k in $paths.Keys) { $out.paths[$k] = [ordered]@{ path = $paths[$k]; exists = (Test-Path -LiteralPath $paths[$k]) } }
$repos = [ordered]@{}
foreach ($r in @('F:/workspace/pi-mobile', 'F:/workspace/pi-mobile/pipocket')) {
  $head = (& git -C $r rev-parse HEAD 2>$null)
  $status = @(& git -C $r status --porcelain 2>$null)
  $repos[$r] = [ordered]@{ head = ($head | Out-String).Trim(); statusCount = $status.Count; statusFirst = @($status | Select-Object -First 5) }
}
$out.repos = $repos
$versions = [ordered]@{}
$versions.pwsh = (& pwsh -NoProfile -Command '$PSVersionTable.PSVersion.ToString()' | Out-String).Trim()
$versions.git = (& git --version | Out-String).Trim()
$versions.python = (& python --version 2>&1 | Out-String).Trim()
$versions.node = (& 'D:/Programs/nodejs/node.exe' --version | Out-String).Trim()
try { $versions.flutter = (& 'F:/flutter-sdk/bin/flutter.bat' --version 2>&1 | Out-String).Trim() } catch { $versions.flutter = 'ERROR: ' + $_.Exception.Message }
try { $versions.dart = (& 'F:/flutter-sdk/bin/dart.bat' --version 2>&1 | Out-String).Trim() } catch { $versions.dart = 'ERROR: ' + $_.Exception.Message }
$out.versions = $versions
$r2 = [ordered]@{ exists = $false; top = @(); checks = @() }
if (Test-Path -LiteralPath $paths.r2dir) {
  $r2.exists = $true
  $r2.top = @(Get-ChildItem -LiteralPath $paths.r2dir -Force | ForEach-Object { $_.Name })
  $checksDir = Join-Path $paths.r2dir 'checks'
  if (Test-Path -LiteralPath $checksDir) { $r2.checks = @(Get-ChildItem -LiteralPath $checksDir -Filter '*.json' -File | ForEach-Object { $_.Name }) }
}
$out.r2 = $r2
$r3 = [ordered]@{ exists = $false; entrySha256 = $null; entryBytes = $null }
if (Test-Path -LiteralPath $paths.r3dir) {
  $r3.exists = $true
  $e = Join-Path $paths.r3dir 'entry/Run-IsolatedHostCase.ps1'
  if (Test-Path -LiteralPath $e) { $r3.entrySha256 = (Get-FileHash -LiteralPath $e -Algorithm SHA256).Hash.ToLower(); $r3.entryBytes = (Get-Item -LiteralPath $e).Length }
}
$out.r3 = $r3
$dir = Join-Path $root 'checks'
New-Item -ItemType Directory -Force -Path $dir, (Join-Path $root 'scripts'), (Join-Path $root 'entry'), (Join-Path $root 'probes'), (Join-Path $root 'runs'), (Join-Path $root 'ops') | Out-Null
$json = $out | ConvertTo-Json -Depth 8
[IO.File]::WriteAllText((Join-Path $dir 'ENV-SNAPSHOT.json'), $json, [Text.UTF8Encoding]::new($false))
Write-Output $json
