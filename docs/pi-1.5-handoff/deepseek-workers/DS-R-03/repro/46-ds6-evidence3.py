# -*- coding: utf-8 -*-
import os, json, hashlib, re, struct
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res={}
# A. find all layout dumps containing window-title in FINAL16
dumps=[]
for r_,d_,f_ in os.walk(F16):
    for fn in f_:
        p=os.path.join(r_,fn)
        if not fn.endswith(".json"): continue
        try: t=open(p,encoding="utf-8",errors="ignore").read(20000)
        except OSError: continue
        if '"window-title"' in t:
            dumps.append(os.path.relpath(p,F16).replace("\\","/"))
res["layoutDumpsInFINAL16"]=sorted(dumps)
# launch.png hash + dimensions
png=os.path.join(F16,"tablet","launch.png")
if os.path.isfile(png):
    data=open(png,"rb").read()
    w=h=None
    if data[:8]==b"\x89PNG\r\n\x1a\n":
        w,h=struct.unpack(">II", data[16:24])
    res["launchPng"]={"exists":True,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"width":w,"height":h}
else:
    res["launchPng"]={"exists":False}
# B. operations log mapping + cleanup + task root
D2 = D
ops=[json.loads(l) for l in open(os.path.join(D2,"OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
logdir=os.path.join(D2,"logs")
mapping=[]
for o in ops:
    for kind in ("stdoutLog","stderrLog"):
        path=o.get(kind)
        if not path: continue
        base=os.path.basename(path.replace("\\","/"))
        cand=os.path.join(logdir,base)
        mapping.append({"op":o.get("op"),"kind":kind,"basename":base,"inDelivery":os.path.isfile(cand),
                        "deliverySha256":sha(cand) if os.path.isfile(cand) else None,
                        "recordedSha256":o.get(kind+"Sha256") if (kind+"Sha256") in o else o.get("stdoutSha256") if kind=="stdoutLog" else o.get("stderrSha256")})
# compute mismatch only when recorded available
mm=[]
for m in mapping:
    if m["inDelivery"] and m["recordedSha256"]:
        if m["deliverySha256"]!=m["recordedSha256"]: mm.append(m)
res["operationsLogs"]={"entries":len(ops),"logEntries":len(mapping),"missingInDelivery":[m for m in mapping if not m["inDelivery"]][:5],"shaMismatch":mm[:5]}
res["taskRootAbsent"]=not os.path.exists(r"D:/PiAndroidTemp/workspaces/DS6-20261106-151803-0lyh5e")
res["cleanupRecord"]=json.load(open(os.path.join(D,"ops","CLEANUP-2026-11-06.json"),encoding="utf-8"))
res["workspaceDirs"]=sorted(os.listdir(r"D:/PiAndroidTemp/workspaces"))
# C. secrets scan in delivery
pats=[re.compile(r"sk-[A-Za-z0-9_\-]{12,}"), re.compile(r"Bearer\s+[A-Za-z0-9._\-]{8,}"), re.compile(r'"(api_?key|authorization|client_?secret|password)"\s*:\s*"[^"]+"', re.I)]
hits=[]
for r_,d_,f_ in os.walk(D):
    for fn in f_:
        p=os.path.join(r_,fn)
        st=os.path.getsize(p)
        if st>3_000_000: continue
        try: t=open(p,encoding="utf-8",errors="ignore").read()
        except OSError: continue
        if "\x00" in t: continue
        for i,line in enumerate(t.splitlines(),1):
            for pat in pats:
                if pat.search(line): hits.append({"file":os.path.relpath(p,D).replace("\\","/"),"line":i,"text":line.strip()[:140]})
res["credentialHits"]={"count":len(hits),"sample":hits[:8]}
# D. ACL report backup keywords
acl=os.path.join(r"F:/workspace/pi-mobile/.ds6-acl-20261106/acl-report-4fe8ff93fb34450e8c9abbf3ff5fd312.jsonl")
lines=[json.loads(l) for l in open(acl,encoding="utf-8") if l.strip()] if os.path.isfile(acl) else []
res["aclReport"]={"lines":len(lines)}
for l in lines:
    s=json.dumps(l,ensure_ascii=False)
    if any(k in s.lower() for k in ("backup","rollback","restore","refused","recovery")):
        res["aclReport"].setdefault("relevant",[]).append({"kind":l.get("kind"),"operation":l.get("operation"),"status":l.get("status"),"reason":(l.get("reason") or "")[:160],"details":json.dumps(l.get("details"),ensure_ascii=False)[:400]})
# E. scripts audit summary fields
sa=json.load(open(os.path.join(D,"checks","SCRIPTS-AUDIT.json"),encoding="utf-8"))
res["scriptsAudit"]={k:sa.get(k) for k in sa.keys() if k!="staticAudit"}
res["scriptsAuditStatic"]=json.dumps(sa.get("staticAudit"),ensure_ascii=False)[:2500]
# F. source verify summary
sv=json.load(open(os.path.join(D,"checks","SOURCE-VERIFY.json"),encoding="utf-8"))
res["sourceVerify"]={k:sv.get(k) for k in sv.keys() if k in ("zip","memberCount","extractedFiles","assets","repos","localProperties","conclusion","scope","note")}
# G. apk old identity evidence summary
ao=json.load(open(os.path.join(D,"checks","APK-OLD-IDENTITY.json"),encoding="utf-8"))
res["apkEvidenceKeys"]=list(ao.keys())
res["apkEvidence"]={k:ao.get(k) for k in ("zip","sha256","bytes","badging","signature","engineAssets","native","installedBaseApk") if k in ao}
json.dump(res,open(os.path.join(ROOT,"logs","46-ds6-evidence3.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
