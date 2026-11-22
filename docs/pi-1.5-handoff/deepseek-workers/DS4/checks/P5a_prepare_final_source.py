#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P5a: build final 602-file App source from the fixed C3-R4 baseline by
check+applying the accepted C4-R2 product/test patches into own TEMP copy."""
import hashlib, json, os, shutil, subprocess, sys

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
BASE = os.path.join(T, "src-baseline")
REPO = os.path.join(T, "repo")
FIX = os.path.join(T, "fixtures")
W = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff"
OUT = os.path.join(W, r"deepseek-workers\DS4\checks")
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIX, exist_ok=True)
PROD = os.path.join(W, r"C4-R2\hint-fix\aggregate-product.patch")
TESTS = os.path.join(W, r"C4-R2\hint-fix\aggregate-tests.patch")
MANIFEST = os.path.join(W, r"C4-R2\hint-fix\SOURCE-MANIFEST.json")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

log = {"classification": "FACT", "steps": []}
def step(name, **kw):
    log["steps"].append({"step": name, **kw})
    print(json.dumps({"step": name, **{k: v for k, v in kw.items() if k in ("exit", "ok", "detail")}}, ensure_ascii=False), flush=True)

# 1. fresh copy of baseline
if os.path.isdir(REPO):
    shutil.rmtree(REPO)
shutil.copytree(BASE, REPO)
step("copy-baseline", path=REPO, files=sum(len(f) for _, _, f in os.walk(REPO)), ok=True)

# 2. fixtures for runtime tests (own copies; tests read them via env)
shutil.copyfile(os.path.join(W, r"C4-R2\model-fix\fixture-engine.js"), os.path.join(FIX, "fixture-engine.js"))
shutil.copyfile(os.path.join(W, r"C4-R2\consumer-prep\models.seed.json"), os.path.join(FIX, "models.seed.json"))
step("fixtures", dir=FIX, engineSha=sha(os.path.join(FIX, "fixture-engine.js")),
     modelsSha=sha(os.path.join(FIX, "models.seed.json")), ok=True)

# 3. git init so git apply works on a real worktree
r = subprocess.run(["git", "init", "-b", "p5-final"], cwd=REPO, capture_output=True, text=True)
step("git-init", exit=r.returncode, ok=r.returncode == 0)
r = subprocess.run(["git", "add", "-A"], cwd=REPO, capture_output=True, text=True)
r = subprocess.run(["git", "-c", "user.email=ds4@local", "-c", "user.name=DS4", "commit", "-m", "baseline",
                    "--no-gpg-sign"], cwd=REPO, capture_output=True, text=True)
step("git-commit-baseline", exit=r.returncode, ok=r.returncode == 0)

# 4. check then apply each patch
applied = []
for name, patch in (("product", PROD), ("tests", TESTS)):
    chk = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--check", patch],
                         cwd=REPO, capture_output=True, text=True)
    step(f"check-{name}", exit=chk.returncode, ok=chk.returncode == 0, stderr=chk.stderr[-1000:])
    if chk.returncode != 0:
        json.dump(log, open(os.path.join(OUT, "P5a-prepare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        sys.exit(1)
    ap = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", patch],
                        cwd=REPO, capture_output=True, text=True)
    step(f"apply-{name}", exit=ap.returncode, ok=ap.returncode == 0, stderr=ap.stderr[-1000:])
    if ap.returncode != 0:
        json.dump(log, open(os.path.join(OUT, "P5a-prepare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        sys.exit(1)
    applied.append(patch)

# 5. verify all 602 final files against the accepted manifest
man = json.load(open(MANIFEST, encoding="utf-8"))
expected = {f["path"]: f for f in man["files"]}
actual = {}
for dirpath, _, files in os.walk(REPO):
    if ".git" in dirpath.split(os.sep):
        continue
    for fn in files:
        full = os.path.join(dirpath, fn)
        rel = os.path.relpath(full, REPO).replace("\\", "/")
        actual[rel] = sha(full)
missing = sorted(set(expected) - set(actual))
extra = sorted(set(actual) - set(expected))
mismatch = [{"path": p, "actual": actual[p], "expected": expected[p]["sha256"]}
            for p in sorted(set(actual) & set(expected)) if actual[p] != expected[p]["sha256"]]
ok = not missing and not extra and not mismatch and len(actual) == 602
log["verify"] = {"files": len(actual), "manifest": len(expected), "missing": missing,
                 "extra": extra, "mismatch": mismatch, "archiveSha256": man.get("sourceArchiveSha256")}
step("verify-602", exit=0, ok=ok, detail=json.dumps({"files": len(actual), "missing": len(missing),
                                                     "extra": len(extra), "mismatch": len(mismatch)}))
log["pass"] = ok
json.dump(log, open(os.path.join(OUT, "P5a-prepare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
sys.exit(0 if ok else 1)
