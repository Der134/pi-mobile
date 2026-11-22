#!/usr/bin/env python
"""Stage and hash the DS5 Phase A delivery.

Modes:
  finalize_delivery.py --stage   create delivery tree and copy durable evidence
  finalize_delivery.py --hash    write SHA256.json + DELIVERY-VALIDATION.json (double read)
"""
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS5-after-lead16")
EV = TASKROOT / "evidence"
WORK = TASKROOT / "work"

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def copytree(src, dst):
    dst.mkdir(parents=True, exist_ok=True)
    copied = 0
    for p in sorted(src.rglob("*")):
        if p.is_file():
            target = dst / p.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
            copied += 1
    return copied

def stage():
    if DELIVERY.exists():
        raise SystemExit("delivery dir already exists, refusing to overwrite: " + str(DELIVERY))
    dirs = {k: DELIVERY / k for k in ["checks", "logs", "scripts", "patches", "after-images", "artifacts", "inputs"]}
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    summary = {}
    # evidence JSONs + source manifest -> checks/
    n = 0
    for p in sorted(EV.glob("*.json")):
        shutil.copyfile(p, dirs["checks"] / p.name)
        n += 1
    shutil.copyfile(EV / "SOURCE-MANIFEST.tsv", dirs["checks"] / "SOURCE-MANIFEST.tsv")
    summary["checks"] = n + 1
    # logs
    summary["logs"] = copytree(EV / "logs", dirs["logs"])
    # our scripts
    summary["scripts"] = copytree(TASKROOT / "tools", dirs["scripts"])
    # DS4 patches + bundle + evidence copies
    (dirs["patches"] / "ds4").mkdir(parents=True, exist_ok=True)
    for p in (WORK / "ds4-input" / "patches").glob("*.patch"):
        shutil.copyfile(p, dirs["patches"] / "ds4" / p.name)
    (dirs["inputs"] / "ds4-evidence").mkdir(parents=True, exist_ok=True)
    for p in (WORK / "ds4-input" / "checks").glob("*.json"):
        shutil.copyfile(p, dirs["inputs"] / "ds4-evidence" / p.name)
    shutil.copyfile(WORK / "ds4-input" / "bundles" / "BUNDLE-DELIVERY.json", dirs["inputs"] / "ds4-evidence" / "BUNDLE-DELIVERY.json")
    shutil.copyfile(WORK / "ds4-input" / "bundles" / "schema-documents-bundle-runtime.zip", dirs["inputs"] / "ds4-schema-documents-bundle-runtime.zip")
    # provisional asset17 after-images
    shutil.copyfile(WORK / "repack" / "pi.tgz", dirs["after-images"] / "pi-asset17-provisional.tgz")
    shutil.copyfile(WORK / "repack" / "engine_manifest.json", dirs["after-images"] / "engine_manifest-asset17.json")
    shutil.copyfile(WORK / "repack" / "asset17-extract" / "pi-apk" / "pipocket-local-modifications.json",
                    dirs["after-images"] / "pipocket-local-modifications-asset17.json")
    # official build entry copies (read-only dispatch inputs, copied for reruns)
    (dirs["inputs"] / "official-build").mkdir(parents=True, exist_ok=True)
    for name in ["build-current-runtime-bundle.mjs", "official-oauth-load.ts", "run-safe-build-corrected.py",
                 "BUILD-METAFILES.json", "PREFLIGHT-LATEST.json"]:
        p = WORK / "build" / name
        if p.is_file():
            shutil.copyfile(p, dirs["inputs"] / "official-build" / name)
    summary["officialBuildCopies"] = len(list((dirs["inputs"] / "official-build").glob("*")))
    # precheck APK artifact
    apk = WORK / "precheck" / "artifact" / "pipocket-engine17-ds5precheck-debug.apk"
    shutil.copyfile(apk, dirs["artifacts"] / apk.name)
    # operations + ledger
    shutil.copyfile(TASKROOT / "OPERATIONS.jsonl", DELIVERY / "OPERATIONS.jsonl")
    if (TASKROOT / ".ds-ledger.tsv").is_file():
        shutil.copyfile(TASKROOT / ".ds-ledger.tsv", DELIVERY / "LEDGER.tsv")
    summary["operationsLines"] = len((DELIVERY / "OPERATIONS.jsonl").read_text(encoding="utf-8").splitlines())
    summary["apkBytes"] = apk.stat().st_size
    (DELIVERY / "STAGING.json").write_text(json.dumps({
        "classification": "FACT", "generatedAt": now_iso(), "delivery": str(DELIVERY),
        "counts": summary,
        "afterImages": {
            "piAsset17Sha256": sha_file(dirs["after-images"] / "pi-asset17-provisional.tgz"),
            "piAsset17Bytes": (dirs["after-images"] / "pi-asset17-provisional.tgz").stat().st_size,
            "engineManifestSha256": sha_file(dirs["after-images"] / "engine_manifest-asset17.json"),
            "provenanceSha256": sha_file(dirs["after-images"] / "pipocket-local-modifications-asset17.json"),
        },
        "artifact": {"name": apk.name, "sha256": sha_file(DELIVERY / "artifacts" / apk.name),
                     "bytes": (DELIVERY / "artifacts" / apk.name).stat().st_size},
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"mode": "stage", "delivery": str(DELIVERY), "counts": summary}, ensure_ascii=False, indent=2))
    return 0

