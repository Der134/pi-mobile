# DS1-R4: prepare probe runners and gate-probe dart fixtures inside the extracted source copy,
# and rebuild the three machine-local local.properties omitted from the sealed ZIP.
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
$repo = Join-Path $Root 'repo'
$app = Join-Path $repo 'app'
$r2probes = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2/probes'
$r3probes = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3/probes'
$dst = Join-Path $Root 'probes'
New-Item -ItemType Directory -Force -Path $dst, (Join-Path $app 'test/host') | Out-Null
$manifest = [ordered]@{ dartProbes = [ordered]@{}; cmdProbes = [ordered]@{}; localProperties = [ordered]@{} }
function Copy-Probe([string]$src, [string]$dest) {
  Copy-Item -LiteralPath $src -Destination $dest -Force
  return [ordered]@{ source = $src; dest = $dest; sourceSha256 = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLower(); destSha256 = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLower(); bytes = (Get-Item -LiteralPath $dest).Length }
}
foreach ($f in @('r2_gate_fail_test.dart', 'r2_gate_duplicate_name_test.dart', 'r2_gate_missing_done_test.dart', 'r2_gate_hard_timeout_test.dart')) {
  $manifest.dartProbes[$f] = Copy-Probe (Join-Path $r2probes $f) (Join-Path $app ('test/host/' + $f))
}
foreach ($f in @('stub-events.cmd', 'stub-success-with-leak.cmd', 'stub-short-parent.cmd', 'leaf.ps1')) {
  $manifest.cmdProbes[$f] = Copy-Probe (Join-Path $r3probes $f) (Join-Path $dst $f)
}
$killStub = @'
@echo off
rem DS1-R4 probe: spawns a leaf that keeps writing its own log, then stays alive. Used only to
rem prove that force-killing the entry lets KILL_ON_JOB_CLOSE remove the whole job tree.
set "LEAFLOG=__LEAFLOG__"
start "ds1-kill-leaf" /min cmd /c pwsh -NoProfile -File "__PROBES__\leaf.ps1" -LogPath "%LEAFLOG%" -Seconds 300 -IntervalMs 100
ping -n 120 127.0.0.1 >nul
exit /b 0
'@
$killStubPath = Join-Path $dst 'probe-kill-on-close.cmd'
Set-Content -LiteralPath $killStubPath -Value $killStub -Encoding ascii
$manifest.cmdProbes['probe-kill-on-close.cmd'] = [ordered]@{ dest = $killStubPath; sha256 = (Get-FileHash -LiteralPath $killStubPath -Algorithm SHA256).Hash.ToLower(); bytes = (Get-Item -LiteralPath $killStubPath).Length; origin = 'created in DS1-R4 D tree' }
# The sealed ZIP omits exactly these three machine-local local.properties (FINAL16 CHANGED_FILES.json /
# handoff-source.py). Rebuild them from this machine's own SDK locations; no product logic.
$lpLines = "sdk.dir=D:\\Android\\Sdk`r`nflutter.sdk=F:\\flutter-sdk`r`n"
$lpPaths = @('app/android/local.properties', 'ondevice-android/template-compose/local.properties', 'ondevice-android/template-gradle/local.properties')
foreach ($rel in $lpPaths) {
  $full = Join-Path $repo $rel
  $parent = Split-Path -Parent $full
  if (-not (Test-Path -LiteralPath $parent)) {
    $manifest.localProperties[$rel] = [ordered]@{ path = $full; written = $false; reason = 'parent directory absent in extracted source' }
    continue
  }
  [IO.File]::WriteAllText($full, $lpLines, [Text.UTF8Encoding]::new($false))
  $manifest.localProperties[$rel] = [ordered]@{
    path = $full; written = $true; bytes = (Get-Item -LiteralPath $full).Length; sha256 = (Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash.ToLower()
    note = 'rebuilt machine-local build path file; was omitted from the sealed ZIP by isolation rule; contains only sdk.dir/flutter.sdk, no product logic'
  }
}
$manifest.testHostDir = Join-Path $app 'test/host'
$manifest.testHostFiles = @(Get-ChildItem -LiteralPath $manifest.testHostDir -File | ForEach-Object { $_.Name })
$outPath = Join-Path $Root 'checks/FIXTURES-R4.json'
[ordered]@{ fixtures = $manifest; env = [ordered]@{ TEMP = $env:TEMP; TMP = $env:TMP; TMPDIR = $env:TMPDIR } } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $outPath -Encoding utf8
Write-Output ('FIXTURES prepared: dart=' + $manifest.dartProbes.Count + ' cmd=' + $manifest.cmdProbes.Count + ' localPropertiesWritten=' + @($manifest.localProperties.Values | Where-Object { $_.written }).Count)
