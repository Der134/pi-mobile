#!/usr/bin/env python
"""P2-2: check/apply the leader's replacement patches on the FINAL16 baseline.

Patches:
  DS2-0001-app-lens_assets-tools-symlinks.patch
  DS2-0002-app-engine_service-heap.patch
Per patch: record pre-image SHA256 (must equal DART-CORRECTIONS sourceSha256),
run `git -c core.autocrlf=false apply --check`, then apply, then post-image SHA256
(must equal DART-CORRECTIONS postImageSha256).

Writes checks/P2-leader-patches.json. Exits non-zero if any gate fails.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
PATCH_DIR = r"D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2"
CORRECTIONS = os.path.join(PATCH_DIR, "DART-CORRECTIONS.json")
OUT = os.path.join(ROOT, "checks", "P2-leader-patches.json")
GIT = ["git", "-c", "core.autocrlf=false", "-c", "core.safecrlf=false"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def run(argv, cwd=SRC, timeout=600):
    cp = subprocess.run(argv, cwd=cwd, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        text=True, encoding="utf-8", errors="replace",
                        timeout=timeout)
    return {"argv": argv, "cwd": cwd, "exit": cp.returncode,
            "stdout": cp.stdout[-4000:], "stderr": cp.stderr[-4000:]}


def main():
    with open(CORRECTIONS, "r", encoding="utf-8") as f:
        corrections = json.load(f)
    records = {r["target"]: r for r in corrections["records"]}
    out = {"records": [], "ok": True}
    for target, rec in records.items():
        patch_path = os.path.join(PATCH_DIR, rec["candidatePatch"])
        entry = {"target": target, "patch": patch_path,
                 "patchSha256": sha256_file(patch_path),
                 "patchBytes": os.path.getsize(patch_path)}
        src_path = os.path.join(SRC, target.replace("/", os.sep))
        entry["preSha256"] = sha256_file(src_path)
        entry["preMatch"] = entry["preSha256"] == rec["sourceSha256"]
        check = run(GIT + ["apply", "--check", patch_path])
        entry["check"] = check
        entry["checkOk"] = check["exit"] == 0
        if entry["checkOk"]:
            apply_run = run(GIT + ["apply", patch_path])
        else:
            apply_run = None
        entry["apply"] = apply_run
        entry["applyOk"] = bool(apply_run and apply_run["exit"] == 0)
        entry["postSha256"] = sha256_file(src_path) if os.path.isfile(src_path) else None
        entry["postMatch"] = entry["postSha256"] == rec["postImageSha256"]
        entry["ok"] = entry["preMatch"] and entry["checkOk"] and entry["applyOk"] and entry["postMatch"]
        if not entry["ok"]:
            out["ok"] = False
        out["records"].append(entry)
    status = run(GIT + ["status", "--porcelain=v1"])
    out["gitStatusAfter"] = [l for l in status["stdout"].splitlines() if l.strip()]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "ok": out["ok"],
        "records": [{
            "target": e["target"],
            "preMatch": e["preMatch"], "checkOk": e["checkOk"],
            "applyOk": e["applyOk"], "postMatch": e["postMatch"],
            "preSha256": e["preSha256"], "postSha256": e["postSha256"],
            "checkStderr": (e["check"] or {}).get("stderr", "")[-500:],
            "applyStderr": (e["apply"] or {}).get("stderr", "")[-500:],
        } for e in out["records"]],
        "gitStatusAfter": out["gitStatusAfter"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
