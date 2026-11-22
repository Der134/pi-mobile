#!/usr/bin/env python
"""Verify extracted engine trees against the leader member manifests, including tar type semantics.

Reference entry schema: {"sha256": <hex|null>, "bytes": int, "type": "0"|"5", "linkname": str, "mode": int}
  type 0 = regular file, type 5 = directory.
"""
import hashlib
import json
from pathlib import Path

TASKROOT = Path(r"D:\PiAndroidTemp\workspaces\DS5-2c1ac9e16e347716")
WORK = TASKROOT / "work"
OUT = TASKROOT / "evidence"
PI_REF = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\PI-V2-FINAL-MEMBERS.json")
NPM_REF = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\NPM-V2-MEMBERS.json")

def sha_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def verify(dest, ref, label):
    files = sorted(p for p in dest.rglob("*") if p.is_file())
    dirs = sorted(p for p in dest.rglob("*") if p.is_dir())
    disk_files = {p.relative_to(dest).as_posix(): p for p in files}
    disk_dirs = {p.relative_to(dest).as_posix() for p in dirs}
    # PI-V2 manifest has no "type" field and lists regular files only; npm manifest uses 0/5.
    ref_files = {n: m for n, m in ref.items() if m.get("type") in (None, "0")}
    ref_dirs = {n: m for n, m in ref.items() if m.get("type") == "5"}
    other = {n: m for n, m in ref.items() if m.get("type") not in (None, "0", "5")}
    missing_files, mismatched, extra_files = [], [], []
    for n, m in ref_files.items():
        p = disk_files.get(n)
        if p is None:
            missing_files.append(n)
            continue
        h = sha_file(p)
        if h != m["sha256"] or p.stat().st_size != m["bytes"]:
            mismatched.append({"name": n, "expected": m["sha256"], "actual": h})
    for n in disk_files:
        if n not in ref_files:
            extra_files.append(n)
    missing_dirs = [n for n in ref_dirs if n not in disk_dirs]
    ret = {
        "referenceEntries": len(ref), "referenceFiles": len(ref_files), "referenceDirs": len(ref_dirs),
        "referenceOtherTypes": sorted(set(m.get("type") for m in other.values())),
        "diskFiles": len(files), "diskDirs": len(dirs),
        "missingFiles": len(missing_files), "missingDirs": len(missing_dirs),
        "mismatchedFiles": len(mismatched), "extraFiles": len(extra_files),
        "missingFileSample": missing_files[:10], "missingDirSample": missing_dirs[:10],
        "mismatchedSample": mismatched[:5], "extraFileSample": extra_files[:10],
        "verdict": "PASS" if not missing_files and not missing_dirs and not mismatched and not extra_files and not other else "FAIL",
    }
    return ret

def main():
    result = {"classification": "FACT", "generatedAt": __import__("datetime").datetime.now().astimezone().isoformat()}
    problems = []
    pi_dest = WORK / "asset16-pi"
    pi_ref = json.loads(PI_REF.read_text(encoding="utf-8"))
    result["pi"] = verify(pi_dest, pi_ref, "pi")
    result["pi"]["reference"] = str(PI_REF)
    result["pi"]["extractRoot"] = str(pi_dest)
    npm_dest = WORK / "asset16-npm"
    npm_ref = json.loads(NPM_REF.read_text(encoding="utf-8"))
    result["npm"] = verify(npm_dest, npm_ref, "npm")
    result["npm"]["reference"] = str(NPM_REF)
    result["npm"]["extractRoot"] = str(npm_dest)
    # npm structural facts
    npm_root = npm_dest / "npm"
    pkg = json.loads((npm_root / "package.json").read_text(encoding="utf-8"))
    result["npm"]["cliPackage"] = {"name": pkg.get("name"), "version": pkg.get("version"), "bin": pkg.get("bin")}
    ext_root = npm_root / "pipocket-extensions"
    ext_pkg = json.loads((ext_root / "package.json").read_text(encoding="utf-8"))
    result["npm"]["extensionsProject"] = {k: ext_pkg.get(k) for k in ("name", "version", "private", "dependencies")}
    bundled = {}
    for dep, want in sorted((ext_pkg.get("dependencies") or {}).items()):
        p = ext_root / "node_modules" / dep / "package.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            bundled[dep] = {"declared": want, "installed": d.get("version"), "name": d.get("name")}
        else:
            bundled[dep] = {"declared": want, "installed": None}
    result["npm"]["bundledTopLevel"] = bundled
    prefix = "npm/pipocket-extensions/"
    names = list(npm_ref)
    ext_entries = [n for n in names if n.startswith(prefix)]
    result["npm"]["memberPartition"] = {
        "totalEntries": len(names),
        "extensionSubtreeEntries": len(ext_entries),
        "extensionSubtreeFiles": len([n for n in ext_entries if npm_ref[n].get("type") == "0"]),
        "extensionSubtreeDirs": len([n for n in ext_entries if npm_ref[n].get("type") == "5"]),
        "restEntries": len(names) - len(ext_entries),
        "restFiles": len([n for n in names if not n.startswith(prefix) and npm_ref[n].get("type") == "0"]),
        "restDirs": len([n for n in names if not n.startswith(prefix) and npm_ref[n].get("type") == "5"]),
    }
    for label in ("pi", "npm"):
        if result[label]["verdict"] != "PASS":
            problems.append(label + " tree verify FAIL")
    if result["pi"]["diskFiles"] != 6422:
        problems.append("pi disk files %d != 6422" % result["pi"]["diskFiles"])
    if result["npm"]["diskFiles"] != 15529:
        problems.append("npm disk files %d != 15529" % result["npm"]["diskFiles"])
    exp_ext = result["npm"]["memberPartition"]["extensionSubtreeFiles"]
    if exp_ext != 13580:
        problems.append("extension subtree files %d != 13580" % exp_ext)
    if result["npm"]["cliPackage"]["version"] != "11.19.0":
        problems.append("npm CLI version != 11.19.0")
    want_versions = {
        "@juicesharp/rpiv-ask-user-question": "2.15.0",
        "@juicesharp/rpiv-todo": "2.15.0",
        "pi-lens": "4.4.8",
        "pi-powerline-footer": "0.22.0",
        "pi-subagents": "0.84.0",
        "pi-web-access": "0.46.0",
    }
    got = {k: v.get("installed") for k, v in bundled.items()}
    for name, want in want_versions.items():
        if got.get(name) != want:
            problems.append("bundled version mismatch %s: %r != %r" % (name, got.get(name), want))
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (OUT / "ASSET-TREE-VERIFY.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "pi": {k: result["pi"][k] for k in ("referenceEntries", "diskFiles", "missingFiles", "mismatchedFiles", "extraFiles", "verdict")},
                      "npm": {k: result["npm"][k] for k in ("referenceEntries", "referenceFiles", "referenceDirs", "diskFiles", "diskDirs", "missingFiles", "mismatchedFiles", "extraFiles", "verdict")},
                      "cli": result["npm"]["cliPackage"],
                      "bundled": got,
                      "partition": result["npm"]["memberPartition"],
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
