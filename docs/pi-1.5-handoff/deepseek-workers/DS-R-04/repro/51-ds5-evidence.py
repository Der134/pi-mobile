# -*- coding: utf-8 -*-
import os, json, hashlib, zipfile
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
DISP_PREP = r"D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106"
DISP_R2 = r"D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2"
REL = r"F:/workspace/pi-mobile/pipocket/releases/pipocket-v1.4.4-reviewed-arm64-release.apk"
KS = r"F:/workspace/pipocket-rel-build/releases/pipocket-release.keystore"
KP = r"F:/workspace/pi-mobile/pipocket/app/android/key.properties"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
def ent(p, expected):
    e={"path":p,"exists":os.path.isfile(p)}
    if e["exists"]:
        e["bytes"]=os.path.getsize(p); e["sha256"]=sha(p); e["expected"]=expected; e["match"]=e["sha256"]==expected
    return e
res={}
res["dispatchPrep"]={"dir":DISP_PREP,"exists":os.path.isdir(DISP_PREP)}
if os.path.isdir(DISP_PREP):
    mp=os.path.join(DISP_PREP,"SHA256.json")
    e={"manifestExists":os.path.isfile(mp)}
    if e["manifestExists"]:
        raw=open(mp,"rb").read(); m=json.loads(raw)
        files=m.get("files")
        if isinstance(files,dict): listed={k:(v if isinstance(v,str) else v.get("sha256")) for k,v in files.items()}
        else: listed={r["path"]:r.get("sha256") for r in files}
        e.update({"manifestSha256":hashlib.sha256(raw).hexdigest(),"listed":len(listed),"declared":m.get("fileCount")})
        bad=[]; missing=[]
        for rel,h in listed.items():
            p=os.path.join(DISP_PREP,rel)
            if not os.path.isfile(p): missing.append(rel); continue
            if sha(p)!=h: bad.append(rel)
        e["missing"]=missing; e["mismatch"]=bad
    res["dispatchPrep"]=e
res["fixed"]={
 "sourceZip":ent(os.path.join(F16,"candidate-source.zip"),"7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"),
 "baselineApk":ent(os.path.join(F16,"pipocket-engine16-lead-debug.apk"),"59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a"),
 "releaseApk":ent(REL,"ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7"),
 "keystore":ent(KS,"03d10758"),
 "keyProperties":ent(KP,"f6a2e18a"),
 "ds1ReceiptEntry":ent(r"D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/files/entry/Run-IsolatedHostCase.ps1","7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80"),
 "officialBuildScript":ent(os.path.join(DISP_R2,"build","build-current-runtime-bundle.mjs"),"14eb4c83a61b2fef9ad6ab678c02dbc064b44ae05e500c399324a6efddb251e4"),
 "officialOauthLoad":ent(os.path.join(DISP_R2,"build","official-oauth-load.ts"),"8417cf2dea16b38f94ccb6c21ae1c4e6b4104370093c32b8dfe77747763b3f9c"),
 "officialSafeWrapper":ent(os.path.join(DISP_R2,"build","run-safe-build-corrected.py"),"1876b689791446c4cb950e91162c48d69176eba432f0745c1abe7e5fb3a1d91b"),
}
# delivered inputs
res["deliveredInputs"]=[]
indir=os.path.join(D5,"inputs")
for r_,d_,f_ in os.walk(indir):
    for fn in f_:
        p=os.path.join(r_,fn); rel=os.path.relpath(p,D5).replace("\\","/")
        res["deliveredInputs"].append({"path":rel,"bytes":os.path.getsize(p),"sha256":sha(p)})
# ds4 zip details
dzip=os.path.join(D5,"inputs","ds4-schema-documents-bundle-runtime.zip")
if os.path.isfile(dzip):
    e={"sha256":sha(dzip),"bytes":os.path.getsize(dzip)}
    with zipfile.ZipFile(dzip) as z:
        names=z.namelist(); e["members"]=len([n for n in names if not n.endswith("/")]); e["testzip"]=z.testzip() or "OK"
    e["expected"]="ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87"
    e["match"]=e["sha256"]==e["expected"]
    res["ds4RuntimeZip"]=e
# DS4 patches delivered
res["ds4Patches"]=[]
for fn in sorted(os.listdir(os.path.join(D5,"patches","ds4"))) if os.path.isdir(os.path.join(D5,"patches","ds4")) else []:
    p=os.path.join(D5,"patches","ds4",fn)
    if os.path.isfile(p): res["ds4Patches"].append({"name":fn,"bytes":os.path.getsize(p),"sha256":sha(p)})
# operations/log mapping + scans
ops=[json.loads(l) for l in open(os.path.join(D5,"OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
res["operations"]={"count":len(ops),"keys":list(ops[0].keys()) if ops else []}
logdir=os.path.join(D5,"logs")
mapping=[]
for o in ops:
    for kind in ("stdoutLog","stderrLog"):
        v=o.get(kind)
        if not v: continue
        base=os.path.basename(str(v).replace("\\","/")); cand=os.path.join(logdir,base)
        mapping.append({"op":o.get("op") or o.get("id"),"kind":kind,"basename":base,"inDelivery":os.path.isfile(cand)})
res["operations"]["logEntries"]=len(mapping)
res["operations"]["missingLogs"]=[m for m in mapping if not m["inDelivery"]][:10]
# scans for device/network/credentials in delivery
pats={"adb":[r"\badb\b"],"install":[r"pm install|adb install|uninstall"],"network":[r"https?://[^\s)]+"],"sk":[r"sk-[A-Za-z0-9_\-]{12,}"],"keystore":[r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY"]}
hits={k:[] for k in pats}
import re
for r_,d_,f_ in os.walk(D5):
    for fn in f_:
        p=os.path.join(r_,fn); sz=os.path.getsize(p)
        if sz>2_000_000: continue
        try: t=open(p,encoding="utf-8",errors="ignore").read()
        except OSError: continue
        if "\x00" in t: continue
        for k,pl in pats.items():
            for pat in pl:
                for i,line in enumerate(t.splitlines(),1):
                    if re.search(pat,line): hits[k].append({"file":os.path.relpath(p,D5).replace("\\","/"),"line":i,"text":line.strip()[:120]})
res["scans"]={k:{"count":len(v),"sample":v[:5]} for k,v in hits.items()}
# cleanup
res["cleanup"]=json.load(open(os.path.join(D5,"CLEANUP.json"),encoding="utf-8")) if os.path.isfile(os.path.join(D5,"CLEANUP.json")) else "missing"
res["taskRootAbsent"]=not os.path.exists(r"D:/PiAndroidTemp/workspaces/DS5-2c1ac9e16e347716")
json.dump(res,open(os.path.join(ROOT,"logs","51-ds5-evidence.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
