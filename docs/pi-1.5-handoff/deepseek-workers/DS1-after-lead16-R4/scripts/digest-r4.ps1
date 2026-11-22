# DS1-R4: compact digest of every evidence JSON, used by the delivery manifests and the report.
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
function Read-J([string]$p) { if (-not (Test-Path -LiteralPath $p)) { return $null }; $raw = Get-Content -LiteralPath $p -Raw; if ([string]::IsNullOrWhiteSpace($raw)) { return $null }; try { return ($raw | ConvertFrom-Json) } catch { return $null } }
function Sha([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() }
$entry = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$digest = [ordered]@{ generatedAt = (Get-Date).ToString('o'); root = $Root }
$digest.entry = [ordered]@{ path = $entry; sha256 = (Sha $entry); bytes = (Get-Item -LiteralPath $entry).Length; lines = @(Get-Content -LiteralPath $entry).Count }
$pv = Read-J (Join-Path $Root 'checks/PATCH-VERIFY-R4.json')
$digest.patch = if ($pv) { [ordered]@{ patch = $pv.patch; sha256 = $pv.patchSha256; bytes = $pv.patchBytes; checkExit = $pv.checkExit; applyExit = $pv.applyExit; appliedSha256 = $pv.appliedSha256; appliedMatchesAfterImage = $pv.appliedMatchesAfterImage; diffstat = $pv.diffstat; baseSha256 = $pv.baseSha256; ok = $pv.ok } } else { $null }
$es = Read-J (Join-Path $Root 'checks/entry/ENTRY-STATIC-R4.json')
$digest.static = if ($es) { [ordered]@{ ok = $es.ok; parserErrors = $es.detail.parserErrors; leaderGateCheckExit = $es.detail.leaderGateCheckExit; hasGotoRunFallback = $es.detail.hasGotoRunFallback; uniqueNonceInPaths = $es.detail.uniqueNonceInPaths; matrix = $es.detail.matrix } } else { $null }
$s1 = Read-J (Join-Path $Root 'checks/step1/STEP1-GATES.json')
$digest.step1 = if ($s1) { [ordered]@{ ok = $s1.ok; patchCheckExit = $s1.detail.steps.patchApply.checkExit; patchApplyExit = $s1.detail.steps.patchApply.applyExit; afterMatches = $s1.detail.steps.patchApply.afterMatches; afterEqualsLeaderCandidate = $s1.detail.steps.patchApply.afterEqualsLeaderCandidate; jobGatesBeforeExit = $s1.detail.steps.jobGatesBefore.exit; jobGatesAfterExit = $s1.detail.steps.jobGatesAfterPatch.exit; handshakeBefore = $s1.detail.steps.handshakeReproduced; matrix = $s1.detail.steps.matrix; scope = $s1.detail.steps.scope } } else { $null }
$rg = Read-J (Join-Path $Root 'checks/RUN-GATES-REAL-R4.json')
$digest.realGates = if ($rg) { [ordered]@{ ok = $rg.ok; caseCount = @($rg.cases).Count; checkCount = @($rg.checks).Count; failures = $rg.failures; cases = @($rg.cases | ForEach-Object { [ordered]@{ id = $_.id; exit = $_.exit; expected = $_.expected; reason = $_.reason; cleanupVerified = $_.cleanupVerified; controlScope = $_.controlScope } }) } } else { $null }
$rf = Read-J (Join-Path $Root 'checks/RUN-GATES-FAULT-R4.json')
$digest.faultGates = if ($rf) { [ordered]@{ ok = $rf.ok; caseCount = @($rf.cases).Count; checkCount = @($rf.checks).Count; failures = $rf.failures; injectedFaultsUsed = $rf.injectedFaultsUsed; residualAfterCleanup = @($rf.residualOwnProcesses.afterCleanup).Count; cases = @($rf.cases | ForEach-Object { [ordered]@{ id = $_.id; exit = $_.exit; expected = $_.expected; injectedFault = $_.injectedFault; reason = $_.reason } }) } } else { $null }
$kc = Read-J (Join-Path $Root 'checks/KILL-ON-CLOSE-R4.json')
$digest.killOnClose = if ($kc) { $k = $kc.killOnClose; [ordered]@{ ok = $k.ok; entryPid = $k.entryPid; leafPid = $k.leaf.pid; leafCreation = $k.leaf.creation; leafAliveBeforeKill = $k.aliveBeforeKill; leafAliveAfterKill = $k.leafAliveAfter; leafDiedAfterSec = $k.leafDiedAfterSec; ticksBeforeKill = $k.ticksBeforeKill; noWritesAfterKill = $k.noWritesAfterKill; beforeKill = $k.leafLogBeforeKill; afterKill = $k.leafLogAfterKill; plus8s = $k.leafLogPlus8s; entryKill = $k.entryKill; wrapperExit = $k.wrapperExit; residualAfter = @($k.residual.afterCleanup).Count; kind = $k.kind; failures = $k.failures } } else { $null }
$rr = Read-J (Join-Path $Root 'checks/REAL-CASE-RUNS-R4.json')
$digest.realRuns = if ($rr) { [ordered]@{ ok = $rr.ok; nineFileSuite = $rr.nineFileSuite; productPerformance = $rr.productPerformance; runs = @($rr.runs | ForEach-Object { [ordered]@{ id = $_.id; exit = $_.exit; wallSeconds = $_.wallSeconds; caseName = $_.caseName; caseResult = $_.caseResult; caseDurationMs = $_.caseDurationMs; cleanupVerified = $_.cleanupVerified; controlScope = $_.controlScope; jobAssigned = $_.jobAssigned; killOnClose = $_.killOnClose; finalActive = $_.finalActive; rootExit = $_.rootExit; ownedCount = $_.ownedCount; stillAlive = $_.stillAlive } }) } } else { $null }
$oa = Read-J (Join-Path $Root 'checks/ORIGINAL-ASSERTIONS-R4.json')
$digest.originalAssertions = if ($oa) { [ordered]@{ ok = $oa.ok; zipMembers = $oa.zipMembers; zipMemberMismatches = @($oa.zipMemberMismatches).Count; appLibMembers = $oa.productSource.appLibMembers; productSourceIdentical = $oa.productSource.allIdentical; exactAssertions = $oa.exactAssertions; assetHashes = $oa.assetHashes; addedFiles = @($oa.addedFiles).Count; unexpectedAdded = $oa.unexpectedAdded } } else { $null }
$fx = Read-J (Join-Path $Root 'checks/FIXTURES-REAL-R4.json')
$digest.fixtures = if ($fx) { [ordered]@{ fixtures = $fx.fixtures; piVersion = $fx.piVersion; npmVersion = $fx.npmVersion; caseCount = $fx.caseCount; pristinePiFiles = $fx.pristinePiFiles; pristinePiBytes = $fx.pristinePiBytes } } else { $null }
$ex = Read-J (Join-Path $Root 'checks/EXTRACT-R4.json')
$digest.extract = if ($ex) { [ordered]@{ zip = $ex.zip; sha256 = $ex.sha256; bytes = $ex.bytes; members = $ex.members; extractedFiles = $ex.extractedFiles; extractedBytes = $ex.extractedBytes; engineManifest = $ex.engineManifest; testFilePresent = $ex.testFilePresent } } else { $null }
$envs = Read-J (Join-Path $Root 'checks/ENV-SNAPSHOT.json')
$digest.env = if ($envs) { [ordered]@{ when = $envs.when; temp = $envs.env.TEMP; workspaceRoot = $envs.env.PI_ANDROID_WORKSPACE_ROOT; drive = $envs.drive; versions = $envs.versions; repos = $envs.repos; outputDirExistedAtStart = $envs.paths.outputDir.exists } } else { $null }
$opsFile = Join-Path $Root 'OPERATIONS.jsonl'
$digest.operations = [ordered]@{ file = $opsFile; lineCount = @(Get-Content -LiteralPath $opsFile -ErrorAction SilentlyContinue).Count; entries = @(Get-Content -LiteralPath $opsFile -ErrorAction SilentlyContinue | ForEach-Object { try { $r = $_ | ConvertFrom-Json; [ordered]@{ opId = $r.opId; exit = $r.exit; seconds = $r.seconds } } catch { } }) }
$digest.evidenceFiles = @(Get-ChildItem -LiteralPath (Join-Path $Root 'checks') -Recurse -File | ForEach-Object { [ordered]@{ rel = $_.FullName.Substring((Join-Path $Root 'checks').Length + 1).Replace('\', '/'); bytes = $_.Length } })
$out = Join-Path $Root 'checks/DIGEST-R4.json'
$digest | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $out -Encoding utf8
Write-Output ('DIGEST written bytes=' + (Get-Item -LiteralPath $out).Length + ' evidenceFiles=' + @($digest.evidenceFiles).Count + ' ops=' + $digest.operations.lineCount)
$summary = [ordered]@{
  entry = $digest.entry.sha256; entryBytes = $digest.entry.bytes
  patch = $digest.patch.sha256; patchBytes = $digest.patch.bytes; patchStat = $digest.patch.diffstat
  staticOk = $digest.static.ok; step1Ok = $digest.step1.ok; realGatesOk = $digest.realGates.ok; faultOk = $digest.faultGates.ok; killOk = $digest.killOnClose.ok; realRunsOk = $digest.realRuns.ok; assertionsOk = $digest.originalAssertions.ok
  realCases = $digest.realGates.caseCount; realChecks = $digest.realGates.checkCount; faultCases = $digest.faultGates.caseCount; faultChecks = $digest.faultGates.checkCount
  installMs = $digest.realRuns.runs[0].caseDurationMs; victimMs = $digest.realRuns.runs[1].caseDurationMs
  leafDiedAfterSec = $digest.killOnClose.leafDiedAfterSec; noWritesAfterKill = $digest.killOnClose.noWritesAfterKill
  repos = [ordered]@{ piMobile = $digest.env.repos.'F:/workspace/pi-mobile'.head; pipocket = $digest.env.repos.'F:/workspace/pi-mobile/pipocket'.head }
}
$summary | ConvertTo-Json -Depth 6 -Compress
