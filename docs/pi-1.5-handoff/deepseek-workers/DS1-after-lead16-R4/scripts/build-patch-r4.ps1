# DS1-R4: build the narrow entry patch (R3 -> R4) and verify it byte-for-byte on a fresh R3 copy.
# Only the host-test entry tool script changes; no product source (`app/lib/**`) and no test assertions.
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
$r3 = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3/entry/Run-IsolatedHostCase.ps1'
$r4 = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$work = Join-Path $Root 'patch-r4'
$verify = Join-Path $Root 'patch-verify'
foreach ($d in @((Join-Path $work 'entry'), (Join-Path $verify 'entry'), (Join-Path $Root 'patches'))) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
Copy-Item -LiteralPath $r3 -Destination (Join-Path $work 'entry/Run-IsolatedHostCase.ps1') -Force
& git -C $work init --quiet 2>&1 | Out-Null
& git -C $work add 'entry/Run-IsolatedHostCase.ps1' 2>&1 | Out-Null
Copy-Item -LiteralPath $r4 -Destination (Join-Path $work 'entry/Run-IsolatedHostCase.ps1') -Force
$patchText = (& git -C $work -c core.autocrlf=false diff --no-color -- 'entry/Run-IsolatedHostCase.ps1' 2>&1) -join "`n"
if ([string]::IsNullOrWhiteSpace($patchText)) { throw 'empty patch' }
$patchFile = Join-Path $Root 'patches/entry-Run-IsolatedHostCase-R4.patch'
[IO.File]::WriteAllText($patchFile, $patchText + "`n", [Text.UTF8Encoding]::new($false))
$stat = (& git -C $work -c core.autocrlf=false diff --stat -- 'entry/Run-IsolatedHostCase.ps1' 2>&1) -join ' '
# fresh copy + git apply --check -> apply -> after-image hash
Copy-Item -LiteralPath $r3 -Destination (Join-Path $verify 'entry/Run-IsolatedHostCase.ps1') -Force
& git -C $verify init --quiet 2>&1 | Out-Null
$check = & git -C $verify -c core.autocrlf=false apply --check $patchFile 2>&1; $checkExit = $LASTEXITCODE
$apply = & git -C $verify -c core.autocrlf=false apply $patchFile 2>&1; $applyExit = $LASTEXITCODE
$afterPath = Join-Path $verify 'entry/Run-IsolatedHostCase.ps1'
$afterSha = (Get-FileHash -LiteralPath $afterPath -Algorithm SHA256).Hash.ToLower()
$expectedSha = (Get-FileHash -LiteralPath $r4 -Algorithm SHA256).Hash.ToLower()
$rec = [ordered]@{
  base = $r3; baseSha256 = (Get-FileHash -LiteralPath $r3 -Algorithm SHA256).Hash.ToLower(); baseBytes = (Get-Item -LiteralPath $r3).Length
  after = $r4; afterSha256 = $expectedSha; afterBytes = (Get-Item -LiteralPath $r4).Length
  patch = $patchFile; patchSha256 = (Get-FileHash -LiteralPath $patchFile -Algorithm SHA256).Hash.ToLower(); patchBytes = (Get-Item -LiteralPath $patchFile).Length
  diffstat = $stat
  checkExit = $checkExit; checkOutput = (($check | Out-String) -replace '\s+', ' ').Trim()
  applyExit = $applyExit; applyOutput = (($apply | Out-String) -replace '\s+', ' ').Trim()
  appliedSha256 = $afterSha; appliedMatchesAfterImage = ($afterSha -eq $expectedSha)
  scope = 'tool/test harness only: Run-IsolatedHostCase.ps1 host-test entry; no product source, no test assertion, no expected value changed'
  lineEndings = [ordered]@{ base = 'LF (measured: 0 CRLF)'; after = 'LF'; patch = 'LF' }
  productChanges = 'NONE'
}
$rec.ok = ($checkExit -eq 0) -and ($applyExit -eq 0) -and $rec.appliedMatchesAfterImage
$rec | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $Root 'checks/PATCH-VERIFY-R4.json') -Encoding utf8
Write-Output ('PATCH ok=' + $rec.ok + ' check=' + $checkExit + ' apply=' + $applyExit + ' after=' + $afterSha + ' bytes=' + $rec.patchBytes + ' ' + $stat)
if (-not $rec.ok) { exit 1 }