def hash_mode():
    files = sorted(p for p in DELIVERY.rglob("*") if p.is_file() and p.name not in ("SHA256.json", "DELIVERY-VALIDATION.json"))
    records = {}
    for p in files:
        rel = p.relative_to(DELIVERY).as_posix()
        records[rel] = {"sha256": sha_file(p), "bytes": p.stat().st_size}
    manifest = {"algorithm": "SHA256", "generatedAt": now_iso(),
                "delivery": str(DELIVERY), "scope": "not self-contained: excludes SHA256.json and DELIVERY-VALIDATION.json",
                "fileCount": len(records), "files": records}
    (DELIVERY / "SHA256.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # double read verification of every file (two independent reads)
    bad = []
    for iteration in (1, 2):
        for rel, meta in records.items():
            p = DELIVERY / rel
            got = sha_file(p)
            if got != meta["sha256"] or p.stat().st_size != meta["bytes"]:
                bad.append({"iteration": iteration, "path": rel, "expected": meta["sha256"], "actual": got})
    # integrity checks on the two large binary artifacts plus path-safety sweep
    import zipfile, tarfile
    artifact_checks = {}
    apk = DELIVERY / "artifacts" / "pipocket-engine17-ds5precheck-debug.apk"
    if apk.is_file():
        with zipfile.ZipFile(apk) as z:
            artifact_checks["precheckApk"] = {"zipTest": "clean" if z.testzip() is None else "BAD",
                                              "members": len(z.namelist()), "bytes": apk.stat().st_size}
    pi = DELIVERY / "after-images" / "pi-asset17-provisional.tgz"
    if pi.is_file():
        with tarfile.open(pi) as t:
            members = t.getmembers()
            unsafe = [m.name for m in members if m.name.startswith("/") or ".." in m.name.split("/") or m.issym() or m.islnk()]
            files = [m for m in members if m.isfile()]
            artifact_checks["piAsset17"] = {"tarMembers": len(members), "files": len(files),
                                            "unsafeMembers": unsafe[:5], "gzipReadable": True,
                                            "bytes": pi.stat().st_size}
    symlinks = [str(q) for q in DELIVERY.rglob("*") if q.is_symlink()]
    absolute_members = []
    validation = {"classification": "FACT", "generatedAt": now_iso(), "fileCount": len(records),
                  "doubleReadMismatches": bad, "sha256Manifest": str(DELIVERY / "SHA256.json"),
                  "sha256ManifestSha256": sha_file(DELIVERY / "SHA256.json"),
                  "artifactChecks": artifact_checks,
                  "deliverySymlinks": symlinks,
                  "verdict": "PASS" if not bad and not symlinks and all(a.get("zipTest", "clean") == "clean" and not a.get("unsafeMembers") for a in artifact_checks.values()) else "FAIL"}
    (DELIVERY / "DELIVERY-VALIDATION.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"mode": "hash", "fileCount": len(records), "mismatches": len(bad),
                      "sha256ManifestSha256": validation["sha256ManifestSha256"], "verdict": validation["verdict"]},
                     ensure_ascii=False, indent=2))
    return 0 if not bad else 1

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "--stage":
        return stage()
    if mode == "--hash":
        return hash_mode()
    print("usage: finalize_delivery.py --stage|--hash", file=sys.stderr)
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
