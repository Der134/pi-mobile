# -*- coding: utf-8 -*-
import os, json, hashlib
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
raw=open(os.path.join(D,"SHA256.json"),"rb").read(); mf=json.loads(raw)
files=mf["files"]
res={"manifestSha256":hashlib.sha256(raw).hexdigest(),"manifestBytes":len(raw),"algorithm":mf.get("algorithm"),
     "count":mf.get("fileCount"),"listed":len(files),"delivery":mf.get("delivery"),"scope":mf.get("scope"),
     "generatedAt":mf.get("generatedAt")}
passes=[]
for i in (1,2):
    problems=[]; total=0
    for rel, info in files.items():
        p=os.path.join(D,rel)
        if not os.path.isfile(p): problems.append({"path":rel,"why":"missing"}); continue
        total+=os.path.getsize(p)
        if sha(p)!=(info.get("sha256") or "").lower(): problems.append({"path":rel,"why":"sha256"})
        if os.path.getsize(p)!=info.get("bytes"): problems.append({"path":rel,"why":"bytes"})
    passes.append({"pass":i,"problems":problems[:20],"problemCount":len(problems),"totalBytes":total})
res["readPasses"]=passes
actual=[]
for r_,d_,f_ in os.walk(D):
    for fn in f_: actual.append(os.path.relpath(os.path.join(r_,fn),D).replace("\\","/"))
res["onDiskFiles"]=len(actual)
res["unlisted"]=sorted(set(actual)-set(files.keys()))
res["listedMissingFromDisk"]=sorted(set(files.keys())-set(actual))
res["pass"]=res["onDiskFiles"]==len(files)+len(res["unlisted"]) and not passes[0]["problems"] and not passes[1]["problems"] and not res["listedMissingFromDisk"]
json.dump(res,open(os.path.join(ROOT,"logs","50-ds5-identity.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:3000])
