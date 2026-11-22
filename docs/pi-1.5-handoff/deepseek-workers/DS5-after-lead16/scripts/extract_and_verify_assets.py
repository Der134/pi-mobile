#!/usr/bin/env python
"""Extract candidate engine archives and verify every member against leader reference manifests.

Inputs (read-only):
  <taskroot>/source/app/assets/engine/pi.tgz   (asset16, 0b38...)
  <taskroot>/source/app/assets/engine/npm.tgz  (asset16, cb73...)
  F:/.../direct-closeout-2026-11-06/PI-V2-FINAL-MEMBERS.json
  F:/.../direct-closeout-2026-11-06/NPM-V2-MEMBERS.json
Outputs:
  <taskroot>/work/asset16-pi/pi-apk
  <taskroot>/work/asset16-npm/npm
  <taskroot>/evidence/ASSET-TREE-VERIFY.json
"""
import hashlib
import json
import tarfile
import time
from pathlib import Path

TASKROOT = Path(r"D:\PiAndroidTemp\workspaces\DS5-2c1ac9e16e347716")
SRC = TASKROOT / "source" / "app" / "assets" / "engine"
WORK = TASKROOT / "work"
OUT = TASKROOT / "evidence"
PI_TGZ = SRC / "pi.tgz"
NPM_TGZ = SRC / "npm.tgz"
PI_REF = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\PI-V2-FINAL-MEMBERS.json")
NPM_REF = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\NPM-V2-MEMBERS.json")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def sha_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def extract(tgz, dest):
    started = time.time()
    with tarfile.open(tgz) as t:
        members = t.getmembers()
        bad = []
        for m in members:
            name = m.name.replace("\\", "/")
            parts = [p for p in name.split("/") if p not in ("", ".")]
            if name.startswith("/") or ".." in parts or m.issym() or m.islnk():
                bad.append(name)
        if bad:
            raise SystemExit("unsafe tar members: " + repr(bad[:5]))
        t.extractall(dest)
    files = sorted(p for p in dest.rglob("*") if p.is_file())
    return members, files, round(time.time() - started, 2)

def compare_files(files, dest, ref):
    mismatches = []
    missing = []
    for name, meta in ref.items():
        p = dest / name
        if not p.is_file():
            missing.append(name)
            continue
        h = sha_file(p)
        if h != meta["sha256"] or p.stat().st_size != meta["bytes"]:
            mismatches.append({"name": name, "expected": meta["sha256"], "actual": h,
                               "expectedBytes": meta["bytes"], "actualBytes": p.stat().st_size})
    extra = sorted({p.relative_to(dest).as_posix() for p in files} - set(ref))
    return {"checked": len(ref), "missing": missing, "mismatches": mismatches, "extra": extra,
            "verdict": "PASS" if not missing and not mismatches and not extra else "FAIL"}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    result = {"classification": "FACT"}
    # pi engine tree
    pi_dest = WORK / "asset16-pi"
    if (pi_dest / "pi-apk").is_dir():
        raise SystemExit("pi extraction already exists: " + str(pi_dest))
    pi_members, pi_files, pi_secs = extract(PI_TGZ, pi_dest)
    pi_ref = json.loads(PI_REF.read_text(encoding="utf-8"))
    result["pi"] = {
        "tgzSha256": sha_file(PI_TGZ), "tgzBytes": PI_TGZ.stat().st_size,
        "tarMembers": len(pi_members), "extractedFiles": len(pi_files),
        "extractSeconds": pi_secs, "extractRoot": str(pi_dest),
        "referenceManifest": str(PI_REF), "referenceEntries": len(pi_ref),
        "memberCompare": compare_files(pi_files, pi_dest, pi_ref),
    }
    # npm engine tree
    npm_dest = WORK / "asset16-npm"
    if (npm_dest / "npm").is_dir():
        raise SystemExit("npm extraction already exists: " + str(npm_dest))
    npm_members, npm_files, npm_secs = extract(NPM_TGZ, npm_dest)
    npm_ref = json.loads(NPM_REF.read_text(encoding="utf-8"))
    result["npm"] = {
        "tgzSha256": sha_file(NPM_TGZ), "tgzBytes": NPM_TGZ.stat().st_size,
        "tarMembers": len(npm_members), "extractedFiles": len(npm_files),
        "extractSeconds": npm_secs, "extractRoot": str(npm_dest),
        "referenceManifest": str(NPM_REF), "referenceEntries": len(npm_ref),
        "memberCompare": compare_files(npm_files, npm_dest, npm_ref),
    }
    # npm structural facts: CLI version, six bundled packages, member partition
    npm_root = npm_dest / "npm"
    pkg = json.loads((npm_root / "package.json").read_text(encoding="utf-8"))
    result["npm"]["cliPackageVersion"] = pkg.get("version")
    ext_root = npm_root / "pipocket-extensions"
    ext = []
    if ext_root.is_dir():
        for d in sorted(p for p in ext_root.iterdir() if p.is_dir()):
            pj = d / "package.json"
            if pj.is_file():
                data = json.loads(pj.read_text(encoding="utf-8"))
                ext.append({"dir": d.name, "name": data.get("name"), "version": data.get("version")})
    result["npm"]["nestedExtensions"] = ext
    ext_member_prefixes = [p.relative_to(npm_dest).as_posix() for p in npm_files if "/pipocket-extensions/" in p.relative_to(npm_dest).as_posix()]
    result["npm"]["memberPartition"] = {
        "totalFiles": len(npm_files),
        "extensionSubtreeFiles": len(ext_member_prefixes),
        "restFiles": len(npm_files) - len(ext_member_prefixes),
        "extensionPrefix": "npm/pipocket-extensions/",
    }
    problems = []
    for label in ("pi", "npm"):
        if result[label]["memberCompare"]["verdict"] != "PASS":
            problems.append(label + " member compare FAIL")
    if result["pi"]["extractedFiles"] != 6422:
        problems.append("pi extractedFiles %d != 6422" % result["pi"]["extractedFiles"])
    if result["npm"]["extractedFiles"] != 17286:
        problems.append("npm extractedFiles %d != 17286" % result["npm"]["extractedFiles"])
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (OUT / "ASSET-TREE-VERIFY.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "pi": {"files": len(pi_files), "compare": result["pi"]["memberCompare"]["verdict"], "seconds": pi_secs},
                      "npm": {"files": len(npm_files), "compare": result["npm"]["memberCompare"]["verdict"],
                              "seconds": npm_secs, "cliVersion": pkg.get("version"),
                              "extensions": ext, "partition": result["npm"]["memberPartition"]},
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
