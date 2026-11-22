# DS1-R4: assemble the delivery package under the F: handoff tree (new directory only).
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
$out = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4'
if (Test-Path -LiteralPath $out) { throw ('delivery directory already exists; refusing to overwrite: ' + $out) }
function Read-J([string]$p) { $raw = Get-Content -LiteralPath $p -Raw; try { return ($raw | ConvertFrom-Json) } catch { return $null } }
function Sha([string]$p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() }
New-Item -ItemType Directory -Force -Path $out, (Join-Path $out 'entry'), (Join-Path $out 'patches'), (Join-Path $out 'checks'), (Join-Path $out 'ops'), (Join-Path $out 'scripts'), (Join-Path $out 'logs/ops') | Out-Null
$digest = Read-J (Join-Path $Root 'checks/DIGEST-R4.json')
# ---- copy final bytes and reproducible drivers ----
Copy-Item -LiteralPath (Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1') -Destination (Join-Path $out 'entry/Run-IsolatedHostCase.ps1') -Force
Copy-Item -LiteralPath (Join-Path $Root 'patches/entry-Run-IsolatedHostCase-R4.patch') -Destination (Join-Path $out 'patches/entry-Run-IsolatedHostCase-R4.patch') -Force
Copy-Item -Path (Join-Path $Root 'checks/*') -Destination (Join-Path $out 'checks') -Recurse -Force
Copy-Item -Path (Join-Path $Root 'ops/*') -Destination (Join-Path $out 'ops') -Recurse -Force
foreach ($f in Get-ChildItem -LiteralPath (Join-Path $Root 'scripts') -File) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $out ('scripts/' + $f.Name)) -Force }
foreach ($f in Get-ChildItem -LiteralPath (Join-Path $Root 'runs/ops') -File) { Copy-Item -LiteralPath $f.FullName -Destination (Join-Path $out ('logs/ops/' + $f.Name)) -Force }
# ---- INPUTS.json ----
$dispatchDir = 'D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2'
$ds1md = Join-Path $dispatchDir 'DS1.md'
$candidateZip = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
$oa = Read-J (Join-Path $Root 'checks/ORIGINAL-ASSERTIONS-R4.json')
$inputs = [ordered]@{
  worker = 'DS1'; round = 'after-lead16-R4'; generatedAt = (Get-Date).ToString('o')
  dispatchPrompt = [ordered]@{ path = $ds1md; sha256 = (Sha $ds1md); bytes = (Get-Item -LiteralPath $ds1md).Length }
  reviewInputs = [ordered]@{
    review = [ordered]@{ path = (Join-Path $dispatchDir 'DS1-REVIEW.md'); sha256 = (Sha (Join-Path $dispatchDir 'DS1-REVIEW.md')) }
    correction = [ordered]@{ path = (Join-Path $dispatchDir 'DS1-CORRECTION.json'); sha256 = (Sha (Join-Path $dispatchDir 'DS1-CORRECTION.json')) }
    leaderGates = [ordered]@{ path = (Join-Path $dispatchDir 'check-job-gates.ps1'); sha256 = (Sha (Join-Path $dispatchDir 'check-job-gates.ps1')) }
    leaderHandshakeCheck = [ordered]@{ path = (Join-Path $dispatchDir 'check-handshake.ps1'); sha256 = (Sha (Join-Path $dispatchDir 'check-handshake.ps1')) }
    leaderPatch = [ordered]@{ path = (Join-Path $dispatchDir 'DS1-job-result-gates.patch'); sha256 = (Sha (Join-Path $dispatchDir 'DS1-job-result-gates.patch')); note = 'CRLF patch applied to the LF R3 entry after a line-terminator-only normalization (content verified identical); see checks/step1/' }
  }
  directPredecessor = [ordered]@{
    path = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3'
    entry = [ordered]@{ path = '.../entry/Run-IsolatedHostCase.ps1'; sha256 = 'c31ef59c5fc98015afb9d1713914c3d16001fe26402ac8e29b2bff4a33655edf'; bytes = 26817 }
    deliveryManifestSha256 = 'd7e62b7abad62c624c759705aa98373b9adc5efbeba5cc8094977c008bdcb38a'
    readOnly = $true
  }
  fixedSource = [ordered]@{
    path = $candidateZip; sha256 = $digest.extract.sha256; bytes = $digest.extract.bytes; members = $digest.extract.members
    extracted = [ordered]@{ files = $digest.extract.extractedFiles; bytes = $digest.extract.extractedBytes }
    safety = 'full sha256 + size + member count + zipfile.testzip + rejection of absolute/drive-letter/traversal/symlink/encrypted members before extraction'
  }
  assets = [ordered]@{
    'app/assets/engine/pi.tgz' = $digest.originalAssertions.assetHashes.'app/assets/engine/pi.tgz'
    'app/assets/engine/npm.tgz' = $digest.originalAssertions.assetHashes.'app/assets/engine/npm.tgz'
    'app/assets/engine/engine_manifest.json' = $digest.originalAssertions.assetHashes.'app/assets/engine/engine_manifest.json'
    engineManifestContent = $digest.extract.engineManifest
  }
  machineLocalRebuilt = @(@('app/android/local.properties', 'ondevice-android/template-compose/local.properties', 'ondevice-android/template-gradle/local.properties') | ForEach-Object { [ordered]@{ path = $_; content = 'sdk.dir=D:\Android\Sdk / flutter.sdk=F:\flutter-sdk'; why = 'omitted from the sealed ZIP by construction-isolation rule; rebuilt in the DS1-R4 D tree, contains only local SDK paths' } })
  environment = [ordered]@{
    entry = 'D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/Run-DS1.cmd (calls AGENTS 5.8 Use-ProjectTemp.cmd)'
    temp = $digest.env.temp; workspaceRoot = $digest.env.workspaceRoot; taskRoot = $digest.env.root
    envSnapshot = 'checks/ENV-SNAPSHOT.json'; driveAtStart = $digest.env.drive
  }
  toolchain = $digest.env.versions
  repos = [ordered]@{
    'F:/workspace/pi-mobile' = [ordered]@{ head = $digest.env.repos.'F:/workspace/pi-mobile'.head; statusCount = $digest.env.repos.'F:/workspace/pi-mobile'.statusCount; note = 'read-only for this round; the delivery files are new under docs/pi-1.5-handoff/deepseek-workers/; pre-existing worktree state not touched' }
    'F:/workspace/pi-mobile/pipocket' = [ordered]@{ head = $digest.env.repos.'F:/workspace/pi-mobile/pipocket'.head; statusCount = $digest.env.repos.'F:/workspace/pi-mobile/pipocket'.statusCount; note = 'read-only; no product change' }
  }
  model = [ordered]@{
    sessionModelLabel = 'deepseek-flash (per session runtime label)'
    suggested = 'DeepSeek V4.1 Flash 1017 with thinking on and the highest available gear'
    thinkingGear = 'UNKNOWN - the entry does not display a gear switch, so no high/medium claim is made'
    tools = 'local file + shell + full-access host execution available; no device command was run'
  }
  selfCreated = [ordered]@{
    fixtures = 'checks/FIXTURES-REAL-R4.json (pi.tgz/npm.tgz pinned hashes; 6 case trees; no user data, no credentials)'
    probes = 'probes/* copied into the D task root and archived in checks/gates-*/ raw logs; not part of the candidate source'
  }
  sealedEvidenceWrites = 'none: F: fixed source/SDK/sealed evidence and the D: dispatch package were only read'
}
$inputs | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $out 'INPUTS.json') -Encoding utf8
# ---- CHANGED_FILES.json ----
$changed = [ordered]@{
  generatedAt = (Get-Date).ToString('o')
  productChanges = @()
  productSource = [ordered]@{ changed = $false; evidence = 'checks/ORIGINAL-ASSERTIONS-R4.json: all 74 app/lib members byte-identical to the sealed ZIP; no patch, no new product source' }
  testAssertionChanges = @()
  originalTests = [ordered]@{
    files = $digest.originalAssertions.exactAssertions
    note = 'leader_settings_closeout_test.dart and ds1_r2_exception_host.dart are byte-identical to the sealed ZIP members; the original per-test 120 s gate is untouched'
  }
  harnessChange = [ordered]@{
    file = 'entry/Run-IsolatedHostCase.ps1 (host-test entry, tool/test harness only)'
    base = [ordered]@{ path = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3/entry/Run-IsolatedHostCase.ps1'; sha256 = $digest.patch.baseSha256; bytes = 26817 }
    after = [ordered]@{ sha256 = $digest.entry.sha256; bytes = $digest.entry.bytes }
    patch = [ordered]@{ path = 'patches/entry-Run-IsolatedHostCase-R4.patch'; sha256 = $digest.patch.sha256; bytes = $digest.patch.bytes; diffstat = $digest.patch.diffstat; checkExit = $digest.patch.checkExit; applyExit = $digest.patch.applyExit; appliedSha256 = $digest.patch.appliedSha256 }
    intent = 'close the five R3 blockers: job API results now decide the exit; fail-open launch handshake removed; kill-on-close failure refuses before launch; bounded lifecycle for every error path; a handled timeout may not skip the cleanup gate. Also: unique nonce signals + pre-planted-go safety, real kill-on-close limit configured via a marshaled BASIC_LIMIT (R3 nested struct assignment silently did not stick).'
  }
  newEvidenceAndTools = [ordered]@{
    scripts = @(Get-ChildItem -LiteralPath (Join-Path $out 'scripts') -File | ForEach-Object { $_.Name })
    checks = 'checks/** (all JSON evidence, raw stdout/stderr/machine logs, process/signal logs)'
    ops = 'ops/** (the exact .cmd argv files used for every entry invocation)'
    logs = 'logs/ops/** (operation-level stdout/stderr); OPERATIONS.jsonl is the raw D-path log index and OPERATIONS-ARCHIVED.jsonl maps each log to the delivered copy'
  }
  notChanged = @('sealed candidate-source.zip and its members', 'F: R3 delivery', 'D: dispatch package', 'shared pipocket repository', 'device state (no device command issued)')
}
$changed | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $out 'CHANGED_FILES.json') -Encoding utf8
# ---- ACCEPTANCE-MATRIX.json ----
$rg = $digest.realGates; $fg = $digest.faultGates; $kc = $digest.killOnClose; $rr = $digest.realRuns
$matrix = [ordered]@{
  generatedAt = (Get-Date).ToString('o'); entrySha256 = $digest.entry.sha256
  steps = @(
    [ordered]@{ step = 1; requirement = 'Reproduce JOB-GATES-CHECK/HANDSHAKE-CHECK old gates; check->apply DS1-job-result-gates.patch on an R3 copy; verify after-image'; status = 'PASS'; evidence = @('checks/step1/STEP1-GATES.json', 'checks/step1/JOB-GATES-CHECK-before.json', 'checks/step1/HANDSHAKE-CHECK-before.json', 'checks/step1/JOB-GATES-CHECK-after-patch.json', 'checks/step1/*.stdout.txt'); detail = 'old R3 column red vs leader candidate green for 6 controlled states; patch check/apply exit 0 after CRLF->LF line-terminator normalization; after-image sha256 == bdddf1cb... == leader candidate; scope explicitly tail-state, no Job API/CIM/process/kill executed' },
    [ordered]@{ step = 2; requirement = 'Hard-check Create/SetInformationJobObject/kill-on-close/Assign before any business; record raw return/error; zero business writes on refusal'; status = 'PASS'; evidence = @('checks/RUN-GATES-FAULT-R4.json cases r4-job-create-fault,r4-job-limits-fault,r4-assign-fault', 'checks/gates-fault/ raw summaries/logs'); detail = 'create/limits/assign failures refuse with exit 9, raw win32 recorded, machine log 0 bytes/0 lines; create/limits never launch; assign kills its own generation-checked root; no tree-kill fallback carries a run' },
    [ordered]@{ step = 3; requirement = 'Unique nonce ready/go + launch dir; refuse when not ready/not assigned/wait exhausted; remove timeout goto-run fallback'; status = 'PASS'; evidence = @('checks/entry/ENTRY-STATIC-R4.json (hasGotoRunFallback=false, uniqueNonceInPaths=true)', 'checks/RUN-GATES-FAULT-R4.json cases r4-ready-missing,r4-ready-late,r4-nonce-seq,r4-nonce-parallel,r4-planted-go'); detail = 'missing ready refuses after the bounded 15 s wait (exit 9); late ready refuses; sequential and concurrent same Phase/ResultDir runs each get distinct nonce dirs/logs; pre-planted go files untouched and ignored' },
    [ordered]@{ step = 4; requirement = 'Own Job/handle control and bounded cleanup on pre-manage write/query/ready/Assign failure, runtime observation failure, normal leftover, hard timeout, entry exception; no unowned kill'; status = 'PASS'; evidence = @('checks/RUN-GATES-FAULT-R4.json', 'checks/RUN-GATES-REAL-R4.json', 'checks/KILL-ON-CLOSE-R4.json residualAfter'); detail = 'all refusal/error paths use bounded TerminateJobObject + repeated ActiveProcesses queries, generation-checked own-tree fallback only for PIDs started by the entry, CloseHandle of the job/process handles it opened; handles opened/closed counted; residual own-process scan after every suite is 0' },
    [ordered]@{ step = 5; requirement = 'Before success 0 and handled timeout 124: hard-check terminate result and final ActiveProcesses=0; null/failed query is not zero; bounded CleanupGraceSec repeated queries'; status = 'PASS'; evidence = @('checks/RUN-GATES-FAULT-R4.json cases r4-job-query-null,r4-job-query-timeout,r4-terminate-false,r4-terminate-alive,r4-leftover-terminate-false', 'checks/entry/ENTRY-STATIC-R4.json leader matrix'); detail = 'query null on normal path -> 8; query null on timeout path -> 7; terminate false -> 7; terminate true but active=1 -> 7; leftover terminate false -> 7; leader controlled matrix unchanged (124/0/9/7/8/7)' },
    [ordered]@{ step = 6; requirement = 'Controlled fault gates on the final bytes + original eight scenarios + real nonzero root + short-lived intermediate parent; injections labelled; original names/expected/120 s gate unchanged'; status = 'PASS'; evidence = @('checks/RUN-GATES-REAL-R4.json (15 cases / 52 checks)', 'checks/RUN-GATES-FAULT-R4.json (15 cases / 59 checks)', 'checks/gates-real/ raw logs'); detail = 'original eight R2 gate ids/expected all reproduced on the final entry; real root exit 99 -> 6; short-lived intermediate parent -> 124 with job terminated, active 0, leaf dead, +8 s no writes; injections labelled in each summary' },
    [ordered]@{ step = 7; requirement = 'Own no-user-data sample: force-kill the entry itself and prove KILL_ON_JOB_CLOSE; record real Job/leaf identity, before/after files, +8 s sampling; injections/constructed/real separated'; status = 'PASS'; evidence = @('checks/KILL-ON-CLOSE-R4.json', 'checks/kill-on-close/ raw leaf log and taskkill logs'); detail = ('entry pwsh pid ' + $kc.entryPid + ' force-killed; leaf pid ' + $kc.leafPid + ' died ' + $kc.leafDiedAfterSec + ' s later with no tree-kill by the driver; leaf log identical at kill-settled and +8 s (sha256 ' + $kc.afterKill.sha256.Substring(0, 16) + '..., bytes ' + $kc.afterKill.bytes + '); R3 U3 UNKNOWN is now closed by a real-process experiment; natural PID reuse and real CIM failure remain UNKNOWN') },
    [ordered]@{ step = 8; requirement = 'Final entry runs the real install singleton, then the victim in a new process; 9-file/singleton/install performance split; original assertions'; status = 'PASS'; evidence = @('checks/REAL-CASE-RUNS-R4.json', 'checks/real-runs/ raw summaries/machine logs'); detail = ('install singleton exit 0 case ' + $rr.runs[0].caseDurationMs + ' ms wall ' + $rr.runs[0].wallSeconds + ' s; new-process victim exit 0 case ' + $rr.runs[1].caseDurationMs + ' ms; both job-object, cleanupVerified, final ActiveProcesses 0; 9-file suite NOT run and not claimed; no 240 s/product-performance claim; original per-test 120 s gate untouched') },
    [ordered]@{ step = 9; requirement = 'Deliver tool narrow patch, final after-image, acceptance matrix, raw JSON/process/signal logs and manifest; no product change shown; no self-approval'; status = 'PASS'; evidence = @('entry/Run-IsolatedHostCase.ps1', 'patches/entry-Run-IsolatedHostCase-R4.patch', 'ACCEPTANCE-MATRIX.json', 'SHA256.json', 'checks/SEAL-VERIFY-FINAL.json'); detail = 'this package; DS5 must not treat the new entry as a standard gate before leader receipt' }
  )
  openUnknowns = @('natural PID reuse (not constructed)', 'real CIM query failure (only injected)', 'exit-5 single-name-mismatch real path (code path only)', 'full 9-file suite (not run)', 'Android/device and product performance (out of DS1 scope)')
  ok = ($digest.static.ok -and $digest.step1.ok -and $rg.ok -and $fg.ok -and $kc.ok -and $rr.ok -and $digest.originalAssertions.ok)
}
$matrix | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $out 'ACCEPTANCE-MATRIX.json') -Encoding utf8
# ---- OPEN-ITEMS.json ----
$open = @(
  [ordered]@{ id = 'FULL-9-FILE-SUITE'; status = 'OPEN'; owner = 'DS4/DS5/executor after leader receipt'; observation = 'DS1-R4 ran the original eight gate scenarios and two real asset cases; the complete 9-file host suite was NOT run'; closeWhen = 'leader-received entry plus a distinct run of the full 9-file suite in one new process per case, with its own budget decision; do not reuse these singleton numbers as suite evidence' },
  [ordered]@{ id = 'NATURAL-PID-REUSE'; status = 'OPEN'; owner = 'later host round'; observation = 'R3/R4 ownership rules reject a reused parent generation by controlled counterexample; a natural reuse event was not produced'; closeWhen = 'real long-running observation of natural PID reuse, or an agreed equivalent construction labelled as constructed' },
  [ordered]@{ id = 'REAL-CIM-FAILURE'; status = 'OPEN'; owner = 'later host round'; observation = 'CIM query failure is only injected (DS1_R2_FAULT=process_query); a real WMI failure was not observed'; closeWhen = 'a real failure site or a documented decision that the injected path is sufficient' },
  [ordered]@{ id = 'EXIT-5-NAME-MISMATCH'; status = 'OPEN'; owner = 'later host round'; observation = 'exit 5 (matched case name differs from requested) still has only a code path; no real construction in R3/R4'; closeWhen = 'construct a real runner whose single matched case carries a different literal name' },
  [ordered]@{ id = 'ANDROID-DEVICE-AND-WALLCLOCK'; status = 'OPEN'; owner = 'DS6'; observation = 'no device command was issued in DS1-R4; host case durations are not Android wall-clock results'; closeWhen = 'DS6 final-package device matrix' },
  [ordered]@{ id = 'PRODUCT-PERFORMANCE-240S'; status = 'OPEN'; owner = 'leader/DS4'; observation = 'install singleton case time is a host measurement only; no staged-flush change and no performance claim'; closeWhen = 'separate explicit performance budget/experiment; do not reinterpret this run' },
  [ordered]@{ id = 'R3-KILLONCLOSE-FIELD-CORRECTION'; status = 'NOTE'; owner = 'leader'; observation = 'R3 recorded job.killOnClose=true from the SetInformationJobObject return value; DS1-R4 measured that the R3 nested struct assignment did not stick (query flags = 0), so the R3 field was a false positive; R4 assigns a marshaled BASIC_LIMIT and verifies flags = 8192'; closeWhen = 'no R3 file change (sealed); this note is the correction record' }
)
$open | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $out 'OPEN-ITEMS.json') -Encoding utf8
# ---- OPERATIONS: append this op, deliver raw + archived-path copy and the op logs ----
$opsFile = Join-Path $Root 'OPERATIONS.jsonl'
$rec = [ordered]@{ opId = 'assemble-delivery'; startedAt = (Get-Date).ToString('o'); finishedAt = (Get-Date).ToString('o'); seconds = 0; entry = 'in-process deliverable assembly'; body = 'assemble-delivery-r4.ps1'; cwd = $Root; exit = 0; exitCode = 0; stdoutLog = $null; stderrLog = $null; env = [ordered]@{ TEMP = $env:TEMP; TMP = $env:TMP; TMPDIR = $env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT = $env:PI_ANDROID_WORKSPACE_ROOT } }
Add-Content -LiteralPath $opsFile -Value ($rec | ConvertTo-Json -Compress) -Encoding utf8
Copy-Item -LiteralPath $opsFile -Destination (Join-Path $out 'OPERATIONS.jsonl') -Force
$archived = @()
foreach ($line in Get-Content -LiteralPath $opsFile) {
  if ([string]::IsNullOrWhiteSpace($line)) { continue }
  try { $r = $line | ConvertFrom-Json } catch { continue }
  $recA = [ordered]@{ opId = $r.opId; startedAt = $r.startedAt; finishedAt = $r.finishedAt; seconds = $r.seconds; entry = $r.entry; scriptFile = $(if ($r.scriptFile) { $r.scriptFile } else { $null }); body = $r.body; cwd = $r.cwd; exit = $r.exit; stdoutLogOriginal = $r.stdoutLog; stderrLogOriginal = $r.stderrLog; archivedFrom = 'D: task root (deleted after durable delivery)'; env = $r.env }
  if ($r.stdoutLog) { $name = [IO.Path]::GetFileName($r.stdoutLog); $recA['stdoutLog'] = 'logs/ops/' + $name }
  if ($r.stderrLog) { $name = [IO.Path]::GetFileName($r.stderrLog); $recA['stderrLog'] = 'logs/ops/' + $name }
  $archived += $recA
}
$archived | ForEach-Object { $_ | ConvertTo-Json -Compress -Depth 5 } | Set-Content -LiteralPath (Join-Path $out 'OPERATIONS-ARCHIVED.jsonl') -Encoding utf8
# ---- delivery composition summary ----
$counts = [ordered]@{}
foreach ($sub in @('entry', 'patches', 'checks', 'ops', 'scripts', 'logs')) {
  $counts[$sub] = @(Get-ChildItem -LiteralPath (Join-Path $out $sub) -Recurse -File).Count
}
$counts.totalBeforeSeal = @(Get-ChildItem -LiteralPath $out -Recurse -File).Count
$counts | ConvertTo-Json | Write-Output
Write-Output ('ASSEMBLED ' + $out)
$topFiles = @(Get-ChildItem -LiteralPath $out -File | ForEach-Object { $_.Name })
Write-Output ('TOP ' + ($topFiles -join ','))
