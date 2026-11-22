# DS1 close-out packaging: seal the small read-only identity-verification note.
# It does not touch the original DS1-after-lead16-R4 package.
$ErrorActionPreference = 'Stop'
$pkg = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4-CLOSEOUT-20261106'
$src = 'D:/PiAndroidTemp/temp'
$r4 = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4'
function Sha([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() }
New-Item -ItemType Directory -Force -Path (Join-Path $pkg 'scripts') | Out-Null
Copy-Item -LiteralPath (Join-Path $src 'ds1-closeout-verify-result.json') -Destination (Join-Path $pkg 'IDENTITY-VERIFY.json') -Force
Copy-Item -LiteralPath (Join-Path $src 'ds1-closeout-verify.ps1') -Destination (Join-Path $pkg 'scripts/verify-identities.ps1') -Force
Copy-Item -LiteralPath $PSCommandPath -Destination (Join-Path $pkg 'scripts/build-closeout.ps1') -Force
# safety: original R4 must still be the sealed identity (no modification/re-seal by DS1)
$r4Sha = Sha (Join-Path $r4 'SHA256.json')
if ($r4Sha -ne '57ccbe4de37a279f2736e53f6a47e6f237396b3fe4cd99ea4fa3d0eea42c4906') { throw 'original R4 manifest changed; refusing to write close-out' }
if (@(Get-ChildItem -LiteralPath $r4 -Recurse -File).Count -ne 773) { throw 'original R4 disk file count changed; refusing' }
$files = @('README.md', 'IDENTITY-VERIFY.json', 'scripts/verify-identities.ps1', 'scripts/build-closeout.ps1')
$man = [ordered]@{
  generatedAt = (Get-Date).ToString('o')
  scope = 'DS1 read-only close-out record for receipt pi-1.5-ds1-r4-receipt-20261106; not a re-seal of the original DS1-after-lead16-R4'
  originalR4 = [ordered]@{ manifestSha256 = $r4Sha; listed = 770; actual = 773; note = 'unchanged by this close-out; re-read after all verification work' }
  excludes = @(
    [ordered]@{ path = 'SHA256.json'; why = 'manifest cannot include itself; its hash is in SEAL-VERIFY.json' },
    [ordered]@{ path = 'SEAL-VERIFY.json'; why = 'written after the manifest; records sha256(SHA256.json) and two independent reads' }
  )
  fileCount = $files.Count
  files = [ordered]@{}
}
$total = [int64]0
foreach ($f in $files) { $full = Join-Path $pkg $f; $man.files[$f] = Sha $full; $total += (Get-Item -LiteralPath $full).Length }
$man.totalBytes = $total
$man | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $pkg 'SHA256.json') -Encoding utf8
$a = [IO.File]::ReadAllBytes((Join-Path $pkg 'SHA256.json')); $shaA = [BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($a)).Replace('-', '').ToLower()
Start-Sleep -Milliseconds 150
$b = [IO.File]::ReadAllBytes((Join-Path $pkg 'SHA256.json')); $shaB = [BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($b)).Replace('-', '').ToLower()
$bad = @()
$parsed = [Text.Encoding]::UTF8.GetString($a) | ConvertFrom-Json
foreach ($p in $parsed.files.PSObject.Properties) { $full = Join-Path $pkg $p.Name; if (-not (Test-Path -LiteralPath $full) -or (Sha $full) -ne $p.Value) { $bad += $p.Name } }
$seal = [ordered]@{
  generatedAt = (Get-Date).ToString('o'); manifest = 'SHA256.json'; manifestBytes = $a.Length
  manifestSha256FirstRead = $shaA; manifestSha256SecondRead = $shaB; readsMatch = ($shaA -eq $shaB)
  fileCount = $parsed.fileCount; totalBytes = $parsed.totalBytes; verifiedFiles = @($parsed.files.PSObject.Properties).Count
  excluded = $parsed.excludes; mismatches = @($bad); ok = (($shaA -eq $shaB) -and (@($bad).Count -eq 0) -and ($parsed.fileCount -eq $files.Count))
  note = 'original DS1-after-lead16-R4 remains sealed and untouched; this manifest covers only this close-out note'
}
$seal | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $pkg 'SEAL-VERIFY.json') -Encoding utf8
Write-Output ('CLOSEOUT-SEAL ok=' + $seal.ok + ' files=' + $seal.fileCount + ' bytes=' + $seal.totalBytes + ' manifestSha=' + $shaA + ' readsMatch=' + $seal.readsMatch + ' mismatches=' + @($bad).Count)
if (-not $seal.ok) { exit 1 }
