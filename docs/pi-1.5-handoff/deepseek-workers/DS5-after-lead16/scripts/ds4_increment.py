#!/usr/bin/env python
"""DS4 narrow increment: verify delivered patches/bundle, apply to isolated asset16 tree,
re-run the official build entry, and compare bytes.

Evidence out: <taskroot>/evidence/DS4-INCREMENT.json
"""
import hashlib
import io
import json
import os
import shutil
import tarfile
import zipfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

WORK = TASKROOT / "work"
EV = TASKROOT / "evidence"
DST = "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS4-after-lead16-R1\\run2-20261106-0525"
BUILD_SRC = Path(r"D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\build")
PI_APK = WORK / "asset16-pi" / "pi-apk"
REL = {
    "bundleZip": (DST + "\\bundles\\schema-documents-bundle-runtime.zip", "ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87"),
    "sourcePatch": (DST + "\\patches\\product-source-schema-documents.patch", "4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c"),
    "runtimePatch": (DST + "\\patches\\product-runtime-modules-schema-documents.patch", "631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc"),
    "assembly": (DST + "\\checks\\ASSEMBLY.json", None),
    "bundleDelivery": (DST + "\\bundles\\BUNDLE-DELIVERY.json", None),
    "patchedBuild": (DST + "\\checks\\PATCHED-BUILD.json", None),
    "baselineBuild": (DST + "\\checks\\BASELINE-BUILD.json", None),
    "officialBuildScript": (str(BUILD_SRC / "build-current-runtime-bundle.mjs"), "14eb4c83a61b2fef9ad6ab678c02dbc064b44ae05e500c399324a6efddb251e4"),
    "officialOauthLoad": (str(BUILD_SRC / "official-oauth-load.ts"), "8417cf2dea16b38f94ccb6c21ae1c4e6b4104370093c32b8dfe77747763b3f9c"),
    "safeBuild": (str(BUILD_SRC / "run-safe-build-corrected.py"), "1876b689791446c4cb950e91162c48d69176eba432f0745c1abe7e5fb3a1d91b"),
}
SCHEMA_REF = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2\BUILD.json")
PI_MEMBERS = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\PI-V2-FINAL-MEMBERS.json")
ESBUILD = "F:/Pi/node_modules/esbuild"
NODE = "D:/Programs/nodejs/node.exe"

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def bundle_map(root):
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            out[p.relative_to(root).as_posix()] = {"sha256": sha_file(p), "bytes": p.stat().st_size}
    return out

