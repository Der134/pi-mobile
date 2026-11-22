# DS5 Phase A delivery (2026-11-06)

**Worker**: DS5 (DeepSeek worker in this session); **task text**: D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/DS5.md; **entry**: Run-DS5.cmd -> Use-ProjectTemp.cmd.
**Scope delivered**: Phase A only. DS2-dependent final freeze/build/recovery pairing remains paused per the dispatch dependency gate and is listed in OPEN-ITEMS.json.
**Verdict**: Phase A host work PASS on its own stated scope; the candidate is NOT a release-pass package; DS2 is not received; no device work was performed.

## 1. Facts about this worker and its environment (FACT/UNKNOWN as required)

- FACT: model identifier visible to the worker is deepseek-flash; the dispatch suggestion (DeepSeek V4.1 Flash 1017, thinking on) could not be confirmed from inside the worker => thinking switch/level UNKNOWN (no fabrication; evidence PACKAGE-AND-ENV.json environment.modelRecord).
- FACT: the harness exposes file, shell, python, node, git and flutter build tools; this phase used them. Image viewing capability not exercised in Phase A (no screenshot step); DS6 must use a worker with real visual capability (UNKNOWN here).
- FACT: Verify-Environment.py PASS at start: TEMP=TMP=TMPDIR=D:/PiAndroidTemp/temp, PI_ANDROID_WORKSPACE_ROOT=D:/PiAndroidTemp/workspaces, python/node/powershell children all D temp (raw stdout in this session; see PACKAGE-AND-ENV.json).
- FACT: unique task root D:/PiAndroidTemp/workspaces/DS5-2c1ac9e16e347716; no other worker tree written; no global environment, shared Gradle/SDK, F: pi-mobile or pipocket source written.
- FACT: dispatch package integrity: SHA256.json lists 66 files; 66/66 actual hashes match, no missing file (PACKAGE-AND-ENV.json dispatchPackage; manifest sha256 d5ef96b9c375769e053e1b2ccf9a8d85680365092b941c9a9fcd75ff196dedc5).
- FACT: read-only repos at start: pi-mobile HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9 (2277 porcelain lines), pipocket HEAD 7182ed947b97aba909dd39858d0ac0455b53262f (53 porcelain lines); nothing committed or overwritten by DS5.

## 2. Input verification and ownership (DS5.md Phase A item 1)

FACT table (all hashes recomputed by DS5; evidence INPUTS-VERIFY.json, PACKAGE-AND-ENV.json):

| Input | Identity (SHA256) | DS5 result |
|---|---|---|
| FINAL16 candidate-source.zip | 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659; 427,334,154 B; 622 members | hash+size+ZIP test PASS; 622/622 extracted; 0 unsafe members; 0 symlinks; source manifest tree sha256 e9d63fc9b508f0d763c89a6e22c1d65c919d999b1c7ffa84bad8cf25acd9a51c |
| source app/assets/engine/pi.tgz | 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505 (15,063,211 B) | match |
| source app/assets/engine/npm.tgz | cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866 (51,181,628 B) | match |
| source app/assets/engine/engine_manifest.json | 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2 | match; parses to assetVersion 16, piVersion 1.5.0 |
| FINAL16 baseline debug APK | 59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a | match; debug identity com.pipocket.pipoc.lead.debug, not a formal SKU |
| DS4 run2 runtime bundle zip | ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87; 2,197,399 B; 82 members | match; 82/82 member hashes equal BUNDLE-DELIVERY afterFiles; ZIP clean |
| DS4 source patch | 4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c | match; check+apply PASS against official pi source |
| DS4 runtime patch | 631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc | match; check+apply PASS in isolated pi-apk tree |
| DS1-R4 receipt entry | 7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80 | match; not re-executed in Phase A (see OPEN-ITEMS) |
| Official build entry set (D: final-dispatch-r2/build) | build script 14eb4c83..., oauth companion 8417cf2d..., safe wrapper 1876b689... | match; copied into D task tree before execution (sealed originals untouched) |

FACT: the 622-file source is the uncompressed FINAL16 candidate and already contains C3/C4/DS1/DS2/leader corrections; DS5 did not stack any old cumulative patch. No local.properties exists in the archive (the 3 machine-local files are intentionally omitted); nothing was added to the source extraction.

