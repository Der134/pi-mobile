
import hashlib, json, os, shutil, subprocess, time

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
SRC = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2"
PATCH = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/patches/ds2-direct-vs-r2.patch"
DEST = os.path.join(TEMP, "ds2-replay")
OUTROOT = os.path.join(TEMP, "ds2-replay-out")
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/DS2-REPLAY.json"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

res = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "src": SRC, "dest": DEST, "patch": PATCH, "steps": []}

# 1. verify sealed 63 members (double read)
man = json.load(open(os.path.join(SRC, "SHA256.json"), encoding="utf-8"))
bad = []
for row in man["files"]:
    p = os.path.join(SRC, row["path"].replace("/", os.sep))
    if not os.path.isfile(p): bad.append({"path": row["path"], "why": "missing"}); continue
    b = os.path.getsize(p); h1 = sha(p); h2 = sha(p)
    if not (b == row["bytes"] and h1 == row["sha256"] == h2):
        bad.append({"path": row["path"], "why": "mismatch", "bytes": b, "sha1": h1[:16], "sha2": h2[:16]})
res["sealed"] = {"rows": man["rows"], "mismatches": bad, "manifestSelfSha256": sha(os.path.join(SRC, "SHA256.json"))}
res["steps"].append({"step": "verify-sealed", "ok": not bad})

# 2. copy
if os.path.isdir(DEST): shutil.rmtree(DEST)
shutil.copytree(SRC, DEST)
res["steps"].append({"step": "copy", "ok": True, "files": sum(len(f) for _,_,f in os.walk(DEST))})

def run(argv, cwd, timeout=900):
    t = time.time()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return {"argv": argv, "cwd": cwd, "exit": p.returncode, "stdout": p.stdout[-6000:], "stderr": p.stderr[-3000:], "seconds": round(time.time()-t,1)}
    except subprocess.TimeoutExpired as e:
        return {"argv": argv, "cwd": cwd, "exit": "TIMEOUT", "seconds": round(time.time()-t,1)}

# 3. git apply check + apply
chk = run(["git", "-c", "core.autocrlf=false", "apply", "--check", PATCH], DEST)
res["steps"].append({"step": "apply-check", **chk, "ok": chk["exit"] == 0})
if chk["exit"] == 0:
    app = run(["git", "-c", "core.autocrlf=false", "apply", PATCH], DEST)
    res["steps"].append({"step": "apply", **app, "ok": app["exit"] == 0})

# 4. verify 8 post images
pv = json.load(open(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/PATCH-VERIFICATION.json", encoding="utf-8"))
post = []
for row in pv["postImages"]:
    p = os.path.join(DEST, row["path"].replace("/", os.sep))
    if not os.path.isfile(p):
        post.append({"path": row["path"], "ok": False, "why": "missing"}); continue
    h = sha(p); b = os.path.getsize(p)
    post.append({"path": row["path"], "ok": h == row["afterSha256"] and b == row["afterBytes"], "bytes": b, "sha256": h})
res["postImages"] = post
res["steps"].append({"step": "post-images", "ok": all(x["ok"] for x in post)})

# 5. tests
case = run(["python", "-B", "-X", "utf8", "run-ds2r2-cases.py"], os.path.join(DEST, "tests"))
res["steps"].append({"step": "run-ds2r2-cases", **case, "ok": case["exit"] == 0})
if os.path.isdir(OUTROOT): shutil.rmtree(OUTROOT)
safe = run(["python", "-B", "-X", "utf8", "tests/test_safety_closeout.py", "--out", OUTROOT], DEST)
res["steps"].append({"step": "test_safety_closeout", **safe, "ok": safe["exit"] == 0, "out": OUTROOT})
res["outFiles"] = []
for root, dirs, files in os.walk(OUTROOT):
    for f in files:
        p = os.path.join(root, f)
        res["outFiles"].append({"path": os.path.relpath(p, OUTROOT).replace("\\","/"), "bytes": os.path.getsize(p), "sha256": sha(p)})

res["ok"] = all(s.get("ok") for s in res["steps"])
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({s["step"]: s.get("ok") for s in res["steps"]}, indent=1))
print("postImages all:", all(x["ok"] for x in post))
for s in res["steps"]:
    if s["step"] in ("run-ds2r2-cases", "test_safety_closeout"):
        print("===", s["step"], "exit", s["exit"], "===")
        print((s.get("stdout") or "")[-2500:])
        print("STDERR:", (s.get("stderr") or "")[-1200:])
