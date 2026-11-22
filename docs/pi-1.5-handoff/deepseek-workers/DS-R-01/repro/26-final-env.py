# -*- coding: utf-8 -*-
import os, json, hashlib, subprocess, shutil
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
pdir=os.path.join(D,"patches")
hashes={f: sha(os.path.join(pdir,f)) for f in sorted(os.listdir(pdir))}
def digest(h): return hashlib.sha256(json.dumps(h,sort_keys=True).encode()).hexdigest()
full=digest(hashes)
subsets={
 "all7":hashes,
 "no-docs":{k:v for k,v in hashes.items() if "docs" not in k},
 "no-docs-no-tests":{k:v for k,v in hashes.items() if "docs" not in k and "tests" not in k},
}
out={"patchFiles":hashes,"digests":{k:digest(v) for k,v in subsets.items()},
     "runAClaimed":"e20b65cc8e49a1f6fb53fd4f609572873aaf6176a9fe98266c76d82b8f212282",
     "node": subprocess.run(["node","--version"],capture_output=True,text=True).stdout.strip(),
     "git": subprocess.run(["git","--version"],capture_output=True,text=True).stdout.strip(),
     "python": subprocess.run(["python","--version"],capture_output=True,text=True).stdout.strip(),
     "diskD_free": shutil.disk_usage("D:/").free}
json.dump(out,open(os.path.join(r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8","logs","26-final-env.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(out,ensure_ascii=False,indent=1)[:3000])
