# -*- coding: utf-8 -*-
"""DS-R independent replay of DS3-R3: copy delivery into my root, run run_all_r3.py from it."""
import os, sys, json, shutil, subprocess, time, hashlib, datetime
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
DELIVERY = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
WORK = os.path.join(ROOT, "repro", "ds3-r3")
COPY = os.path.join(WORK, "delivery")
BASE = os.path.join(WORK, "run1")
def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
if os.path.exists(WORK): shutil.rmtree(WORK)
os.makedirs(WORK)
shutil.copytree(DELIVERY, COPY)
# confirm copy manifest matches sealed handoff hash
copy_manifest_sha = sha256(os.path.join(COPY,"SHA256.json"))
res={"startedAt":datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
     "delivery":DELIVERY,"copy":COPY,"base":BASE,"copyManifestSha256":copy_manifest_sha,
     "expectedManifestSha256":"0d266b63f08dbe06346693c8666efb27d9ed5b4804d9db7b24f5d6c1a3a5398c"}
t0=time.time()
cmd=[sys.executable,"-X","utf8","-B",os.path.join(COPY,"tests","run_all_r3.py"),"--base",BASE]
try:
    p=subprocess.run(cmd,cwd=COPY,capture_output=True,text=True,timeout=5400)
    res.update({"argv":cmd,"cwd":COPY,"exit":p.returncode,
                "stdoutTail":p.stdout[-20000:],"stderrTail":p.stderr[-8000:],
                "elapsedSec":round(time.time()-t0,1)})
except subprocess.TimeoutExpired as e:
    res.update({"timeout":True,"elapsedSec":round(time.time()-t0,1),
                "stdoutTail":(e.stdout or "")[-8000:] if isinstance(e.stdout,str) else "",
                "stderrTail":(e.stderr or "")[-4000:] if isinstance(e.stderr,str) else ""})
# summarize produced final
fc=os.path.join(BASE,"checks","FINAL-CHECKS.json")
if os.path.exists(fc):
    j=json.load(open(fc,encoding="utf-8"))
    res["final"]={k:j.get(k) for k in ("base","allPassed","gates","historicalR2Counts","newR3Counts","notRun","inputs")}
dest=os.path.join(ROOT,"logs","21-ds3-replay.json")
json.dump(res,open(dest,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("EXIT",res.get("exit"),"elapsed",res.get("elapsedSec"))
print("copyManifestMatches",copy_manifest_sha==res["expectedManifestSha256"])
print("stdoutTail:")
print(res.get("stdoutTail","")[-6000:])
print("stderrTail:")
print(res.get("stderrTail","")[-3000:])
print("WROTE",dest)
