# Corrections to prior-round (DS2-after-lead16) evidence scope (DS2 R1)

Scope: the prior sealed delivery is not modified; this file only appends corrections required by the direct-closeout review and DS2-RECEIPT.md. No prior file is re-stamped.

## 1. Hidden old/staging readback (prior docs/ANDROID-EVIDENCE.md:28, REPORT.md:27)

Prior claim: the retained lens quarantine contained the three hidden residues .pipocket-lens-assets-old-111-1, -old-222-1, -staging-333-1.
Prior evidence: checks/ANDROID-RESET-2-QUAR.json read back only the two visible top-level entries plus lens-assets top level; it did not read the hidden dirs or their contents.
Correction: the hidden-residue retention claim is UNKNOWN, not FACT, until a raw find on the newest quarantine includes hidden entries and their file sha256.

What DS2 R1 did: it staged the same residue set plus hidden dirs and canaries on its own emulator/package and verified sha256: broken.js a0d1ce2c..., old-111 646aaf33..., old-222 b2b3e8cc..., staging-333 273a1761..., state.bin 74f81fe1..., user canary 03986dfb..., occupied plain ast-grep 20323a24... (checks/ANDROID-RESET-REPAIR.json). The fixed APK engine page in the installed+stopped state rendered only 连通性自检/启动引擎/强制重启 - no reset control - so the public reset tap was not reachable and this round also has no hidden-quarantine readback. Claim stays UNKNOWN; reproduction steps in docs/DS6-HANDOFF.md section B. No green claimed.

## 2. installedAt marker update (prior docs/ANDROID-EVIDENCE.md:41)

Prior claim: deleting pi-lens/dist/index.js then re-ensuring updated .installed.installedAt to 2026-11-05T19:45:13.585860Z.
Prior evidence: checks/ANDROID-LENS-REPAIR.json has afterRepair empty and marker still 2026-11-05T19:43:45.658400Z.
Correction: installedAt-update claim is UNKNOWN; the repair itself (file restored with correct hash) is separately supported, but the marker timestamp update was not read back. Required: .installed JSON read before/after repair (T2 > T1) + restored sha256. Open, owner DS6.

## 3. LENS-VERIFY.json internal ok:false vs REPORT 1678/1678 match

The sealed checks/LENS-VERIFY.json verify block has ok:false and all-missing/all-extra lists because it compared manifest keys without the package/ tar prefix. The 1678/1678 claim is supported by NPM-PROVENANCE.json assetMembers (1678/1678, missing=0, mismatch=0) and by this R1 extraction: lens-assets.tgz de3ce946... has exactly 1678 members and the manifest lists 1678 files. Treat the verify block as a script prefix-bug artifact; corrected check: checks/GRAMMAR-MAPPING.json + this note.

## 4. License statistics fields

Per DS2-RECEIPT.md, prior NATIVE-CLOSURE.json intermediate fields (compileSetCount=0, inquire both linked/notLinked, empty linkedNoText) are not inherited. R1 recomputes: compile set 217 from both build stderr logs; linked 67 unique crates with inquire-0.9.4 mapped via the 15-crate upstream set (0 unmapped); mapping uses only distribution paths + re-fetched upstream texts (checks/LICENSE-NATIVE-REVERIFY.json).