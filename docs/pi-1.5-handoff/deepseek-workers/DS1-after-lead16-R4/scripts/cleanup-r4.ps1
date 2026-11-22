# DS1-R4: bounded cleanup of the worker's own D task root AFTER the delivery is durable and sealed.
# Only D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3 is deleted; the shared TEMP area, other workers'
# directories, F: fixed inputs/sealed evidence and the dispatch package are not touched.
param(
  [string]$Target = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3',
  [string]$Delivery = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4'
)
$ErrorActionPreference = 'Stop'
$started = (Get-Date).ToString('o')
$resolved = (Resolve-Path -LiteralPath $Target).Path
$workspaceRoot = (Resolve-Path -LiteralPath 'D:/PiAndroidTemp/workspaces').Path
$rec = [ordered]@{
  startedAt = $started; target = $resolved; workspaceRoot = $workspaceRoot
  entry = 'D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\Run-DS1.cmd'
  script = $PSCommandPath; delivery = $Delivery
  env = [ordered]@{ TEMP = $env:TEMP; TMP = $env:TMP; TMPDIR = $env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT = $env:PI_ANDROID_WORKSPACE_ROOT }
}
# safety: the resolved absolute path must be exactly the one unique task root under the workspace root
if ($resolved -ne 'D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3') { throw ('refusing: unexpected target ' + $resolved) }
if (-not $resolved.StartsWith($workspaceRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw ('refusing: target outside PI_ANDROID_WORKSPACE_ROOT: ' + $resolved) }
if (-not (Test-Path -LiteralPath (Join-Path $Delivery 'SHA256.json'))) { throw 'refusing: delivery manifest not present (archive not durable)' }
$rec.safety = [ordered]@{ exactTarget = $true; underWorkspaceRoot = $true; deliveryManifestPresent = $true }
$driveBefore = Get-PSDrive D
$rec.before = [ordered]@{ freeBytes = $driveBefore.Free; usedBytes = $driveBefore.Used; files = @(Get-ChildItem -LiteralPath $resolved -Recurse -File -ErrorAction SilentlyContinue).Count; dirs = @(Get-ChildItem -LiteralPath $resolved -Recurse -Directory -ErrorAction SilentlyContinue).Count }
$sizeBytes = [int64]0
foreach ($f in Get-ChildItem -LiteralPath $resolved -Recurse -File -ErrorAction SilentlyContinue) { $sizeBytes += [int64]$f.Length }
$rec.before['logicalBytes'] = $sizeBytes
# copy this cleanup script and the current seal script into the delivery so the cleanup+reseal is reproducible
Copy-Item -LiteralPath $PSCommandPath -Destination (Join-Path $Delivery 'scripts/cleanup-r4.ps1') -Force
Copy-Item -LiteralPath (Join-Path $Target 'scripts/seal-delivery-r4.ps1') -Destination (Join-Path $Delivery 'scripts/seal-delivery-r4.ps1') -Force
foreach ($extra in @('PLAN.md', 'ledger.tsv')) {
  $p = Join-Path $Target $extra
  if (Test-Path -LiteralPath $p) {
    $destName = if ($extra -eq 'ledger.tsv') { 'LEDGER.tsv' } else { 'PLAN.md' }
    Copy-Item -LiteralPath $p -Destination (Join-Path $Delivery $destName) -Force
  }
}
$errors = @()
try { Remove-Item -LiteralPath $resolved -Recurse -Force -ErrorAction Stop } catch {
  $errors += $_.Exception.Message
  Start-Sleep -Seconds 1
  try { Remove-Item -LiteralPath $resolved -Recurse -Force -ErrorAction Stop } catch { $errors += $_.Exception.Message }
}
$gone = -not (Test-Path -LiteralPath $resolved)
$driveAfter = Get-PSDrive D
$rec.finishedAt = (Get-Date).ToString('o')
$rec.delete = [ordered]@{
  errors = $errors; attempts = (1 + $errors.Count); gone = $gone
  targetAbsentReadback = (-not (Test-Path -LiteralPath $resolved))
  after = [ordered]@{ freeBytes = $driveAfter.Free; usedBytes = $driveAfter.Used; freeDeltaBytes = ($driveAfter.Free - $driveBefore.Free) }
  note = 'free-space delta is NOT attributed to this deletion: other workers write the same volume; the logical size is recorded separately and the directory-absent readback is the acceptance check'
}
$rec.notTouched = @(
  'D:\PiAndroidTemp\temp (shared TEMP; other workers may own entries)',
  'D:\PiAndroidTemp\workspaces\* (other task roots)',
  'F: fixed source / SDK / sealed evidence',
  'D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2 (read-only dispatch package)',
  'F:\workspace\acl-recovery-DS1-20261106 (environment repair record kept)',
  'F: delivery directory (durable archive)'
)
$rec.ok = $gone -and ($errors.Count -eq 0)
$rec | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $Delivery 'checks/CLEANUP-R4.json') -Encoding utf8
Write-Output ('CLEANUP ok=' + $rec.ok + ' gone=' + $gone + ' files=' + $rec.before.files + ' dirs=' + $rec.before.dirs + ' logicalBytes=' + $sizeBytes + ' freeBefore=' + $driveBefore.Free + ' freeAfter=' + $driveAfter.Free + ' errors=' + $errors.Count)
if (-not $rec.ok) { exit 1 }