FACT: leader-accepted scope used from prior dispatches: DS1 host Job-required entry (R4 receipt); DS3 R3b host tooling and controlled two-request contract (see dispatch REVIEW.md; script tree c46e7190..., 51 files); DS4 R1 run2 narrow increment (conditional accepted, exact bytes attached).
UNKNOWN: DS2 R4 exists only as an unaccepted worker delivery; no formal DS2 handoff or leader review was received. DS2 is therefore NOT an accepted final-composition input (see section 7).

## 3. DS4 narrow increment, official build, and provisional asset17 (Phase A items 2-3)

FACT: isolated replication of the DS4 increment (evidence DS4-INCREMENT.json, DS4-SOURCE-PATCH.json):

1. Restored pristine asset16 dist/bundle from the source pi.tgz (82 files; cli.js launcher e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774) so reruns cannot observe a previously rebuilt bundle.
2. Runtime patch: git -c core.autocrlf=false apply --check exit 0, apply exit 0; after-images match DS4: node_modules/@earendil-works/pi-ai/dist/utils/validation.js = 2e7eac3b37339f437dda816dae356bca459d4d8469fabc8bc2537ecbc4528d97, dist/core/tools/tool-definition-wrapper.js = 683c063dd728ff69ad55f7f5a9d63f3f2c247fab1a6f888f10120d9bc459b970.
3. Preserved items independently re-hashed in the same tree: 43 pi-schema build inputs all equal asset16 reference (BUNDLE-V2/BUILD.json schemaInputs list); 4 local-modification modules all equal leader values (auth-storage 09c4d43f..., package-manager fd0f6a7c..., settings-manager a9ea96ba..., mcp/config bf6ad262...).
4. Bundle delta vs asset16: 3 files rebuilt in place (cli-runtime.js, index.js, rpc-entry.js) + 5 renamed chunks added; 5 old chunks removed; total 82 members; union of changed+added equals the 8 files in DS4 ASSEMBLY.json; delivered after-images bundle 82/82 equals the ZIP bytes.
5. Official build entry: copied build-current-runtime-bundle.mjs + official-oauth-load.ts + run-safe-build-corrected.py into the D task tree. Negative preflight: empty app dir => exit 1, 17 missing inputs reported, wrapper stopped before starting the build and no dist/bundle was created. Positive run: exit 0, stdout 'Built dist\bundle (82 files, 9.2 MiB)', 82 built files, metafile sha256 059329d5f3a030bb55cfa8bbc65d5ba735c9be7431ec341491db442400ab81fb; built bundle is byte-identical to the DS4 delivered ZIP (no mismatches).
6. Source patch independently verified against the sealed official pi source archive (1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3): 4 before-images match DS4 records, check/apply exit 0, 4 after-images match DS4 hashes.

FACT: repack algorithm provenance (evidence REPACK.json): DS5 re-implemented the leader repack semantics (preserve every non-bundle tar member and metadata, drop the old dist/bundle, append new bundle members sorted, replace only the allowed overlay modules, replace the provenance file, gzip mtime=0). Reproduction test: source b1d98f42... + BUNDLE-V2 bundle 01df7560... + 4 overlay modules => output SHA256 0b38ddf1... exactly equal to the leader asset16 pi.tgz. This proves the repack implementation is byte-equivalent before it is used for asset17.

FACT: provisional precheck asset17 (explicitly NOT the final frozen SKU):

- pi.tgz: SHA256 74b423ee11749049bf69b7cfd92d21929557286077f16f4ac5010b2b1b48b749, 15,064,769 B; assetVersion 17 (temporary unique > 16, clearly marked provisional in provenance), piVersion 1.5.0.
- engine_manifest.json: {"assetVersion": 17, "piVersion": "1.5.0"} + LF, sha256 9e9e4916673cf995227eb972a7b3e86bfd51819b1b586f59a07dc0b638d20e65, 43 B.
- provenance pi-apk/pipocket-local-modifications.json: sha256 2f9405c3bf756c9c0a77151dda7dd258b517570d127205a5e4801c1bed036c40, 2,558 B; records DS4 bundle sha, DS4 increment description, 6 modified modules, explicit provisional flag.
- Archive verification: 6,422 tar members; extraction 6,422 files; every non-bundle/non-overlay/non-provenance member byte-equal to asset16 reference; 2 non-bundle byte changes only (the DS4 runtime modules); 82 bundle members equal the rebuilt/DS4 bundle; 43 schema inputs and 4 local modules preserved; deterministic rerun byte-identical.

## 4. Necessary host entries on changed bytes (Phase A item 3)

FACT (evidence HOST-SMOKE.json): the bytes tested are exactly the APK-inner bytes, not a separate build tree.

