# -*- coding: utf-8 -*-
import os, json, hashlib
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16-R1"
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106161157-76f1"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
raw=open(os.path.join(D,"SHA256.json"),"rb").read(); mf=json.loads(raw); rows=mf["rows"]
res={"manifestSha256":hashlib.sha256(raw).hexdigest(),"count":mf.get("count"),"rows":len(rows),"selfIncluded":mf.get("selfIncluded"),
     "allDoubleReadMatch":mf.get("allDoubleReadMatch"),"reworkRound":mf.get("reworkRound")}
passes=[]
for i in (1,2):
    problems=[]; total=0
    for r in rows:
        p=os.path.join(D,r["path"])
        if not os.path.isfile(p): problems.append({"path":r["path"],"why":"missing"}); continue
        total+=os.path.getsize(p)
        if sha(p)!=r["sha256"]: problems.append({"path":r["path"],"why":"sha256"})
        if os.path.getsize(p)!=r["bytes"]: problems.append({"path":r["path"],"why":"bytes"})
    passes.append({"pass":i,"problems":problems[:10],"count":len(problems),"totalBytes":total})
res["readPasses"]=passes
actual=[]
for r_,d_,f_ in os.walk(D):
    for fn in f_: actual.append(os.path.relpath(os.path.join(r_,fn),D).replace("\\","/"))
res["onDisk"]=len(actual); res["unlisted"]=sorted(set(actual)-{r["path"] for r in rows}-{"SHA256.json"})
res["pass"]= (not passes[0]["problems"] and not passes[1]["problems"] and res["onDisk"]==len(rows)+1 and not res["unlisted"])
json.dump(res,open(os.path.join(ROOT,"logs","60-ds6r1-identity.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:2500])