def main():
    problems = []
    result = {"classification": "FACT", "generatedAt": now_iso(), "scope": "DS4-after-lead16-R1 run2 narrow increment over FINAL16 asset16"}
    EV.mkdir(parents=True, exist_ok=True)
    # 0. copy read-only inputs into our own tree (originals untouched)
    inp = WORK / "ds4-input"
    (inp / "patches").mkdir(parents=True, exist_ok=True)
    (inp / "bundles").mkdir(parents=True, exist_ok=True)
    (inp / "checks").mkdir(parents=True, exist_ok=True)
    (WORK / "build").mkdir(parents=True, exist_ok=True)
    copies = {}
    plan = {
        "patches": ["sourcePatch", "runtimePatch"],
        "bundles": ["bundleZip", "bundleDelivery"],
        "checks": ["assembly", "patchedBuild", "baselineBuild"],
    }
    for sub, keys in plan.items():
        for k in keys:
            src, want = REL[k]
            target = inp / sub / Path(src).name
            data = Path(src).read_bytes()
            target.write_bytes(data)
            copies[k] = {"source": src, "copy": str(target), "sha256": sha_bytes(data), "bytes": len(data),
                         "expected": want, "match": (want is None or sha_bytes(data) == want)}
            if want is not None and sha_bytes(data) != want:
                problems.append("input %s sha256 mismatch" % k)
    buildcopy = {}
    for k in ("officialBuildScript", "officialOauthLoad", "safeBuild"):
        src, want = REL[k]
        target = WORK / "build" / Path(src).name
        data = Path(src).read_bytes()
        target.write_bytes(data)
        buildcopy[k] = {"source": src, "copy": str(target), "sha256": sha_bytes(data), "expected": want,
                        "match": sha_bytes(data) == want}
        if sha_bytes(data) != want:
            problems.append("build input %s sha256 mismatch" % k)
    result["inputs"] = {"readOnlyCopies": copies, "officialBuildCopies": buildcopy}

    # 1. bundle zip identity and members
    zip_path = inp / "bundles" / "schema-documents-bundle-runtime.zip"
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        bad = z.testzip()
        contents = {}
        for n in names:
            data = z.read(n)
            contents[n] = {"sha256": sha_bytes(data), "bytes": len(data)}
    delivery = json.loads((inp / "bundles" / "BUNDLE-DELIVERY.json").read_text(encoding="utf-8"))
    after = delivery.get("afterFiles") or delivery.get("afterBundleFiles") or {}
    zip_info = {
        "sha256": sha_file(zip_path), "bytes": zip_path.stat().st_size,
        "members": len(names), "testzip": "clean" if bad is None else "BAD:" + str(bad),
        "naming": "bundle-root-relative (chunks/..., cli.js, ...); members are placed at pi-apk/dist/bundle/<name>",
        "deliveryMapEntries": len(after),
        "deliveryMapMatch": all(contents.get(n, {}).get("sha256") == h for n, h in after.items()) and len(after) == len(names),
        "cliLauncher": contents.get("dist/bundle/cli.js"),
        "memberHashes": contents,
    }
    if zip_info["sha256"] != REL["bundleZip"][1]:
        problems.append("bundle zip sha256 mismatch")
    if zip_info["members"] != 82:
        problems.append("bundle zip members %d != 82" % zip_info["members"])
    if bad is not None:
        problems.append("bundle zip testzip bad")
    if not zip_info["deliveryMapMatch"]:
        problems.append("bundle members do not match BUNDLE-DELIVERY afterBundleFiles")
    result["bundleArchive"] = {k: v for k, v in zip_info.items() if k != "memberHashes"}

    # 1.5 restore the pristine asset16 bundle from the source pi.tgz (idempotent reruns must not
    # observe a previously rebuilt bundle; the official build deletes/replaces dist/bundle).
    src_tgz = TASKROOT / "source" / "app" / "assets" / "engine" / "pi.tgz"
    asset16_bundle = PI_APK / "dist" / "bundle"
    if asset16_bundle.exists():
        shutil.rmtree(asset16_bundle)
    restored = []
    with tarfile.open(src_tgz) as t:
        for member in t.getmembers():
            if member.isfile() and member.name.startswith("pi-apk/dist/bundle/"):
                target = PI_APK / member.name[len("pi-apk/"):]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(t.extractfile(member).read())
                restored.append(member.name)
    before = bundle_map(asset16_bundle)
    result["asset16BundleRestored"] = {"files": len(restored), "from": str(src_tgz),
                                       "cliLauncherSha256": before.get("cli.js", {}).get("sha256"),
                                       "matchesExpected82": len(restored) == 82}
    new = dict(contents)
    assembly = json.loads((inp / "checks" / "ASSEMBLY.json").read_text(encoding="utf-8"))
    exp_changed = set(assembly["bundle"]["changed"])
    exp_removed = set(assembly["bundle"]["removed"])
    changed = sorted(n for n in set(before) & set(new) if before[n]["sha256"] != new[n]["sha256"])
    removed = sorted(set(before) - set(new))
    added = sorted(set(new) - set(before))
    bucket = {
        "asset16Files": len(before), "newFiles": len(new),
        "changed": changed, "removed": removed, "added": added,
        "assemblyChangedSetDescription": "DS4 assembly 'changed' list = 3 rebuilt-in-place files + 5 renamed chunk additions",
        "changedMatchesAssembly": (set(changed) | set(added)) == set(exp_changed) and len(set(changed) | set(added)) == len(exp_changed),
        "removedMatchesAssembly": removed == sorted(exp_removed),
        "changedPlusAdded": sorted(set(changed) | set(added)),
        "assemblyChanged": sorted(exp_changed),
        "cliLauncherUnchanged": before.get("cli.js", {}).get("sha256") == new.get("cli.js", {}).get("sha256"),
        "cliLauncherSha256": new.get("cli.js", {}).get("sha256"),
        "expectedCliLauncher": "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774",
        "asset16BundleFilesActual": len(before), "newBundleFilesActual": len(new),
    }
    result["bundleDiffVsAsset16"] = bucket
    result["asset16BundleRestored"]["filesAfterRestore"] = len(before)
    if (set(changed) | set(added)) != set(exp_changed):
        problems.append("changed+added bundle members mismatch: %r" % sorted(set(changed) | set(added)))
    if removed != sorted(exp_removed):
        problems.append("removed bundle members mismatch: %r" % removed)
    if bucket["cliLauncherSha256"] != bucket["expectedCliLauncher"]:
        problems.append("cli launcher sha mismatch")
    # compare DS4 after-images bundle to delivered zip bytes
    after_img = DST + "\\after-images\\bundle"
    after_map = {}
    for p in sorted(Path(after_img).rglob("*")):
        if p.is_file():
            after_map[p.relative_to(after_img).as_posix()] = sha_file(p)
    result["afterImagesBundle"] = {
        "files": len(after_map),
        "matchesZip": after_map == {n: v["sha256"] for n, v in new.items()},
        "mismatches": sorted(k for k in set(after_map) | set(new)
                             if after_map.get(k) != new.get(k, {}).get("sha256")),
    }
    if not result["afterImagesBundle"]["matchesZip"]:
        problems.append("after-images bundle does not match delivered zip")

    # 3. 43 schema build inputs + 4 local modifications in asset16 tree
    schema_ref = json.loads(SCHEMA_REF.read_text(encoding="utf-8"))["schemaInputs"]
    pi_members = json.loads(PI_MEMBERS.read_text(encoding="utf-8"))
    schema_check = {}
    for relp in schema_ref:
        p = PI_APK / relp
        actual = sha_file(p) if p.is_file() else None
        ref = pi_members.get("pi-apk/" + relp, {}).get("sha256")
        schema_check[relp] = {"actual": actual, "asset16Reference": ref, "match": actual == ref}
    result["schemaInputs"] = {
        "count": len(schema_ref),
        "allMatchAsset16Reference": all(v["match"] for v in schema_check.values()),
        "files": schema_check,
    }
    if not result["schemaInputs"]["allMatchAsset16Reference"]:
        problems.append("43 schema inputs do not match asset16 reference")
    local_expected = assembly["localModificationsPreserved"]
    local_check = {}
    for relp, meta in local_expected.items():
        actual = sha_file(PI_APK / meta["actualPath"])
        local_check[meta["actualPath"]] = {"expected": meta["expected"], "actual": actual, "match": actual == meta["expected"]}
    result["localModificationsBeforePatch"] = local_check
    if not all(v["match"] for v in local_check.values()):
        problems.append("4 local modification modules mismatch")

    # 4. apply runtime patch (check then apply); idempotent rerun restores first
    patch = inp / "patches" / "product-runtime-modules-schema-documents.patch"
    after_expected_early = assembly["afterImages"]["runtime"]
    already = all(sha_file(PI_APK / relp) == meta["after"] for relp, meta in after_expected_early.items())
    restore = None
    if already:
        restore = run_op("git-apply-reverse-runtime-patch", ["git", "-c", "core.autocrlf=false", "apply", "-R", str(patch)], cwd=str(PI_APK))
        if restore["exit"] != 0:
            problems.append("reverse apply exit %d" % restore["exit"])
    check = run_op("git-apply-check-runtime-patch", ["git", "-c", "core.autocrlf=false", "apply", "--check", str(patch)], cwd=str(PI_APK))
    apply = run_op("git-apply-runtime-patch", ["git", "-c", "core.autocrlf=false", "apply", str(patch)], cwd=str(PI_APK))
    after_expected = assembly["afterImages"]["runtime"]
    after_check = {}
    for relp, meta in after_expected.items():
        p = PI_APK / relp
        actual = sha_file(p) if p.is_file() else None
        after_check[relp] = {"before": meta["before"], "expectedAfter": meta["after"], "actualAfter": actual, "match": actual == meta["after"]}
    result["runtimePatch"] = {"checkExit": check["exit"], "applyExit": apply["exit"],
                              "restoredBeforeReapply": already, "restoreExit": (restore["exit"] if restore else None),
                              "checkLog": check["stdoutLog"] + " | " + check["stderrLog"],
                              "applyLog": apply["stdoutLog"] + " | " + apply["stderrLog"],
                              "afterImages": after_check}
    if check["exit"] != 0:
        problems.append("runtime patch --check exit %d" % check["exit"])
    if apply["exit"] != 0:
        problems.append("runtime patch apply exit %d" % apply["exit"])
    if not all(v["match"] for v in after_check.values()):
        problems.append("runtime patch after-image mismatch")
    for relp, meta in local_check.items():
        if sha_file(PI_APK / relp) != meta["expected"]:
            problems.append("local modification changed by patch: " + relp)
    result["localModificationsAfterPatch"] = {v["actualPath"]: (sha_file(PI_APK / v["actualPath"]) == v["expected"]) for v in local_expected.values()}

    # 5. official build entry: negative preflight then real build
    safe_build = WORK / "build" / "run-safe-build-corrected.py"
    empty = WORK / "build" / "empty-apk"
    empty.mkdir(parents=True, exist_ok=True)
    negative = run_op("official-build-preflight-negative", [sys.executable, "-X", "utf8", "-B", str(safe_build), str(empty), ESBUILD], cwd=str(WORK / "build"))
    preflight = json.loads((WORK / "build" / "PREFLIGHT-LATEST.json").read_text(encoding="utf-8"))
    negative_ok = negative["exit"] == 1 and not (empty / "dist" / "bundle").exists() and len(preflight.get("missing", [])) > 0
    result["preflightNegative"] = {"exit": negative["exit"], "missingCount": len(preflight.get("missing", [])),
                                   "missing": preflight.get("missing", []),
                                   "bundleDirCreated": (empty / "dist" / "bundle").exists(),
                                   "stdoutTail": open(negative["stdoutLog"], encoding="utf-8", errors="replace").read()[-300:],
                                   "verdict": "PASS" if negative_ok else "FAIL"}
    if not negative_ok:
        problems.append("preflight negative test not as expected")
    build = run_op("official-build-runtime-bundle", [sys.executable, "-X", "utf8", "-B", str(safe_build), str(PI_APK), ESBUILD], cwd=str(WORK / "build"), timeout=1800)
    build_stdout = Path(build["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    built_bundle = PI_APK / "dist" / "bundle"
    built_map = bundle_map(built_bundle)
    built = {n: built_map[n]["sha256"] for n in built_map}
    wanted = {n: v["sha256"] for n, v in new.items()}
    metafile = WORK / "build" / "BUILD-METAFILES.json"
    result["officialBuild"] = {
        "exit": build["exit"],
        "durationSeconds": build["durationSeconds"],
        "stdoutLog": build["stdoutLog"], "stderrLog": build["stderrLog"],
        "builtMessage": [ln for ln in build_stdout.splitlines() if ln.startswith("Built ")],
        "builtFiles": len(built_map),
        "bundleMatchesDeliveredZip": built == wanted,
        "mismatches": sorted(n for n in set(built) | set(wanted) if built.get(n) != wanted.get(n)),
        "metafileExists": metafile.is_file(),
        "metafileSha256": sha_file(metafile) if metafile.is_file() else None,
        "metafileInputs": None,
    }
    if metafile.is_file():
        meta = json.loads(metafile.read_text(encoding="utf-8"))
        result["officialBuild"]["metafileInputs"] = len(meta[0].get("inputs", {})) if isinstance(meta, list) and meta else None
    if build["exit"] != 0:
        problems.append("official build exit %d" % build["exit"])
    if built != wanted:
        problems.append("rebuilt bundle != delivered DS4 bundle zip")
    if len(built_map) != 82:
        problems.append("rebuilt bundle files %d != 82" % len(built_map))
    # local modules + schema inputs after build
    result["localModificationsAfterBuild"] = {v["actualPath"]: (sha_file(PI_APK / v["actualPath"]) == v["expected"]) for v in local_expected.values()}
    result["schemaInputsAfterBuild"] = {relp: (sha_file(PI_APK / relp) == v["asset16Reference"]) for relp, v in schema_check.items()}
    if not all(result["localModificationsAfterBuild"].values()):
        problems.append("local modifications changed after build")
    if not all(result["schemaInputsAfterBuild"].values()):
        problems.append("schema inputs changed after build")
    # source patch check against official source tree (check-only; apply handled in separate step later)
    src_patch = inp / "patches" / "product-source-schema-documents.patch"
    official_src = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\C1-R4\archives\pi-official.tgz")
    result["officialSourceArchive"] = {"path": str(official_src), "exists": official_src.is_file(),
                                       "sha256": sha_file(official_src) if official_src.is_file() else None,
                                       "expected": "1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3"}
    result["sourcePatchFile"] = {"path": str(src_patch), "sha256": sha_file(src_patch),
                                 "expected": REL["sourcePatch"][1], "match": sha_file(src_patch) == REL["sourcePatch"][1]}
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (EV / "DS4-INCREMENT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "bundle": {k: result["bundleArchive"][k] for k in ("sha256", "members", "testzip", "deliveryMapMatch")},
                      "diff": {k: result["bundleDiffVsAsset16"][k] for k in ("asset16Files", "newFiles", "changedMatchesAssembly", "removedMatchesAssembly", "cliLauncherSha256")},
                      "patch": {"checkExit": check["exit"], "applyExit": apply["exit"], "afterAllMatch": all(v["match"] for v in after_check.values())},
                      "preflight": result["preflightNegative"]["verdict"],
                      "build": {k: result["officialBuild"][k] for k in ("exit", "builtFiles", "bundleMatchesDeliveredZip", "builtMessage")},
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
