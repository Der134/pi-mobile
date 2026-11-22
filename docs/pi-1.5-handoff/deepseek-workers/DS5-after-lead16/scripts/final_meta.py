#!/usr/bin/env python
"""Package integrity, repo states, environment/ownership facts for the DS5 delivery."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

EV = TASKROOT / "evidence"
PKG = Path(r"D:\PiAndroidDispatch\pi-1.5-ds5-ds6-prep-20261106")
SHA = PKG / "SHA256.json"

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def git(repo, args, tag):
    r = run_op("git-" + tag, ["git", "-C", str(repo)] + args, timeout=120)
    out = Path(r["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    return {"exit": r["exit"], "stdout": out.strip(), "log": r["stdoutLog"]}

def main():
    result = {"classification": "FACT", "generatedAt": now_iso()}
    # 1. dispatch package integrity (66 listed files, excluding SHA256.json itself)
    doc = json.loads(SHA.read_text(encoding="utf-8"))
    listed = doc["files"]
    problems = []
    missing, mismatched = [], []
    for rel, want in listed.items():
        p = PKG / rel
        if not p.is_file():
            missing.append(rel)
            continue
        got = sha_file(p)
        if got != want:
            mismatched.append({"path": rel, "expected": want, "actual": got})
    result["dispatchPackage"] = {
        "path": str(PKG), "listedFiles": len(listed), "declaredFileCount": doc.get("fileCount"),
        "missing": missing, "mismatched": mismatched,
        "manifestSha256": sha_file(SHA),
        "verdict": "PASS" if not missing and not mismatched else "FAIL",
    }
    if missing or mismatched:
        problems.append("dispatch package integrity FAIL")
    # 2. repo states (read-only)
    repos = {}
    for name, path in [("root", Path(r"F:\workspace\pi-mobile")), ("app", Path(r"F:\workspace\pi-mobile\pipocket"))]:
        head = git(path, ["rev-parse", "HEAD"], "repo-head-" + name)
        status = git(path, ["status", "--porcelain"], "repo-status-" + name)
        repos[name] = {"path": str(path), "head": head["stdout"],
                       "porcelainLines": len(status["stdout"].splitlines()) if status["stdout"] else 0,
                       "headExit": head["exit"], "statusExit": status["exit"]}
    result["repos"] = repos
    # 3. read-only inputs actually used (hash again for delivery)
    inputs = {
        "candidateSourceZip": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\candidate-source.zip",
                               "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"),
        "baselineDebugApk": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\pipocket-engine16-lead-debug.apk",
                             "59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a"),
        "ds4BundleZip": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525\bundles\schema-documents-bundle-runtime.zip",
                         "ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87"),
        "ds4SourcePatch": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525\patches\product-source-schema-documents.patch",
                           "4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c"),
        "ds4RuntimePatch": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525\patches\product-runtime-modules-schema-documents.patch",
                            "631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc"),
        "officialBuildScript": (r"D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\build\build-current-runtime-bundle.mjs",
                                "14eb4c83a61b2fef9ad6ab678c02dbc064b44ae05e500c399324a6efddb251e4"),
        "officialOauthLoad": (r"D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\build\official-oauth-load.ts",
                              "8417cf2dea16b38f94ccb6c21ae1c4e6b4104370093c32b8dfe77747763b3f9c"),
        "safeBuildWrapper": (r"D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\build\run-safe-build-corrected.py",
                             "1876b689791446c4cb950e91162c48d69176eba432f0745c1abe7e5fb3a1d91b"),
        "ds1Entry": (r"D:\PiAndroidDispatch\pi-1.5-ds1-r4-receipt-20261106\files\entry\Run-IsolatedHostCase.ps1",
                     "7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80"),
        "asset16RepackSource": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\schema-nine-fix\candidate\app\assets\engine\pi.tgz",
                                "b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801"),
        "asset16BundleZip": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2\bundle-runtime-v2.zip",
                             "01df756020d5954e67077f0005b0a918f56db36f689ca28cada00735041491c2"),
        "asset16Provenance": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\LOCAL-PI-V2-PROVENANCE.json", None),
        "piMembersRef": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\PI-V2-FINAL-MEMBERS.json", None),
        "npmMembersRef": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\NPM-V2-MEMBERS.json", None),
        "schemaRef": (r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2\BUILD.json", None),
    }
    records = {}
    for name, (path, want) in inputs.items():
        p = Path(path)
        rec = {"path": path, "exists": p.is_file()}
        if p.is_file():
            rec.update({"sha256": sha_file(p), "bytes": p.stat().st_size})
            if want is not None:
                rec["expected"] = want
                rec["match"] = rec["sha256"] == want
                if not rec["match"]:
                    problems.append("input hash mismatch: " + name)
        records[name] = rec
    result["readOnlyInputs"] = records
    # 4. environment / capability record
    result["environment"] = {
        "entry": "D:\\PiAndroidDispatch\\pi-1.5-ds5-ds6-prep-20261106\\Run-DS5.cmd -> Use-ProjectTemp.cmd",
        "tempEnv": {k: os.environ.get(k) for k in ("TEMP", "TMP", "TMPDIR")},
        "workspaceRoot": os.environ.get("PI_ANDROID_WORKSPACE_ROOT"),
        "taskRoot": str(TASKROOT),
        "python": sys.executable, "pythonVersion": sys.version,
        "node": "D:/Programs/nodejs/node.exe", "nodeVersion": run_op("node-version", ["D:/Programs/nodejs/node.exe", "--version"])["stdoutLog"],
        "flutter": "F:/flutter-sdk/bin/flutter.bat",
        "androidSdk": "D:/Android/sdk", "jdk": "C:/Program Files/Java/jdk-22",
        "esbuild": "F:/Pi/node_modules/esbuild (0.28.2)",
        "modelRecord": {
            "visibleModelId": "deepseek-flash (harness runtime statement)",
            "suggestedByDispatch": "DeepSeek V4.1 Flash 1017 with thinking enabled if available",
            "thinkingSwitchOrLevel": "UNKNOWN - not exposed to this worker; not fabricated",
            "imageViewing": "harness exposes read_image; not exercised in DS5 Phase A (no screenshot steps); DS6 requires real visual capability",
            "toolsAvailable": ["shell (pwsh)", "read/write/edit files", "python", "node", "git", "flutter build toolchain", "zip/tar"],
        },
    }
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (EV / "PACKAGE-AND-ENV.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "dispatchPackage": {k: result["dispatchPackage"][k] for k in ("listedFiles", "missing", "mismatched", "verdict")},
                      "repos": repos, "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
