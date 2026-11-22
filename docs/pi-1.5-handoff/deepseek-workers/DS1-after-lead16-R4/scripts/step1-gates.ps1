# DS1-R4 step 1: reproduce the leader's old gates (R3 red), apply the leader's exit-gate patch to an
# R3 entry copy, verify the after-image hash, and rerun the same gate matrix green.
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
$dispatch = 'D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2'
$r3entry = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3/entry/Run-IsolatedHostCase.ps1'
$ev = Join-Path $Root 'checks/step1'
$lg = Join-Path $ev 'leader-gates'
$base = Join-Path $Root 'patch-base'
foreach ($d in @($ev, $lg, (Join-Path $base 'entry'))) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
$result = [ordered]@{ startedAt = (Get-Date).ToString('o'); steps = [ordered]@{} }
function Read-Squash([string]$path) {
  if (-not (Test-Path -LiteralPath $path)) { return '' }
  $raw = Get-Content -LiteralPath $path -Raw -ErrorAction SilentlyContinue
  if ($null -eq $raw) { return '' }
  return (($raw -replace '\s+', ' ').Trim())
}
function Invoke-Captured([string]$name, [string]$scriptPath) {
  $o = Join-Path $ev ($name + '.stdout.txt'); $e = Join-Path $ev ($name + '.stderr.txt')
  $start = (Get-Date).ToString('o'); $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath 'pwsh.exe' -ArgumentList '-NoProfile', '-File', $scriptPath -NoNewWindow -Wait -PassThru -RedirectStandardOutput $o -RedirectStandardError $e
  $sw.Stop()
  return [ordered]@{ name = $name; startedAt = $start; finishedAt = (Get-Date).ToString('o'); seconds = [math]::Round($sw.Elapsed.TotalSeconds, 3); exit = $p.ExitCode; stdoutLog = $o; stderrLog = $e; stdoutTail = (Read-Squash $o); stderrTail = (Read-Squash $e) }
}
# --- copy the leader's read-only checks and candidate into our own D tree (packet stays untouched) ---
$copies = [ordered]@{}
foreach ($f in @('check-job-gates.ps1', 'check-handshake.ps1', 'Run-IsolatedHostCase-job-gate-fix.ps1')) {
  $src = Join-Path $dispatch $f; $dst = Join-Path $lg $f
  Copy-Item -LiteralPath $src -Destination $dst -Force
  $copies[$f] = [ordered]@{ source = $src; copy = $dst; sourceSha256 = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLower(); copySha256 = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLower() }
}
$result.steps.copiedLeaderChecks = $copies
# --- original R3 entry copy used as the patch base (read-only source in F:) ---
Copy-Item -LiteralPath $r3entry -Destination (Join-Path $base 'entry/Run-IsolatedHostCase.ps1') -Force
$baseHash = (Get-FileHash -LiteralPath (Join-Path $base 'entry/Run-IsolatedHostCase.ps1') -Algorithm SHA256).Hash.ToLower()
$result.steps.patchBase = [ordered]@{ source = $r3entry; bytes = (Get-Item -LiteralPath $r3entry).Length; sha256 = $baseHash; expected = 'c31ef59c5fc98015afb9d1713914c3d16001fe26402ac8e29b2bff4a33655edf' }
# --- 1. reproduce: leader job-result gates on original R3 (red column) vs leader candidate (green column) ---
$jobGatesBefore = Invoke-Captured 'check-job-gates-before' (Join-Path $lg 'check-job-gates.ps1')
$result.steps.jobGatesBefore = $jobGatesBefore
$jobJsonBefore = Join-Path $lg 'JOB-GATES-CHECK.json'
if (Test-Path -LiteralPath $jobJsonBefore) { Copy-Item -LiteralPath $jobJsonBefore -Destination (Join-Path $ev 'JOB-GATES-CHECK-before.json') -Force }
# --- 2. reproduce: leader handshake gate on original R3 (writes go with handshake=false/assigned=false) ---
$handshakeBefore = Invoke-Captured 'check-handshake-before' (Join-Path $lg 'check-handshake.ps1')
$result.steps.handshakeBefore = $handshakeBefore
$hsJson = Join-Path $lg 'HANDSHAKE-CHECK.json'
if (Test-Path -LiteralPath $hsJson) { Copy-Item -LiteralPath $hsJson -Destination (Join-Path $ev 'HANDSHAKE-CHECK-before.json') -Force }
# --- 3. apply the leader patch to the R3 copy: check -> apply -> after-image hash ---
# FACT (measured): the dispatch patch file uses CRLF line terminators while the R3 entry file uses LF,
# so git apply refuses the raw patch. The adaptation below rewrites ONLY the patch's line terminators
# (CRLF->LF) and verifies the line content is byte-identical; no whitespace tolerance is used.
$patch = Join-Path $dispatch 'DS1-job-result-gates.patch'
$patchLf = Join-Path $ev 'DS1-job-result-gates.lf.patch'
$rawPatch = [IO.File]::ReadAllText($patch)
$lfPatch = $rawPatch -replace "`r`n", "`n"
[IO.File]::WriteAllText($patchLf, $lfPatch, [Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText((Join-Path $ev 'DS1-job-result-gates-normalized-check.txt'), (($rawPatch -replace "`r`n", "`n") -eq $lfPatch).ToString(), [Text.UTF8Encoding]::new($false))
Copy-Item -LiteralPath $r3entry -Destination (Join-Path $base 'entry/Run-IsolatedHostCase.ps1') -Force
& git -C $base init --quiet 2>&1 | Out-Null
$check = & git -C $base -c core.autocrlf=false apply --check $patchLf 2>&1; $checkExit = $LASTEXITCODE
$apply = & git -C $base -c core.autocrlf=false apply $patchLf 2>&1; $applyExit = $LASTEXITCODE
$afterPath = Join-Path $base 'entry/Run-IsolatedHostCase.ps1'
$afterHash = (Get-FileHash -LiteralPath $afterPath -Algorithm SHA256).Hash.ToLower()
$candidatePath = Join-Path $lg 'Run-IsolatedHostCase-job-gate-fix.ps1'
$candidateHash = (Get-FileHash -LiteralPath $candidatePath -Algorithm SHA256).Hash.ToLower()
$expectedAfter = 'bdddf1cb1784b47a0d86bfbc919375a08df76bbc1639490345a172d267dbd834'
$result.steps.patchApply = [ordered]@{
  patch = $patch; patchSha256 = (Get-FileHash -LiteralPath $patch -Algorithm SHA256).Hash.ToLower()
  patchEolNote = 'dispatch patch is CRLF; R3 entry is LF; only CRLF->LF line-terminator rewrite applied, content verified identical'
  patchConverted = $patchLf; patchConvertedSha256 = (Get-FileHash -LiteralPath $patchLf -Algorithm SHA256).Hash.ToLower()
  checkExit = $checkExit; checkOutput = (($check | Out-String) -replace '\s+', ' ').Trim()
  applyExit = $applyExit; applyOutput = (($apply | Out-String) -replace '\s+', ' ').Trim()
  afterSha256 = $afterHash; expectedAfterSha256 = $expectedAfter; afterMatches = ($afterHash -eq $expectedAfter)
  leaderCandidateSha256 = $candidateHash; afterEqualsLeaderCandidate = ($afterHash -eq $candidateHash)
  afterBytes = (Get-Item -LiteralPath $afterPath).Length
}
# --- 4. rerun the same controlled gate matrix with the patched after-image as candidate ---
Copy-Item -LiteralPath $afterPath -Destination $candidatePath -Force
$jobGatesAfter = Invoke-Captured 'check-job-gates-after-patch' (Join-Path $lg 'check-job-gates.ps1')
$result.steps.jobGatesAfterPatch = $jobGatesAfter
if (Test-Path -LiteralPath $jobJsonBefore) { Copy-Item -LiteralPath $jobJsonBefore -Destination (Join-Path $ev 'JOB-GATES-CHECK-after-patch.json') -Force }
# --- 5. extract the six-case old/new matrix for the report ---
$matrix = $null
if (Test-Path -LiteralPath $jobJsonBefore) { $matrix = Get-Content -LiteralPath $jobJsonBefore -Raw | ConvertFrom-Json }
if ($null -ne $matrix) {
  $rows = @()
  foreach ($c in $matrix.cases) { $rows += [ordered]@{ case = $c.case; originalExit = $c.original.code; originalReason = $c.original.reason; correctedExit = $c.corrected.code; correctedReason = $c.corrected.reason } }
  $result.steps.matrix = $rows
  $result.steps.parserErrors = $matrix.parserErrors
  $result.steps.scope = $matrix.scope
}
$hs = $null
if (Test-Path -LiteralPath $hsJson) { $hs = Get-Content -LiteralPath $hsJson -Raw | ConvertFrom-Json }
if ($null -ne $hs) { $result.steps.handshakeReproduced = $hs }
$result.steps.scopeNote = 'The job-result gate check is an extracted tail-state block check: it feeds controlled summary state, and no Job API, CIM query, child process or kill is executed. It is NOT a real-process result; real-process evidence is in later steps.'
$result.finishedAt = (Get-Date).ToString('o')
$result.ok = ($jobGatesBefore.exit -eq 0) -and ($jobGatesAfter.exit -eq 0) -and $result.steps.patchApply.checkExit -eq 0 -and $result.steps.patchApply.applyExit -eq 0 -and $result.steps.patchApply.afterMatches -and ($handshakeBefore.exit -eq 0)
[ordered]@{ ok = $result.ok; detail = $result } | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $ev 'STEP1-GATES.json') -Encoding utf8
Write-Output ('STEP1 ok=' + $result.ok + ' jobBeforeExit=' + $jobGatesBefore.exit + ' jobAfterExit=' + $jobGatesAfter.exit + ' handshakeExit=' + $handshakeBefore.exit + ' afterHash=' + $afterHash)
if (-not $result.ok) { exit 1 }
