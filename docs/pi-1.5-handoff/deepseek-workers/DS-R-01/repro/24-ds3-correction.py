# -*- coding: utf-8 -*-
"""DS3-R3: independently verify leader owned-directory correction chain (R2 tests + patch -> a35a7f5b)."""
import os, json, hashlib, shutil, subprocess
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
R2 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2"
PATCH = r"D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS3-repro-owned-directory.patch"
WORK = os.path.join(ROOT,"repro","ds3-r3","correction")
def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res={"patch":{"path":PATCH,"sha256":sha256(PATCH),"bytes":os.path.getsize(PATCH)}}
res["expectedPatchSha"]="e3ce813ac2e7d46d46184e020d8231bea29a163ca0b7c7dbbcdc026717ff18f0"
res["patchMatches"]=res["patch"]["sha256"]==res["expectedPatchSha"]
if os.path.exists(WORK): shutil.rmtree(WORK)
os.makedirs(os.path.join(WORK,"tests"))
for fn in os.listdir(os.path.join(R2,"tests")):
    s=os.path.join(R2,"tests",fn)
    if os.path.isfile(s): shutil.copy2(s,os.path.join(WORK,"tests",fn))
subprocess.run(["git","init","-q"],cwd=WORK); subprocess.run(["git","add","-A"],cwd=WORK)
chk=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",PATCH],cwd=WORK,capture_output=True,text=True)
ap=subprocess.run(["git","-c","core.autocrlf=false","apply",PATCH],cwd=WORK,capture_output=True,text=True)
post=os.path.join(WORK,"tests","repro_r2.py")
res["apply"]={"checkExit":chk.returncode,"checkErr":chk.stderr.strip()[:300],"applyExit":ap.returncode,"applyErr":ap.stderr.strip()[:300]}
res["postSha256"]=sha256(post)
res["expectedPostSha256"]="a35a7f5b15bb9640c4e0b9316492fe71223f8a0e2cbb4dc006925ffc58eba19a"
res["postMatches"]=res["postSha256"]==res["expectedPostSha256"]
# also compare to delivered R3 tests/repro_r2.py (must differ: tests patch applied)
D=r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
res["deliveredR3ReproSha256"]=sha256(os.path.join(D,"tests","repro_r2.py"))
dest=os.path.join(ROOT,"logs","24-ds3-correction.json")
json.dump(res,open(dest,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1))
print("WROTE",dest)
