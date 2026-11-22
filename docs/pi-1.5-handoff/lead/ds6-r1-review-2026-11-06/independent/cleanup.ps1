$ErrorActionPreference = 'Stop'
$reviewRoot = Split-Path -Parent $PSCommandPath
$recordPath = Join-Path $reviewRoot 'MAIN-AND-PATCH-CHECK.json'
$record = Get-Content -LiteralPath $recordPath -Raw -Encoding UTF8 | ConvertFrom-Json
$ownedTarget = [IO.Path]::GetFullPath([string]$record.ownedTaskRoot)
$workspacePath = [IO.Path]::GetFullPath('D:\PiAndroidTemp\workspaces\')
if (-not $ownedTarget.StartsWith($workspacePath, [StringComparison]::OrdinalIgnoreCase)) { throw 'outside workspace' }
if ((Split-Path -Leaf $ownedTarget) -notmatch '^leader-ds6-template-check-[0-9a-f]{32}$') { throw 'unexpected owned leaf' }
$proofFiles = @('INDEPENDENT-REVIEW.json', 'MAIN-AND-PATCH-CHECK.json', 'collect-preflight.py', 'collect-preflight.patch', 'review.py', 'test-main.py')
$proofs = @($proofFiles | ForEach-Object { $p = Join-Path $reviewRoot $_; [ordered]@{path=$p; sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()} })
$items = @(Get-ChildItem -LiteralPath $ownedTarget -Recurse -File)
$logicalBytes = ($items | Measure-Object -Property Length -Sum).Sum
Remove-Item -LiteralPath $ownedTarget -Recurse -Force
$absent = -not (Test-Path -LiteralPath $ownedTarget)
if (-not $absent) { throw 'cleanup absence reread failed' }
$cleanup = [ordered]@{ classification='FACT: exact owned offline-template-check root deleted natively'; path=$ownedTarget; fileCount=$items.Count; logicalBytes=$logicalBytes; absenceReread=$absent; durableProofs=$proofs; otherTaskPathsTouched=$false }
$cleanup | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $reviewRoot 'CLEANUP.json') -Encoding UTF8
$cleanup | ConvertTo-Json -Depth 8