- APK inner pi.tgz sha256 74b423ee... (asset17), npm.tgz cb7359b4... (asset16), manifest 17. Extracted from the precheck APK: 6,422 pi files and 15,529 npm files; inner dist/bundle 82 files.
- Real CLI entry dist/bundle/cli.js (launcher sha e79626f2...): node cli.js --version => exit 0, stdout '1.5.0'; node cli.js --help => exit 0, real pi usage help. No model request, no auth, isolated HOME dir.
- Real npm CLI: node npm/bin/npm-cli.js --version => exit 0, stdout '11.19.0'.
- Six bundled extension packages loaded from npm/pipocket-extensions/node_modules: @juicesharp/rpiv-ask-user-question 2.15.0, @juicesharp/rpiv-todo 2.15.0, pi-lens 4.4.8, pi-powerline-footer 0.22.0, pi-subagents 0.84.0, pi-web-access 0.46.0 (exit 0).
- npm double closure: npm.tgz 17,286 tar entries = 15,529 files + 1,757 dirs; every file hash equals NPM-V2-MEMBERS.json; extension subtree 13,580 files/1,298 dirs (14,878 entries); non-extension rest 1,949 files/459 dirs (2,408 entries). The leader's NPM-V2-REPACK reference states 2,406 CLI entries + 14,879 extension members = 17,286 total; DS5 measures 2,408 + 14,878 = 17,286, i.e. a 1-entry partition-label difference, not a byte difference - every member hash still matches. Invalid asset15 extension tree was not used.

FACT: inherited-by-byte-identity, not re-executed: DS4 REGISTRY-RED/GREEN (12 tools / 13 faux calls; invalid tool 0 executions), MODULE-CHECKS (7 checks), 11 fixed schema CLI cases, six-package main-function load, powerline matrix, tsc 6.0.3 checks. The rebuilt bundle is byte-identical to the DS4 ZIP (section 3), so these results apply to the same bytes; DS5 did not re-claim execution.
UNKNOWN: FINAL16/DS1 host suite (30 success, 2 fail, 2 error), logic 64/64 (1098.3 s) and runtime 163/163 were NOT re-run by DS5. They are recorded as context only; O-03/O-04 in OPEN-ITEMS.json state what must be re-run on the final frozen bytes.

## 5. Build preparation and isolated precheck package (Phase A items 4-5)

FACT (evidence PRECHECK-BUILD.json, PRECHECK-APK-VERIFY.json):

- Build inputs confirmed present read-only: JAVAHOME C:/Program Files/Java/jdk-22, ANDROID_HOME D:/Android/sdk (platforms 35/36/37, build-tools 36.0.0), Flutter F:/flutter-sdk, esbuild F:/Pi/node_modules/esbuild 0.28.2, GRADLE_USER_HOME F:/Gradle, PUB_CACHE C:/Users/12648/AppData/Local/Pub/Cache, release keystore F:/workspace/pipocket-rel-build/releases/pipocket-release.keystore (4,412 B, sha256 03d10758..., read-only), app key.properties present read-only (content not read).
- Isolated D build mirror: D task root work/precheck/app (copy of source app). Process-scoped env only: JAVA_HOME, ANDROID_HOME, ANDROID_SDK_ROOT, GRADLE_USER_HOME, LOCALAPPDATA scoped to D tree, PUB_CACHE, TEMP/TMP/TMPDIR D:/PiAndroidTemp/temp; no global/shared Gradle or SDK change.
- Build-only identity overlay (not product code): debug applicationId base com.pipocket.pipoc -> com.pipocket.pipoc.ds5precheck (build.gradle.kts before 52f1b264..., after 11626d99...); synthetic non-secret key.properties placeholders created so Gradle can configure the unused release block; real keystore not copied or read; debug signing is Gradle standard debug.
- flutter pub get --offline --enforce-lockfile exit 0; dart analyze exit 0, 'No issues found'.
- flutter build apk --debug --target-platform android-arm64 --no-pub: exit 0, 'Built build\app\outputs\flutter-apk\app-debug.apk', 70.8 s.
- Precheck APK: artifacts/pipocket-engine17-ds5precheck-debug.apk, sha256 11a781eade3e504d7453637524f7800eebc9040b595de0ae2d4363cabdc5307f, 192,886,441 B; package com.pipocket.pipoc.ds5precheck.debug; versionCode 253; versionName 1.4.4-debug; ABI arm64-v8a; ZIP clean; signed with Android Debug certificate sha256 b6cde0ba10e046583dd2d7de3457f94e93017c04dba47b5a18dbec23f2e7ffc3.
- APK internals verified equal to the build source: pi.tgz = asset17, npm.tgz = asset16, engine_manifest 17, lens-assets.tgz de3ce946..., plus arm64 natives (libnode.so etc.) and NOTICE present.
- This precheck package is a NEW unique debug identity, was never installed, is NOT the final SKU, must not be handed to DS6 as the final package, and does not overwrite any formal/previous package. It preserves its identity in this delivery.
- Reusable final-APK checker designed and dry-run: scripts/verify_final_apk.py verifies ZIP/ABI/package/versionCode/certificate/inner assets against a frozen source app and emits three-way binding records; dry-run on the precheck APK PASS (PRECHECK-APK-VERIFY.json).

