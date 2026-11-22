# -*- coding: utf-8 -*-
"""DS3-R3: tests patch fidelity: corrected R2 tests + R3 tests patch == delivered tests tree."""
import os, json, hashlib, shutil, subprocess
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
R2 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
CORR = r"D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS3-repro-owned-directory.patch"
PATCH = D + "/patches/DS3-R3-tests-narrow.patch"
WORK = os.path.join(ROOT,"repro","ds3-r3","testspatch")
def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
def tree(root, skip=()):
    out={}
    for r_,d_,f_ in os.walk(root):
        for fn in f_:
            p=os.path.join(r_,fn); rel=os.path.relpath(p,root).replace("\\","/")
            if rel in skip or "__pycache__" in rel: continue
            out[rel]=sha256(p)
    return out
if os.path.exists(WORK): shutil.rmtree(WORK)
os.makedirs(os.path.join(WORK,"tests"))
for fn in os.listdir(os.path.join(R2,"tests")):
    s=os.path.join(R2,"tests",fn)
    if os.path.isfile(s): shutil.copy2(s,os.path.join(WORK,"tests",fn))
subprocess.run(["git","init","-q"],cwd=WORK); subprocess.run(["git","add","-A"],cwd=WORK)
c1=subprocess.run(["git","-c","core.autocrlf=false","apply",CORR],cwd=WORK,capture_output=True,text=True)
c2=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",PATCH],cwd=WORK,capture_output=True,text=True)
c3=subprocess.run(["git","-c","core.autocrlf=false","apply",PATCH],cwd=WORK,capture_output=True,text=True)
got=tree(os.path.join(WORK,"tests"))
want=tree(os.path.join(D,"tests"))
missing=sorted(set(want)-set(got)); extra=sorted(set(got)-set(want))
changed=sorted(k for k in set(got)&set(want) if got[k]!=want[k])
res={"correctionApplyExit":c1.returncode,"testsPatchCheckExit":c2.returncode,"checkErr":c2.stderr.strip()[:300],
     "testsPatchApplyExit":c3.returncode,"applyErr":c3.stderr.strip()[:300],
     "postTreeFiles":len(got),"deliveredTestsFiles":len(want),
     "missing":missing,"extra":extra,"changed":changed,
     "treeEqual": not missing and not extra and not changed}
dest=os.path.join(ROOT,"logs","25-ds3-testspatch.json")
json.dump(res,open(dest,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:2500])
print("WROTE",dest)
