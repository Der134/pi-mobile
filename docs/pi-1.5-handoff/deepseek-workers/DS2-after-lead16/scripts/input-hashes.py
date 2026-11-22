
import hashlib, json, os
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/INPUT-HASHES.json"
files = {
 "candidateZip": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip",
 "final16Apk": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk",
 "ds2R2Manifest": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/SHA256.json",
 "ds2DirectPatch": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/patches/ds2-direct-vs-r2.patch",
 "ds2PatchVerification": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/PATCH-VERIFICATION.json",
 "ds2ReplayDoc": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/REPLAY.md",
 "astGrepSourceTar": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/ast-grep-0.51.0-source.tar",
 "astGrepCargoLock": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/Cargo.lock",
 "astGrepBuild1": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/artifacts/ast-grep-build-1",
 "astGrepBuild2": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/artifacts/ast-grep-build-2",
 "astGrepApkArtifact": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/artifacts/libast_grep-apk.so",
 "upstreamNotices15": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/upstream-notices.json",
 "missingCrateSources": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/missing-crate-sources.json",
 "workspaceLicenseMapping": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/workspace-license-mapping.json",
 "final16ResetResult": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/reset-RESULT.json",
 "validationLinuxTooling": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/VALIDATION/LINUX-TOOLING.json",
 "ds2LicenseNotice": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/NOTICE.md",
 "ds2NpmJson": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/npm.json",
 "ds2CratesJson": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/crates.json",
 "ds2CrateLicenseMap": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/crate-license-map.json",
 "ds2PiLensPatch": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/pi-lens-android.patch",
 "c2OfflineRegistryTar": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/cargo-offline-registry.tar",
 "c2C3Interface": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/C3-INTERFACE.md",
 "c2ToolMatrix": r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/TOOL_MATRIX.md",
}
res = {"at": "2026-11-06", "files": []}
for k, p in files.items():
    if not os.path.isfile(p):
        res["files"].append({"key": k, "path": p, "error": "missing"}); continue
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    res["files"].append({"key": k, "path": p, "bytes": os.path.getsize(p), "sha256": h.hexdigest()})
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
for r in res["files"]:
    print(r.get("key"), r.get("bytes"), (r.get("sha256") or r.get("error"))[:20])
