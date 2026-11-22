# DS5 Phase A plan and acceptance checks (as executed)

Goal: unblock all DS5 work that does not need DS2, produce independently checkable host/build/recovery-prep evidence for the FINAL16 + DS4 narrow increment, and stop at the DS2 dependency gate without claiming any final/release/device result.

| # | Step | Acceptance check (executed) | Result |
|---|---|---|---|
| A0 | Environment entry + package integrity | Verify-Environment.py PASS; dispatch SHA256.json 66/66 match | PASS |
| A1 | Verify FINAL16 source zip, ZIP safety, extract, fixed assets | full hash 7deca59b..., 622/622 files, 0 unsafe/0 links, assets 0b38/cb73/31df match | PASS |
| A2 | Extract pi/npm trees and verify every member against leader manifests | pi 6,422 files all match PI-V2-FINAL-MEMBERS; npm 15,529 files + 1,757 dirs all match NPM-V2-MEMBERS; npm CLI 11.19.0; six packages at fixed versions | PASS |
| A3 | Verify DS4 narrow increment and re-run official build entry | patch check/apply 0; after-images match; 43 schema inputs + 4 local modules preserved; negative preflight stops before bundle creation; official build exit 0; rebuilt 82 files byte-identical to DS4 ZIP | PASS |
| A4 | Independently verify DS4 source patch against official source archive | 4 before-images match, check/apply 0, 4 after-images match | PASS |
| A5 | Prove repack tooling by reproducing leader asset16 | b1d98f + BUNDLE-V2 bundle + 4 overlays -> 0b38ddf1... exact | PASS |
| A6 | Build provisional asset17 with DS4 increment | 74b423ee...; 6,422 members verified; deterministic rerun; manifest assetVersion 17 provisional | PASS |
| A7 | Isolated precheck debug build in own D mirror | pub get 0; dart analyze 0 No issues found; flutter build exit 0 Built build; APK 11a781ea...; package ...ds5precheck.debug; arm64; debug cert | PASS |
| A8 | Verify APK internals and final-checker dry run | inner pi.tgz=asset17, npm.tgz=asset16, manifest 17, lens unchanged; ZIP clean; NOTICE present; verifier PASS | PASS |
| A9 | Host entries on APK-inner bytes | real cli.js --version 1.5.0 / --help 0; npm CLI 11.19.0; six package metadata load; no model/auth/network | PASS |
| A10 | Recovery skeleton and read-only release identity | release v1.4.4-reviewed ca0176..., vc253, cert 450abf...; keystore/key.properties presence only; version mapping + synthetic canary; not executed | READY-WITH-OPEN-ITEMS |
| A11 | DS2 gate review and pause | DS2 files/gaps/owners listed; no merge, no freeze, no final build | PAUSED BY GATE |
| A12 | Durable archive, delivery hash double-read, D root cleanup | delivery SHA256.json + DELIVERY-VALIDATION.json; CLEANUP.json; re-read absent | PASS |

Not in plan by design (deferred with owners in OPEN-ITEMS.json): final freeze/build, formal recovery pairing, device phase, DS1 host suite re-run, full logic/runtime suites on final bytes, schema external-registry boundary.

Rerun notes: see RERUN.md. The numbered scripts under scripts/ are the increments; they assert expected input hashes and fail before changing anything if an input is not the sealed one.
