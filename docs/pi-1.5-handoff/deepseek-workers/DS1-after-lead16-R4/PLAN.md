# DS1-R4 PLAN (2026-11-06)

Goal: close the five R3 blockers (recorded-vs-deciding Job gates, fail-open launch handshake,
kill-on-close not a pre-launch gate, incomplete error-path lifecycle, timeout-before-cleanup),
deliver a hardened `entry/Run-IsolatedHostCase.ps1` plus host-side evidence in
`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4/`.
No product change, no device command, no self-acceptance, no other worker.

Task root: `D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3` (unique; TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp).
Inputs: F: fixed read-only (candidate-source.zip 7deca59b...9659, pi.tgz 0b38ddf1...b505,
npm.tgz cb7359b4...2866, engine_manifest 31dfc95e...52a2 = 16/1.5.0). D:/PiAndroidDispatch r2 package read-only.

## Numbered steps and acceptance checks

1. ENV + INPUTS. Run Verify-Environment.py through Run-DS1.cmd (PASS required); record dual-repo HEAD/status;
   verify candidate-source.zip full sha256/bytes/members/testzip/no absolute-or-traversal-or-link members;
   verify pi.tgz/npm.tgz/engine_manifest hashes; extract to task root; rebuild omitted local.properties for host test.
   Check: all hashes match; extracted member count == 622; env JSON PASS; no write into F: sealed evidence.

2. STEP 1 (leader gates). Copy leader check-job-gates.ps1 / check-handshake.ps1 + candidate into D root and run:
   original (R3 entry) must be RED per JOB-GATES-CHECK/HANDSHAKE-CHECK; then copy R3 entry, `git apply --check`
   then apply DS1-job-result-gates.patch, verify after-image sha256 == bdddf1cb...d834, rerun gates GREEN.
   Check: identical expected matrix; JSON says parserErrors=0; scope text says "tail state, no real process".

3. R4 ENTRY. Modify only the host-test entry (tool/test code):
   (a) unique nonce run dir + ready/go/launcher/log names each run; no second-granularity collision;
   (b) CreateJobObject + SetInformationJobObject(KILL_ON_JOB_CLOSE) + query-back of limit flags before any launch;
       any failure = pre-launch refusal (9), raw return/win32 recorded, zero business;
   (c) no tree-kill fallback for a run: job unavailable => refuse before launch;
   (d) assign root to job immediately after launch (before ready); missing/late ready or failed Assign = refuse (9),
       kill/terminate own root bounded and verify empty; remove launcher `if %n% GEQ 600 goto run` fallback;
   (e) bounded CleanupGraceSec repeated Job ActiveProcesses queries (no fixed 500 ms guess); exit 0 and 124 only
       when Terminate returned true and final count is 0; query null/failure => 8, terminate/leftover failure => 7;
   (f) try/finally lifecycle: own Job handle closed, own process handle closed, own launched root bounded-killed,
       no system-wide dart diff, no unowned kill;
   (g) exit-gate block kept byte-compatible with the leader's controlled-state checker (expected matrix).
   Check: PowerShell parser 0 errors; leader's 6 controlled gate cases unchanged; my final bytes pass the same checker.

4. STEP 6 FAULT GATES on final entry bytes: injected create/limits failure, ready missing, ready late, Assign
   failure, Job query null, Terminate false, Terminate true but still alive, normal leftover terminate false,
   plus original scenarios (real victim, root exit 99, root exit 0, cleanup fault, process-query fault, leftover leak,
   short-lived intermediate parent, tree-only/no-job refusal) and real nonzero root. Every injection labeled;
   assert exit code + specific reason + zero/machine business state; any unhandled exception = fail.
   Check: all expected codes match; injected runs record `injectedFault`; no business events before refusal.

5. STEP 3 ADVERSARIAL: same Phase/ResultDir sequential and concurrent stub runs, pre-planted old go file,
   ready late/missing. Check: each run has its own nonce dir; old go not consumed; wrong business never starts;
   concurrent runs do not share signals/logs; both get correct exit.

6. STEP 7 KILL-ON-CLOSE: own no-user-data sample: stub runner spawns leaf writing its own log; driver force-kills the
   entry process only; check leaf/root identities recorded before kill, leaf dead within grace, file hash/size at kill
   and +8 s identical. Check: kill-on-close proved by real job: no tree-kill used by driver, +8 s no writes.

7. STEP 8 REAL ASSET: `first save prepares bundled runtime then takes the common lock` singleton via final entry,
   then new process for `first save fails closed if bundled runtime cannot be prepared`; record exit codes,
   wall/case durations, job/cleanup state. 9-file suite explicitly not run (UNKNOWN, not claimed). 120 s test gate untouched.
   Check: both exit 0 with job-object control and cleanupVerified; timings separately reported from earlier evidence.

8. STEP 9 DELIVERY: narrow patch from R3 entry -> R4 entry (`git -c core.autocrlf=false apply --check` then apply,
   after-image hash), final after-image, acceptance matrix, raw JSON/stdout/stderr/machine/process/signal logs,
   INPUTS.json, CHANGED_FILES.json, OPERATIONS.jsonl, OPEN-ITEMS.json, SHA256.json (not self-including),
   REPORT.md with FACT/INFERENCE/ASSUMPTION/UNKNOWN and DS5 scope. Then durable archive verify and D-root cleanup.
   Check: patch check/apply 0; after-image double-read hash matches; manifest double-read; no product patch claimed;
   no seal overwrite; delivery fully in F: before cleanup.

## Boundaries
- Read-only: F:/workspace/pi-mobile/pipocket, sealed handoff evidence, dispatch package, other workers' TEMP, F: fixed inputs.
- No device/ADB, no shared ADB restart, no kill of shared Java/Gradle.
- Rename/order: exit codes 0,1,2,3,4,5,6,7,8,9,124 keep their R3 meanings; 9 = controlled-scope/pre-launch refusal,
  7 = cleanup not confirmed, 8 = observation/identity/internal failure (extended wording only).
