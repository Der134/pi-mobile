# -*- coding: utf-8 -*-
"""DS3-R3 input identity check against sealed originals + evidence summary."""
import os, json, hashlib, zipfile
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res={"delivery":D}
inputs=json.load(open(os.path.join(D,"INPUTS.json"),encoding="utf-8"))
res["inputsJson"]=inputs
checks={}
def ck(key,path,expect,size=None):
    e={"path":path,"exists":os.path.exists(path)}
    if e["exists"]:
        e["sha256"]=sha256(path); e["size"]=os.path.getsize(path)
        e["expect"]=expect; e["match"]= (e["sha256"]==expect) and (size is None or e["size"]==size)
    checks[key]=e
ck("zip37",inputs["sealedScriptBaseline"]["path"],inputs["sealedScriptBaseline"]["sha256"])
ck("r2Manifest",os.path.join(inputs["r2Delivery"]["path"],"SHA256.json"),inputs["r2Delivery"]["manifestSha256"])
for i,p in enumerate(inputs["r2Delivery"]["patches"]): ck(f"r2Patch{i}",p["path"],p["sha256"],p["bytes"])
for i,p in enumerate(inputs["r1bDelivery"]["patches"]): ck(f"r1bPatch{i}",p["path"],p["sha256"],p["bytes"])
for k,v in inputs.get("final16Fixtures",{}).items(): ck("final16:"+k,v["path"],v["sha256"],v.get("bytes"))
res["hashChecks"]=checks
# zip safety/members
z=checks["zip37"]
if z.get("exists"):
    with zipfile.ZipFile(inputs["sealedScriptBaseline"]["path"]) as zf:
        names=zf.namelist()
        res["zip"]={"members":len(names),"declaredMembers":inputs["sealedScriptBaseline"]["members"],
                    "unsafe":[n for n in names if n.startswith("/") or ".." in n.split("/") or ":" in n.split("/")[0]],
                    "testzip":zf.testzip() or "OK"}
# R1b delivery post image
r1b_post = os.path.join(inputs["r1bDelivery"]["path"],"checks","post-image-r1b.json")
if os.path.exists(r1b_post):
    j=json.load(open(r1b_post,encoding="utf-8")); res["r1bDeliveryPostImage"]={"path":r1b_post,"treeSha256":j.get("treeSha256"),"fileCount":j.get("fileCount"),"keys":list(j.keys())}
else:
    cands=[]
    for r_,d_,f_ in os.walk(inputs["r1bDelivery"]["path"]):
        for fn in f_:
            if "post" in fn.lower() or "image" in fn.lower(): cands.append(os.path.join(r_,fn))
    res["r1bDeliveryPostImage"]={"missing":r1b_post,"candidates":cands[:10]}
# rebuild claim file
rb=json.load(open(os.path.join(D,"checks","r1b-rebuild.json"),encoding="utf-8"))
res["r1bRebuild"]={k:rb.get(k) for k in ("expectedFiles","actualFiles","problems","pass","treeSha256")}
# final checks summary
fc=json.load(open(os.path.join(D,"checks","FINAL-CHECKS.json"),encoding="utf-8"))
res["finalChecksKeys"]=list(fc.keys())
res["finalChecks"]={"base":fc.get("base"),"allPassed":fc.get("allPassed"),
  "gates":fc.get("gates"),"historicalR2Counts":fc.get("historicalR2Counts"),"newR3Counts":fc.get("newR3Counts"),
  "notRun":fc.get("notRun"),"semantic":fc.get("semantic")}
dest=os.path.join(r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8","logs","20-ds3-inputs.json")
json.dump(res,open(dest,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps({"hashChecks":{k:{kk:v.get(kk) for kk in ("match","exists","sha256","size")} for k,v in checks.items()},
                  "zip":res.get("zip"),"r1bDeliveryPostImage":res.get("r1bDeliveryPostImage"),"r1bRebuild":res.get("r1bRebuild")},ensure_ascii=False,indent=1))
print("\nFINAL-CHECKS keys:",res["finalChecksKeys"])
print(json.dumps(res["finalChecks"],ensure_ascii=False,indent=1)[:5000])
print("WROTE",dest)
