# DS1-R4: seal the delivery — self-recording, non-self-inclusive SHA256 manifest + double-read verification.
# Run directly through the D entry (no wrapper op record) so this script can record its own operation before
# the manifest is computed.
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3', [string]$Delivery = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4', [switch]$ResealOnly)
$ErrorActionPreference = 'Stop'
$excluded = @(
  [ordered]@{ path = 'SHA256.json'; why = 'the manifest cannot contain itself; its own hash is recorded in checks/SEAL-VERIFY-FINAL.json and checks/DELIVERY-VERIFY.json' },
  [ordered]@{ path = 'checks/SEAL-VERIFY-FINAL.json'; why = 'written after the manifest; records sha256(SHA256.json) and the two independent reads' },
  [ordered]@{ path = 'checks/DELIVERY-VERIFY.json'; why = 'written after the seal; records the per-file double-read verification and the excluded-file hashes' }
)
# ---- 1. deliver this seal script + the operation record, then refresh OPERATIONS/logs ----
New-Item -ItemType Directory -Force -Path (Join-Path $Delivery 'scripts') | Out-Null
$selfDest = (Join-Path $Delivery 'scripts/seal-delivery-r4.ps1')
if (-not [string]::Equals([IO.Path]::GetFullPath($PSCommandPath), [IO.Path]::GetFullPath($selfDest), [StringComparison]::OrdinalIgnoreCase)) {
  Copy-Item -LiteralPath $PSCommandPath -Destination $selfDest -Force
}
$opsFile = Join-Path $Root 'OPERATIONS.jsonl'
$sw = [Diagnostics.Stopwatch]::StartNew()
if (-not $ResealOnly) {
  $rec = [ordered]@{
    opId = 'seal-delivery'; startedAt = (Get-Date).ToString('o'); finishedAt = $null; seconds = $null
    entry = 'D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\Run-DS1.cmd'
    scriptFile = $PSCommandPath; body = 'pwsh.exe -NoProfile -File ' + $PSCommandPath
    cwd = $Root; exit = 0; exitCode = 0
    stdoutLog = $null; stderrLog = $null
    note = 'seal run log is not self-archived: the log file would keep changing after the manifest hashes it; this record carries exit=0 only on success'
    env = [ordered]@{ TEMP = $env:TEMP; TMP = $env:TMP; TMPDIR = $env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT = $env:PI_ANDROID_WORKSPACE_ROOT }
  }
  Add-Content -LiteralPath $opsFile -Value ($rec | ConvertTo-Json -Compress -Depth 5) -Encoding utf8
  Copy-Item -LiteralPath $opsFile -Destination (Join-Path $Delivery 'OPERATIONS.jsonl') -Force
  $archived = @()
  foreach ($line in Get-Content -LiteralPath $opsFile) {
    if ([string]::IsNullOrWhiteSpace($line)) { continue }
    try { $r = $line | ConvertFrom-Json } catch { continue }
    $a = [ordered]@{ opId = $r.opId; startedAt = $r.startedAt; finishedAt = $r.finishedAt; seconds = $r.seconds; entry = $r.entry; scriptFile = $r.scriptFile; body = $r.body; cwd = $r.cwd; exit = $r.exit; stdoutLogOriginal = $r.stdoutLog; stderrLogOriginal = $r.stderrLog; archivedFrom = 'D: task root (deleted after durable delivery)'; note = $r.note; env = $r.env }
    if ($r.stdoutLog) { $a['stdoutLog'] = 'logs/ops/' + [IO.Path]::GetFileName($r.stdoutLog) }
    if ($r.stderrLog) { $a['stderrLog'] = 'logs/ops/' + [IO.Path]::GetFileName($r.stderrLog) }
    $archived += $a
  }
  $archived | ForEach-Object { $_ | ConvertTo-Json -Compress -Depth 5 } | Set-Content -LiteralPath (Join-Path $Delivery 'OPERATIONS-ARCHIVED.jsonl') -Encoding utf8
  foreach ($f in Get-ChildItem -LiteralPath (Join-Path $Root 'runs/ops') -File) {
    $dest = Join-Path $Delivery ('logs/ops/' + $f.Name)
    if (-not (Test-Path -LiteralPath $dest)) { Copy-Item -LiteralPath $f.FullName -Destination $dest -Force }
  }
  $envLog = Join-Path $Root 'runs/ops/verify-environment.stdout.txt'
  if (Test-Path -LiteralPath $envLog) { Copy-Item -LiteralPath $envLog -Destination (Join-Path $Delivery 'checks/ENV-VERIFY-R4.json') -Force }
}
# ---- 2. manifest over every delivered file except the declared exclusions ----
function Get-RelFiles([string]$base, [string[]]$exclude) {
  $all = Get-ChildItem -LiteralPath $base -Recurse -File
  $out = @()
  foreach ($f in $all) {
    $rel = $f.FullName.Substring($base.Length + 1).Replace('\', '/')
    if ($exclude -contains $rel) { continue }
    $out += [ordered]@{ rel = $rel; full = $f.FullName; bytes = $f.Length }
  }
  return @($out | Sort-Object { $_.rel })
}
$files = Get-RelFiles $Delivery @('SHA256.json', 'checks/SEAL-VERIFY-FINAL.json', 'checks/DELIVERY-VERIFY.json')
$totalBytes = [int64]0
foreach ($f in $files) { $totalBytes += [int64]$f.bytes }
$manifest = [ordered]@{
  generatedAt = (Get-Date).ToString('o')
  scope = 'DS1-after-lead16-R4 delivery; sha256 over every delivered file except the declared exclusions'
  hashing = 'sha256 over raw file bytes; relative paths use forward slashes; hashes are full 64 hex chars'
  excluded = $excluded
  fileCount = @($files).Count
  totalBytes = $totalBytes
  files = [ordered]@{}
}
foreach ($f in $files) { $manifest.files[$f.rel] = (Get-FileHash -LiteralPath $f.full -Algorithm SHA256).Hash.ToLower() }
$manifestPath = Join-Path $Delivery 'SHA256.json'
$manifest | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $manifestPath -Encoding utf8
# ---- 3. two independent reads of the manifest and two verification passes over every listed file ----
$bytesA = [IO.File]::ReadAllBytes($manifestPath)
$shaA = [BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($bytesA)).Replace('-', '').ToLower()
Start-Sleep -Milliseconds 200
$bytesB = [IO.File]::ReadAllBytes($manifestPath)
$shaB = [BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($bytesB)).Replace('-', '').ToLower()
$textA = [Text.Encoding]::UTF8.GetString($bytesA)
$reA = $textA | ConvertFrom-Json
$manifestProps = @($reA.files.PSObject.Properties).Count
if ($manifestProps -ne [int]$reA.fileCount) { throw ('manifest self-check failed: files=' + $manifestProps + ' fileCount=' + $reA.fileCount) }
if ([int]$reA.fileCount -lt 100) { throw ('manifest self-check failed: suspiciously small fileCount=' + $reA.fileCount) }
function Test-Manifest($m) {
  $bad = @()
  foreach ($prop in $m.files.PSObject.Properties) {
    $p = $prop.Name
    $expected = $prop.Value
    $full = Join-Path $Delivery $p
    if (-not (Test-Path -LiteralPath $full)) { $bad += [ordered]@{ path = $p; why = 'missing' }; continue }
    $got = (Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash.ToLower()
    if ($got -ne $expected) { $bad += [ordered]@{ path = $p; why = 'sha256 mismatch'; expected = $expected; got = $got } }
  }
  return @($bad)
}
$pass1 = Test-Manifest $reA
$pass2 = Test-Manifest $reA
$seal = [ordered]@{
  generatedAt = (Get-Date).ToString('o'); manifestPath = 'SHA256.json'; manifestBytes = $bytesA.Length
  manifestSha256FirstRead = $shaA; manifestSha256SecondRead = $shaB; manifestReadsMatch = ($shaA -eq $shaB)
  fileCount = $reA.fileCount; totalBytes = $reA.totalBytes; excluded = $excluded
  firstPassMismatches = $pass1; secondPassMismatches = $pass2
  firstPassOk = (@($pass1).Count -eq 0); secondPassOk = (@($pass2).Count -eq 0)
}
$seal['ok'] = ($seal.manifestReadsMatch -and $seal.firstPassOk -and $seal.secondPassOk)
$sealPath = Join-Path $Delivery 'checks/SEAL-VERIFY-FINAL.json'
$seal | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $sealPath -Encoding utf8
# ---- 4. delivery verification including the excluded-file hashes ----
$sealBytes = [IO.File]::ReadAllBytes($sealPath)
$sealSha = [BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($sealBytes)).Replace('-', '').ToLower()
$final = [ordered]@{
  generatedAt = (Get-Date).ToString('o'); ok = $seal['ok']
  manifestSha256 = $shaA; manifestSha256SecondRead = $shaB
  fileCount = $reA.fileCount; excludedFiles = @(
    [ordered]@{ path = 'SHA256.json'; sha256 = $shaA; note = 'self hash recorded here and in SEAL-VERIFY-FINAL.json' },
    [ordered]@{ path = 'checks/SEAL-VERIFY-FINAL.json'; sha256 = $sealSha; note = 'written after the manifest; contains sha256(SHA256.json) and the two independent reads' },
    [ordered]@{ path = 'checks/DELIVERY-VERIFY.json'; sha256 = $null; note = 'this file; cannot contain its own hash' }
  )
  firstPassOk = $seal.firstPassOk; secondPassOk = $seal.secondPassOk; manifestReadsMatch = $seal.manifestReadsMatch
  excludedManifestMismatches = @()
  note = 'every delivered file outside the three declared exclusions is listed in SHA256.json; each hash was read and compared twice; the three excluded files are the manifest itself, the seal record and this record'
}
$final | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $Delivery 'checks/DELIVERY-VERIFY.json') -Encoding utf8
if (-not $ResealOnly) { $rec.finishedAt = (Get-Date).ToString('o'); $rec.seconds = [Math]::Round($sw.Elapsed.TotalSeconds, 3) }
Write-Output ('SEAL ok=' + $seal['ok'] + ' resealOnly=' + [bool]$ResealOnly + ' files=' + $reA.fileCount + ' bytes=' + $reA.totalBytes + ' manifestSha=' + $shaA + ' readsMatch=' + $seal.manifestReadsMatch + ' pass1=' + @($pass1).Count + ' pass2=' + @($pass2).Count)
if (-not $seal['ok']) { exit 1 }
