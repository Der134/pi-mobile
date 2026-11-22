# DS1 close-out (receipt pi-1.5-ds1-r4-receipt-20261106): read-only identity verification.
# Verifies IDENTITIES/FIXES/ADDED-FILES/INPUT-VERIFY/ACL-NOTE against the actual bytes; applies the five
# leader patches ONLY to copies inside a fresh unique D workspace root, then removes that root.
# It never modifies or re-seals the original DS1-after-lead16-R4 delivery.
$ErrorActionPreference = 'Stop'
$R4 = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4'
$PKG = 'D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106'
$DSR = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS-R-02'
$ACL = 'F:/workspace/acl-recovery-DS1-20261106'
$nonce = 'DS1-closeout-' + (Get-Date).ToString('yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$TR = Join-Path 'D:/PiAndroidTemp/workspaces' $nonce
$outPath = 'D:/PiAndroidTemp/temp/ds1-closeout-verify-result.json'
function Sha([string]$p) { if (-not (Test-Path -LiteralPath $p)) { return $null }; (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() }
function Read-J([string]$p) { $raw = Get-Content -LiteralPath $p -Raw; return ($raw | ConvertFrom-Json) }
function Read-Squash([string]$p) { if (-not (Test-Path -LiteralPath $p)) { return '' }; $raw = Get-Content -LiteralPath $p -Raw -ErrorAction SilentlyContinue; if ($null -eq $raw) { return '' }; return (($raw -replace '\s+', ' ').Trim()) }
function Get-RelFiles([string]$base) {
  $out = @()
  foreach ($f in Get-ChildItem -LiteralPath $base -Recurse -File) {
    $out += [ordered]@{ rel = $f.FullName.Substring($base.Length + 1).Replace('\', '/'); full = $f.FullName; bytes = $f.Length }
  }
  return @($out | Sort-Object { $_.rel })
}
$res = [ordered]@{
  worker = 'DS1'; notice = 'pi-1.5-ds1-r4-receipt-20261106'; startedAt = (Get-Date).ToString('o')
  scope = 'FACT identity verification only: original R4 bytes, leader after-image bytes, five patches, added residual script, DS-R-02 manifest, ACL note files. No re-seal/modification of the original R4, no heavy suite, no device/model/ACL action.'
  checks = [ordered]@{}; failures = @()
}
function Fail([string]$m) { $res.failures += $m }
# ---------- 1. original DS1-after-lead16-R4 unchanged (manifest + full rehash) ----------
$man = Read-J (Join-Path $R4 'SHA256.json')
$props = @($man.files.PSObject.Properties)
$r4ManifestSha = Sha (Join-Path $R4 'SHA256.json')
$expDelivVerify = '555faa2df629417c7399d99afe55a65fea97cf336bbce6574cd57ec2ea0c1569'
$expSealVerify = '40724ceda60eb06e790eea64bd0e5bf1f015d28853eff15f3d75600945234ca2'
$r4chk = [ordered]@{
  manifestSha256 = $r4ManifestSha; expectedManifestSha256 = '57ccbe4de37a279f2736e53f6a47e6f237396b3fe4cd99ea4fa3d0eea42c4906'
  manifestBytes = (Get-Item -LiteralPath (Join-Path $R4 'SHA256.json')).Length
  listed = $props.Count; fileCountField = $man.fileCount; totalBytesField = $man.totalBytes
  diskFiles = @(Get-ChildItem -LiteralPath $R4 -Recurse -File).Count
  exclusionSha256json = $r4ManifestSha; exclusionDeliveryVerify = Sha (Join-Path $R4 'checks/DELIVERY-VERIFY.json'); exclusionSealVerify = Sha (Join-Path $R4 'checks/SEAL-VERIFY-FINAL.json')
  expectedDeliveryVerify = $expDelivVerify; expectedSealVerify = $expSealVerify
  expectedListed = 770; expectedDisk = 773; expectedBytes = 1209618
}
$mism = @(); $total = [int64]0; $missing = @()
$r4files = Get-RelFiles $R4
foreach ($p in $props) {
  $full = Join-Path $R4 $p.Name
  if (-not (Test-Path -LiteralPath $full)) { $missing += $p.Name; continue }
  $total += (Get-Item -LiteralPath $full).Length
  if ((Sha $full) -ne $p.Value) { $mism += $p.Name }
}
$r4chk.rehash = [ordered]@{ listed = $props.Count; missing = @($missing); mismatches = @($mism); recomputedBytes = $total }
$r4chk.entrySha256 = Sha (Join-Path $R4 'entry/Run-IsolatedHostCase.ps1'); $r4chk.expectedEntrySha256 = 'adc4dab1e41fe66ca7a1a1bfdf40a1d74342dd46698a9d76e4dd2cb9836a4029'
$r4chk.scriptBeforeSha256 = [ordered]@{
  'scripts/run-gates-fault-r4.ps1' = Sha (Join-Path $R4 'scripts/run-gates-fault-r4.ps1')
  'scripts/run-kill-on-close-r4.ps1' = Sha (Join-Path $R4 'scripts/run-kill-on-close-r4.ps1')
  'scripts/run-gates-real-r4.ps1' = Sha (Join-Path $R4 'scripts/run-gates-real-r4.ps1')
  'scripts/debug-flags.ps1' = Sha (Join-Path $R4 'scripts/debug-flags.ps1')
}
$expBefore = [ordered]@{
  'scripts/run-gates-fault-r4.ps1' = '1a934a8ed0dd4d3fa7df8c4bce35e68c796c3792057b729de85d58812a384255'
  'scripts/run-kill-on-close-r4.ps1' = 'e06f22e221e12e2d88fed99d65c2fe2ef82b66bb6c28957e51e173108e818fea'
  'scripts/run-gates-real-r4.ps1' = 'c69d3ee1fef6090849cf4d2aec59c49e10bfba2074a78184607d13dece7b5095'
  'scripts/debug-flags.ps1' = 'c9c22b9c048948eb129fced3e20351abcedceff9e2783c5dd3d42c570c07b004'
}
$r4chk.scriptBeforeMatches = [ordered]@{}
foreach ($k in $expBefore.Keys) { $r4chk.scriptBeforeMatches[$k] = ($r4chk.scriptBeforeSha256[$k] -eq $expBefore[$k]) }
$r4chk.ok = ($r4ManifestSha -eq $r4chk.expectedManifestSha256) -and ($props.Count -eq 770) -and ([int]$man.fileCount -eq 770) -and ([int64]$man.totalBytes -eq 1209618) -and ($r4chk.diskFiles -eq 773) -and (@($mism).Count -eq 0) -and (@($missing).Count -eq 0) -and ($r4chk.exclusionDeliveryVerify -eq $expDelivVerify) -and ($r4chk.exclusionSealVerify -eq $expSealVerify) -and ($r4chk.entrySha256 -eq $r4chk.expectedEntrySha256) -and (@($r4chk.scriptBeforeMatches.Values | Where-Object { -not $_ }).Count -eq 0)
$res.checks.originalR4 = $r4chk
if (-not $r4chk.ok) { Fail 'original R4 identity checks failed' }
# ---------- 2. leader after-image files in this receipt package ----------
$leader = [ordered]@{}
$expectAfter = [ordered]@{
  'files/entry/Run-IsolatedHostCase.ps1' = '7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80'
  'files/scripts/run-gates-fault-r4.ps1' = 'd46be506817de6d1c0c13f64e807f7689dc2cd1a44e3e9ec56a8195d3715d47b'
  'files/scripts/run-kill-on-close-r4.ps1' = 'b773a22ec6f62eb9cd2f7bd694783cbb3fc5c8e352f1f478118b601ab70559b8'
  'files/scripts/run-gates-real-r4.ps1' = '93a9c97e1faff90bd6c6725deb55b97f04f1b55f4fa6ae3a846515d7ba46d1e6'
  'files/scripts/debug-flags.ps1' = '4df7a20b2ed133a1521bda3ad7e6c4af9f67e10a9007014f65b9f12f98282415'
  'files/scripts/Get-DS1ResidualCandidates.ps1' = 'a5e113d5ae6e415e879715aee8c1768a1dfafa4482403947c41c92ba9b8a5cd3'
}
$leader.expected = $expectAfter
$leader.actual = [ordered]@{}
$leaderMatch = [ordered]@{}
foreach ($k in $expectAfter.Keys) { $leader.actual[$k] = Sha (Join-Path $PKG $k); $leaderMatch[$k] = ($leader.actual[$k] -eq $expectAfter[$k]) }
$pkgFiles = @(Get-RelFiles (Join-Path $PKG 'files'))
$expectRel = @('entry/Run-IsolatedHostCase.ps1', 'scripts/run-gates-fault-r4.ps1', 'scripts/run-kill-on-close-r4.ps1', 'scripts/run-gates-real-r4.ps1', 'scripts/debug-flags.ps1', 'scripts/Get-DS1ResidualCandidates.ps1')
$leader.filesDir = [ordered]@{ count = $pkgFiles.Count; expectedCount = 6; names = @($pkgFiles | ForEach-Object { $_.rel }); unexpected = @($pkgFiles | Where-Object { $expectRel -notcontains $_.rel } | ForEach-Object { $_.rel }); missing = @($expectRel | Where-Object { @($pkgFiles | ForEach-Object { $_.rel }) -notcontains $_ }) }
$leader.ok = (@($leaderMatch.Values | Where-Object { -not $_ }).Count -eq 0) -and (@($leader.filesDir.unexpected).Count -eq 0) -and (@($leader.filesDir.missing).Count -eq 0) -and ($pkgFiles.Count -eq 6)
$res.checks.leaderAfterImage = $leader
if (-not $leader.ok) { Fail 'leader after-image file identity checks failed' }
# ---------- 3. five leader patches: check -> apply only to copies -> after-image sha ----------
New-Item -ItemType Directory -Force -Path (Join-Path $TR 'entry'), (Join-Path $TR 'scripts'), (Join-Path $TR 'patches') | Out-Null
Copy-Item -LiteralPath (Join-Path $R4 'entry/Run-IsolatedHostCase.ps1') -Destination (Join-Path $TR 'entry/Run-IsolatedHostCase.ps1') -Force
foreach ($s in @('run-gates-fault-r4.ps1', 'run-kill-on-close-r4.ps1', 'run-gates-real-r4.ps1', 'debug-flags.ps1')) { Copy-Item -LiteralPath (Join-Path $R4 ('scripts/' + $s)) -Destination (Join-Path $TR ('scripts/' + $s)) -Force }
& git -C $TR init --quiet 2>&1 | Out-Null
$patchSpecs = @(
  [ordered]@{ target = 'entry/Run-IsolatedHostCase.ps1'; patch = 'fix-Run-IsolatedHostCase.patch'; after = '7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80' },
  [ordered]@{ target = 'scripts/run-gates-fault-r4.ps1'; patch = 'fix-run-gates-fault-r4.patch'; after = 'd46be506817de6d1c0c13f64e807f7689dc2cd1a44e3e9ec56a8195d3715d47b' },
  [ordered]@{ target = 'scripts/run-kill-on-close-r4.ps1'; patch = 'fix-run-kill-on-close-r4.patch'; after = 'b773a22ec6f62eb9cd2f7bd694783cbb3fc5c8e352f1f478118b601ab70559b8' },
  [ordered]@{ target = 'scripts/run-gates-real-r4.ps1'; patch = 'fix-run-gates-real-r4.patch'; after = '93a9c97e1faff90bd6c6725deb55b97f04f1b55f4fa6ae3a846515d7ba46d1e6' },
  [ordered]@{ target = 'scripts/debug-flags.ps1'; patch = 'fix-debug-flags.patch'; after = '4df7a20b2ed133a1521bda3ad7e6c4af9f67e10a9007014f65b9f12f98282415' }
)
$apps = @()
foreach ($ps in $patchSpecs) {
  $pp = Join-Path $PKG $ps.patch
  Copy-Item -LiteralPath $pp -Destination (Join-Path $TR ('patches/' + $ps.patch)) -Force
  $chkOut = & git -C $TR -c core.autocrlf=false apply --check $pp 2>&1; $chkExit = $LASTEXITCODE
  $appOut = & git -C $TR -c core.autocrlf=false apply $pp 2>&1; $appExit = $LASTEXITCODE
  $applied = Sha (Join-Path $TR $ps.target)
  $apps += [ordered]@{
    target = $ps.target; patch = $ps.patch; patchSha256 = (Sha $pp); patchBytes = (Get-Item -LiteralPath $pp).Length
    checkExit = $chkExit; checkOutput = (($chkOut | Out-String) -replace '\s+', ' ').Trim()
    applyExit = $appExit; applyOutput = (($appOut | Out-String) -replace '\s+', ' ').Trim()
    appliedSha256 = $applied; expectedAfterSha256 = $ps.after; match = ($applied -eq $ps.after)
  }
}
$res.checks.patchApplications = $apps
if (@($apps | Where-Object { $_.checkExit -ne 0 -or $_.applyExit -ne 0 -or -not $_.match }).Count -gt 0) { Fail 'patch check/apply/after-image identity failed' }
# ---------- 4. PART-B adaptation file ----------
$partB = [ordered]@{ file = 'adapted-partB.ps1'; sha256 = (Sha (Join-Path $PKG 'adapted-partB.ps1')); expected = '26c1cd4f0821e828050dad13ef7dfaa78b3ebbbe8e3e928364fec49806514de2'; sourceAfter = '93a9c97e1faff90bd6c6725deb55b97f04f1b55f4fa6ae3a846515d7ba46d1e6' }
$partB['match'] = ($partB.sha256 -eq $partB.expected)
$res.checks.partB = $partB
if (-not $partB.match) { Fail 'PART-B adapted file identity mismatch' }
# ---------- 5. DS-R-02 manifest identity (read-only) ----------
$dsrMan = Read-J (Join-Path $DSR 'SHA256.json'); $dsrProps = @($dsrMan.files.PSObject.Properties)
$dsrSha = Sha (Join-Path $DSR 'SHA256.json')
$dsrChk = [ordered]@{
  manifestSha256 = $dsrSha; expectedManifestSha256 = '019dce18b8f1a0a0660bf450f76cf208d9e5b1ebea17e2be9d1834ba3d542f81'
  listed = $dsrProps.Count; expectedListed = 44; totalBytes = $dsrMan.totalBytes; expectedBytes = 405180
  diskFiles = @(Get-ChildItem -LiteralPath $DSR -Recurse -File).Count; expectedDisk = 45
  exclusionSelf = $dsrSha
}
$dsrMism = @(); $dsrTotal = [int64]0; $dsrByteMism = @()
foreach ($p in $dsrProps) {
  $full = Join-Path $DSR $p.Name
  if (-not (Test-Path -LiteralPath $full)) { $dsrMism += ('missing:' + $p.Name); continue }
  $len = (Get-Item -LiteralPath $full).Length; $dsrTotal += $len
  $val = $p.Value
  if ($val -is [string]) { $want = $val.ToLower() } else { $want = ([string]$val.sha256).ToLower(); if ($null -ne $val.bytes -and [int64]$val.bytes -ne [int64]$len) { $dsrByteMism += $p.Name } }
  if ((Sha $full) -ne $want) { $dsrMism += $p.Name }
}
$dsrChk.rehashMismatches = @($dsrMism); $dsrChk.byteMismatches = @($dsrByteMism); $dsrChk.recomputedBytes = $dsrTotal
$dsrChk.manifestEntryFormat = 'per-file object {bytes, sha256} (lowercase sha256), unlike DS1-R4 plain hash strings'
$dsrChk.ok = ($dsrSha -eq $dsrChk.expectedManifestSha256) -and ($dsrProps.Count -eq 44) -and ([int64]$dsrMan.totalBytes -eq 405180) -and ($dsrChk.diskFiles -eq 45) -and (@($dsrMism).Count -eq 0) -and (@($dsrByteMism).Count -eq 0)
$res.checks.dsr02 = $dsrChk
if (-not $dsrChk.ok) { Fail 'DS-R-02 manifest identity failed' }
# ---------- 6. ACL note files (read-only; no permission action) ----------
$aclNote = Read-J (Join-Path $PKG 'ACL-NOTE.json')
$aclChk = [ordered]@{ source = $ACL; files = [ordered]@{}; aclWritesByThisCloseout = 0; classification = $aclNote.classification; decision = $aclNote.decision }
$aclOk = $true
foreach ($name in $aclNote.files.PSObject.Properties.Name) {
  $got = Sha (Join-Path $ACL $name)
  $want = $aclNote.files.$name
  $aclChk.files[$name] = [ordered]@{ sha256 = $got; expected = $want; match = ($got -eq $want) }
  if ($got -ne $want) { $aclOk = $false }
}
$aclChk.allMatch = $aclOk
$res.checks.aclNote = $aclChk
if (-not $aclOk) { Fail 'ACL note backup file identity mismatch' }
# ---------- 7. debug evidence path correction (sealed report not modified) ----------
$reportRaw = Get-Content -LiteralPath (Join-Path $R4 'REPORT.md') -Raw
$refs = [regex]::Matches($reportRaw, '[\w./-]*debug-flags[\w./-]*') | ForEach-Object { $_.Value } | Select-Object -Unique
$dbg = [ordered]@{
  reportReferences = @($refs)
  checksDebugFlagsExists = (Test-Path -LiteralPath (Join-Path $R4 'checks/debug-flags.stdout.txt'))
  correctPath = 'logs/ops/debug-flags.stdout.txt'
  correctPathExists = (Test-Path -LiteralPath (Join-Path $R4 'logs/ops/debug-flags.stdout.txt'))
  correctPathBytes = if (Test-Path -LiteralPath (Join-Path $R4 'logs/ops/debug-flags.stdout.txt')) { (Get-Item -LiteralPath (Join-Path $R4 'logs/ops/debug-flags.stdout.txt')).Length } else { $null }
  correctPathSha256 = Sha (Join-Path $R4 'logs/ops/debug-flags.stdout.txt')
  sealedReportModified = $false
  note = 'Correction recorded only in this close-out note and the DS1 reply; the original R4 package is sealed and was not edited or re-sealed.'
}
$res.checks.debugEvidencePath = $dbg
if (-not $dbg.correctPathExists) { Fail 'correct debug evidence path is missing in the original R4 delivery' }
# ---------- 8. original R4 still unchanged after all reads/patch work ----------
$afterSha = Sha (Join-Path $R4 'SHA256.json')
$afterDisk = @(Get-ChildItem -LiteralPath $R4 -Recurse -File).Count
$res.checks.unchangedAfterWork = [ordered]@{ manifestSha256 = $afterSha; equalsStart = ($afterSha -eq $r4ManifestSha); diskFiles = $afterDisk; diskFilesUnchanged = ($afterDisk -eq $r4chk.diskFiles) }
if ($afterSha -ne $r4ManifestSha -or $afterDisk -ne $r4chk.diskFiles) { Fail 'original R4 changed during this close-out verification' }
# ---------- 9. clean the temporary D workspace root (own, exact path) ----------
$freeBefore = (Get-PSDrive D).Free
$tempInfo = [ordered]@{ root = $TR; files = @(Get-ChildItem -LiteralPath $TR -Recurse -File).Count; logicalBytes = [int64]((Get-ChildItem -LiteralPath $TR -Recurse -File | Measure-Object -Property Length -Sum).Sum) }
Remove-Item -LiteralPath $TR -Recurse -Force
$tempInfo['existsAfter'] = Test-Path -LiteralPath $TR
$tempInfo['freeBefore'] = $freeBefore; $tempInfo['freeAfter'] = (Get-PSDrive D).Free
$tempInfo['freeDelta'] = ($tempInfo.freeAfter - $freeBefore)
$tempInfo['spaceAttribution'] = 'UNKNOWN: concurrent volume activity; not attributed to this task'
$res.checks.tempRoot = $tempInfo
if ($tempInfo.existsAfter) { Fail 'temporary D root was not removed' }
$res.finishedAt = (Get-Date).ToString('o')
$res.ok = ($res.failures.Count -eq 0)
$res | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $outPath -Encoding utf8
$res | ConvertTo-Json -Depth 12 -Compress
if (-not $res.ok) { exit 1 }