## 6. Recovery skeleton (Phase A item 6; nothing executed)

FACT (evidence RECOVERY-READINESS.json):

- Current formal release identity (read-only): F:/workspace/pi-mobile/pipocket/releases/pipocket-v1.4.4-reviewed-arm64-release.apk, sha256 ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7, 78,463,858 B; package com.pipocket.pipoc, versionCode 253, versionName 1.4.4, native-code arm64-v8a; signer cert sha256 450abf95a807d7e4d39fe6dc8dec8f37c60b7fe5402c2891c0df6c6f4310b556 (CN=PiPocket...).
- Signing material inventory read-only: release keystore sha256 03d10758...; app key.properties exists (sha256 f6a2e18a...), content not read.
- Version/assetVersion mapping requirements: formal candidate must be package com.pipocket.pipoc, versionCode > 253 for in-place upgrade, signed by certificate 450abf95..., with a unique engine assetVersion > 16 and > the provisional 17; never reuse a version number with different engine bytes. Rollback pair = current release APK (lower versionCode, same cert).
- Synthetic canary dataset created in the D tree (settings/auth/models/session canary, sk-faux values only, never user data) with file hashes recorded; swap procedure documented as an executable plan. Not executed: no device, no install, no uninstall, no data operation.
UNKNOWN: actual final signed candidate, final versionCode allocation, final assetVersion, and the real on-device failure-swap/recovery result; all require the leader-accepted final APK and the device phase.

## 7. DS2 dependency gate (Phase A item 1 continuation; pause point)

FACT: DS2-after-lead16-R4 is a worker delivery only. Its own OPEN-ITEMS.json still lists P9-MIDRUN-ACTIVATION OPEN (original fixture not run), P10-TOOL-MATRIX PARTIAL-12-OF-13 (lens_diagnostic_mark unmeasured), LSP-TSSERVER-STABILITY OPEN, P6-DEVICE-MEASUREMENTS PARTIAL; its DS5-FREEZE item explicitly asks leader/DS5 to accept candidate lens v4 and publish a new frozen identity. The dispatch README states no formal handoff/leader review was received.

Files that would enter a future DS2 receipt (from DS2-R4 patches/ and artifacts/):
- product patches (6): app/lib/engine_runtime_deps.dart, engine_service.dart, lens_assets.dart, session_manager.dart, workspace_manager.dart, workspace_paths.dart
- test patches (3): app/test/asset/ds2r4_lens_install_test.dart, app/test/logic/safe_owned_paths_test.dart, app/test/runtime/ds2r4_engine_heap_test.dart
- assets (2): lens-assets.tgz sha256 6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7 (13,594,771 B, 1,691 members per DS2), lens-assets-manifest.json sha256 7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d (241,878 B)
- candidate debug APK d3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81 (192,888,609 B) - only as evidence, not a final package

Gaps/conflicts to resolve before merge (owner in brackets):
1. Lens v4 asset bytes replace FINAL16 lens assets; requires its own lens version entry plus independent NOTICE/grammar closure check and an engine/lens identity publication [leader/DS-R review; DS2 for closure]. Conflict point: assetVersion/lens version allocation and the already-provisional engine asset17.
2. engine_service.dart / lens_assets.dart / workspace_paths.dart touch the same engine/asset paths that DS5 must freeze; merge must be a three-way source merge with per-file check/apply and after-images, and EngineService dual-channel env/settings helper/lens/debug-query must not be overwritten by the DS4 runtime bundle or powerline/common locks [DS5 after leader receipt].
3. DS2 P10 13-tool matrix 12/13 and P9 mid-run activation remain unclosed; they cannot be recorded as PASS/N/A by DS5 [DS2-R5].
4. DS2 candidate build used the same debug identity pattern; it is not a final SKU and cannot be used for device acceptance [DS6 after leader accepts DS5 final identity].
5. Windows reset Link.createSync errno1314 and FINAL16 host 2 failures/timeouts remain open on their own owners (DS2/DS1) [DS2/DS1].

