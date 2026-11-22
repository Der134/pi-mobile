# -*- coding: utf-8 -*-
import os, json, hashlib
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16"
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
raw = open(os.path.join(D,"SHA256.json"),"rb").read()
mf = json.loads(raw)
rows = mf["rows"]
res = {"manifestSha256": hashlib.sha256(raw).hexdigest(), "count": mf.get("count"), "rows": len(rows),
       "selfIncluded": mf.get("selfIncluded"), "allDoubleReadMatch": mf.get("allDoubleReadMatch"),
       "generatedLocal": mf.get("generatedLocal")}
passes=[]
for i in (1,2):
    problems=[]; total=0
    for row in rows:
        rel=row["path"]; p=os.path.join(D,rel)
        if not os.path.isfile(p): problems.append({"path":rel,"why":"missing"}); continue
        total += os.path.getsize(p)
        if sha(p)!=row["sha256"]: problems.append({"path":rel,"why":"sha256"})
        if os.path.getsize(p)!=row["bytes"]: problems.append({"path":rel,"why":"bytes"})
    passes.append({"pass":i,"problems":problems,"files":len(rows),"totalBytes":total})
res["readPasses"]=passes
listed={r["path"] for r in rows}
actual=set()
for r_,d_,f_ in os.walk(D):
    for fn in f_: actual.add(os.path.relpath(os.path.join(r_,fn),D).replace("\\","/"))
res["unlistedExtras"]=sorted(actual-listed-{"SHA256.json"})
res["onDiskFiles"]=len(actual)
res["pass"]= (not passes[0]["problems"] and not passes[1]["problems"] and not res["unlistedExtras"]
              and len(actual)==len(rows)+1 and mf.get("count")==len(rows) and mf.get("selfIncluded") is False)
json.dump(res,open(os.path.join(ROOT,"logs","41-ds6-identity2.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:3000])
