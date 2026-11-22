# DS5 Phase A rerun guide

This delivery contains rerunnable increments and raw evidence. Reruns must preserve every assertion, expected hash and safety gate; adapt only paths.

## 1. Environment

1. Start every command through the DS5 dispatch entry: D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Run-DS5.cmd (it calls F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd; TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp, PI_ANDROID_WORKSPACE_ROOT=D:/PiAndroidTemp/workspaces).
2. First run: Run-DS5.cmd F:/Program Files/Python314/python.exe -X utf8 -B D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Verify-Environment.py
3. Create a fresh unique task root: D:/PiAndroidTemp/workspaces/DS5-<nonce> and copy this delivery scripts/ into <root>/tools/ (the scripts derive their task root as the parent of tools/).
4. Required toolchain: python 3.14.x (F:/Program Files/Python314/python.exe), node v24.21 (D:/Programs/nodejs/node.exe), esbuild 0.28.2 (F:/Pi/node_modules/esbuild), Flutter F:/flutter-sdk, Android SDK D:/Android/sdk (platforms 35/36/37, build-tools 36.0.0), JDK22 C:/Program Files/Java/jdk-22, GRADLE_USER_HOME F:/Gradle, PUB_CACHE C:/Users/12648/AppData/Local/Pub/Cache.

## 2. Adapt (paths only)

Scripts contain the original absolute paths as constants. For a rerun, change only:
- TASKROOT / WORK / EV constants to the new unique task root;
- read-only input paths if the sealed handoff moves (hashes must stay the same);
- OUTPUT delivery path in finalize_delivery.py (only when intentionally producing a new delivery).
Do NOT change: expected SHA256 values, member counts, after-image hashes, 120 s host-case limit semantics, provisional assetVersion 17 marker, device/model/auth prohibitions.

## 3. Order and expected results

| Order | Script | Expected |
|---|---|---|
| 1 | scripts/verify_source_zip.py | candidate-source.zip 7deca59b...; 622 members; ZIP clean; 0 unsafe; extracts source/; assets pi 0b38ddf1..., npm cb7359b4..., manifest 31dfc95e... |
| 2 | scripts/extract_and_verify_assets.py | 6,422 pi files + 17,286 npm tar entries extracted |
| 3 | scripts/verify_engine_members.py | pi 6,422/6,422 and npm 15,529 files + 1,757 dirs match leader manifests; npm CLI 11.19.0; six packages fixed versions |
| 4 | scripts/ds4_increment.py | DS4 zip ddbd6a22... 82 members; patch check/apply 0; after-images match; 43 schema + 4 local modules preserved; negative preflight exit 1 with no bundle created; official build exit 0; rebuilt 82 files byte-identical to DS4 ZIP |
| 5 | scripts/ds4_source_patch.py | official pi source 1015146c...; before-images match; check/apply 0; 4 after-images match |
| 6 | scripts/repack_asset17.py | baseline reproduction equals 0b38ddf1...; asset17 74b423ee... 15,064,769 B; 6,422 members verified; deterministic rerun; manifest 9e9e4916... |
| 7 | scripts/precheck_build.py | pub get 0; dart analyze 0 No issues found; flutter build exit 0 Built build; APK 11a781ea... package com.pipocket.pipoc.ds5precheck.debug, versionCode 253, arm64, debug cert b6cde0ba... |
| 8 | scripts/verify_final_apk.py --apk <precheck apk> ... | PASS; inner pi.tgz=asset17, npm.tgz=asset16, manifest 17, lens unchanged; three-way binding equal |
| 9 | scripts/host_smoke.py | APK-inner extraction 6,422/15,529; cli.js --version 1.5.0, --help 0; npm CLI 11.19.0; six package metadata load |
| 10 | scripts/recovery_skeleton.py | READY-WITH-OPEN-ITEMS; release v1.4.4-reviewed ca0176ef..., vc253, cert 450abf95...; version mapping; synthetic canary |
| 11 | scripts/final_meta.py | dispatch package 66/66 match; repo states; read-only input hashes |
| 12 | scripts/finalize_delivery.py --stage / --hash | stage delivery; SHA256.json + DELIVERY-VALIDATION.json double-read PASS |

Notes:
- Step 4 official build deletes and rebuilds <pi-apk>/dist/bundle inside the isolated tree; the script first restores the pristine asset16 bundle from the sealed source pi.tgz. Never run that build against a shared tree.
- Step 6 baseline reproduction needs the sealed asset16 repack inputs (b1d98f source, BUNDLE-V2 bundle 01df7560..., 4 overlay modules, LOCAL-PI-V2-PROVENANCE.json); their paths are in INPUTS.json.
- Step 7 builds a new unique debug identity; if rerun with the same nonce the package identity is the same and must not be installed anywhere by DS5.
- All scripts append records to <root>/OPERATIONS.jsonl and raw stdout/stderr to <root>/evidence/logs/.

## 4. Explicit non-goals

No device commands, no install, no formal package replacement, no user auth/config reading, no OAuth, no paid/model network calls, no commits or publishing. Final freeze/build/recovery pairing and device phase remain behind the DS2/leader gate (OPEN-ITEMS.json).