DECISION (INFERENCE, stated as such): DS5 Phase A stops before any DS2 merge/final freeze/final build/recovery pairing. This is the dispatch's explicit dependency gate; the unblocked Phase A work is complete and delivered.

## 8. Environment ownership, no-touch boundaries, cleanup (Phase A items 19-22)

- FACT: every command ran through D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Run-DS5.cmd (which calls Use-ProjectTemp.cmd); TEMP/TMP/TMPDIR stayed D:/PiAndroidTemp/temp for current and child processes; all generated files live under the unique D task root.
- FACT: sealed inputs stayed read-only: FINAL16 source/APK, DS4 delivery, DS1 receipt, DS3 receipt, dispatch package, F:/workspace/pi-mobile sources, desktop .pi, other workers' TEMP/mirrors; nothing was moved, deleted or overwritten.
- FACT: no device commands (no adb/model/install/input/forward/run-as), no user auth.json or real credentials read, no OAuth, no paid model call, no network model request, no commit/publish.
- FACT: precheck builds used process-scoped env only; shared Gradle (F:/Gradle) and Android SDK were used read-only; the only writes outside the D task root are the delivery directory on F: (explicitly required) and the precheck APK/asset copies inside it.
- FACT: the D task root was archived to this delivery (source hashes, evidence, logs, scripts, patches, after-images, artifacts) and then removed; see CLEANUP.json for pre/post counts, exact path assertions, official native deletion method and post-delete re-read. Shared D:/PiAndroidTemp/temp transients from other processes were not touched.

## 9. Deliverable inventory and verification

See SHA256.json (not self-contained; excludes SHA256.json and DELIVERY-VALIDATION.json) and DELIVERY-VALIDATION.json (two independent reads of every delivered file). Key artifacts:

- after-images/pi-asset17-provisional.tgz (74b423ee...) - provisional engine asset, NOT final frozen SKU
- after-images/engine_manifest-asset17.json (9e9e4916...) - temporary assetVersion 17
- after-images/pipocket-local-modifications-asset17.json (2f9405c3...) - provenance with explicit provisional flag
- artifacts/pipocket-engine17-ds5precheck-debug.apk (11a781ea...) - isolated precheck debug package (new identity, never installed)
- patches/ds4/*.patch - received DS4 narrow patches (hashes in INPUTS.json)
- inputs/ds4-schema-documents-bundle-runtime.zip - received DS4 runtime bundle (ddbd6a22...)
- inputs/official-build/* - copies of the official build entry actually executed (sealed originals untouched)
- checks/*.json - all Phase A evidence; logs/* - raw stdout/stderr for every recorded operation; scripts/* - rerunnable increments
- OPERATIONS.jsonl - full argv/cwd/start/end/exit/raw-log paths for wrapper and nested operations (see RERUN.md for conventions)

## 10. Failure / UNKNOWN separation (no PASS inflation)

FAILURES observed during the run and how they were handled (FACT, details in logs/):
- Two early DS5 script reruns failed on our own tooling (list-vs-actual file count handling for npm directory members; bundle path prefix normalization in the repack reproduction). Both were fixed in the scripts; no product/asset byte was changed to make a check pass. The failed runs are kept in OPERATIONS.jsonl/logs.
- A first extraction attempt was interrupted by a tool timeout and left a partial tree; it was deleted and fully re-run (no evidence from the partial tree was used).

UNKNOWN / not executed (see OPEN-ITEMS.json for close conditions): final DS2 merge and freeze; final APK and signed recovery pair; device phase; DS1 host suite on patched engine; logic/runtime suites on final bytes; schema 9-item external-registry boundary; window reset; exact final assetVersion/versionCode allocation.

## 11. Reusable lessons for the leader (not written into long-term memory)

- INFERENCE: repack tooling must be proven by reproducing a known archive byte-for-byte before it is used on new input; doing so here caught two implementation bugs (path prefix and gzip/tar metadata handling) without producing a wrong asset.
- INFERENCE: builds/experiments that delete or replace shipped artifacts must restore the pristine input from the sealed archive at the start of every rerun; otherwise a rerun silently compares the rebuilt result against itself.
- INFERENCE: byte-identity between a worker's delivered bundle and DS5's rebuild is the cheapest way to inherit host evidence safely; state that inheritance explicitly instead of re-claiming execution.
