# -*- coding: utf-8 -*-
import os, json, hashlib, zipfile, re
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
SRC = os.path.join(F16,"candidate-source.zip")
APK = os.path.join(F16,"pipocket-engine16-lead-debug.apk")
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res={}
# APK engine assets (5 claimed) mapped
claimed = ["pi.tgz","npm.tgz","engine_manifest.json","lens-assets.tgz","lens-assets-manifest.json"]
with zipfile.ZipFile(APK) as az, zipfile.ZipFile(SRC) as sz:
    src_names = set(sz.namelist())
    out=[]
    for name in claimed:
        apk_m = "assets/flutter_assets/assets/engine/" + name
        src_m = "app/assets/engine/" + name
        e={"name":name,"apkMember":apk_m,"srcMember":src_m,"apkPresent":apk_m in az.namelist(),"srcPresent":src_m in src_names}
        if e["apkPresent"] and e["srcPresent"]:
            e["apkSha"]=hashlib.sha256(az.read(apk_m)).hexdigest()
            e["srcSha"]=hashlib.sha256(sz.read(src_m)).hexdigest()
            e["equal"]=e["apkSha"]==e["srcSha"]
        out.append(e)
    res["apkEngineAssets"]=out
    # libast_grep
    libs=[n for n in az.namelist() if "libast_grep" in n or "libnode" in n]
    res["apkNativeLibs"]=[{"member":n,"bytes":len(az.read(n)),"sha256":hashlib.sha256(az.read(n)).hexdigest()} for n in libs[:6]]
# raw layout details: first file full keys and window attrs
raw = json.load(open(os.path.join(F16,"tablet","launch-layout.json"), encoding="utf-8"))
res["rawLayout"]={"windows":len(raw),"windowKeys":[sorted(w.keys()) for w in raw]}
app=[w for w in raw if w.get("title")=="PiPocket" or w.get("window-title")=="PiPocket"]
res["rawLayout"]["pipocketWindow"]=app[0] if app else None
# layout analysis recompute check
la=json.load(open(os.path.join(D,"checks/LAYOUT-ANALYSIS.json"),encoding="utf-8"))
comp=[]
for f in la["files"]:
    p=f["path"]
    if os.path.isfile(p):
        raw2=json.load(open(p,encoding="utf-8"))
        total=sum(len(w.get("content") or []) for w in raw2)
        windows=len(raw2)
        appw=[w for w in raw2 if w.get("window-title")=="PiPocket"]
        appnodes=len(appw[0].get("content") or []) if appw else None
        comp.append({"path":os.path.basename(p),"recordedBytes":f["bytes"],"actualBytes":os.path.getsize(p),
                     "recordedWindowCount":f["windowCount"],"actualWindowCount":windows,
                     "recordedTotalNodes":f["totalNodes"],"actualTotalNodes":total,
                     "recordedAppNodes":f["appWindowNodeCount"],"actualAppNodes":appnodes,
                     "recordedSha":f.get("sha256"),"actualSha":sha(p)})
res["layoutRecompute"]=comp
# delivery grep for archived source hashes
needles=["49c9384a","59bc7fe2","13d6e168","a0ee94f6","a31f15e6","28266349","9045dadc","6a872c8d","5759b2e3"]
files=[]
for r_,d_,f_ in os.walk(D):
    for fn in f_:
        p=os.path.join(r_,fn)
        try: t=open(p,encoding="utf-8",errors="ignore").read()
        except OSError: continue
        for n in needles:
            if n in t: files.append({"needle":n,"file":os.path.relpath(p,D).replace("\\","/")})
res["archivedHashBinding"]=files
# debug semantics + commands + latch
for name,key in (("DEBUG-SEMANTICS.json","debugSemantics"),("manual-state/preparation-latch.json","latch")):
    p=os.path.join(F16,"tablet",name)
    res[key]=json.load(open(p,encoding="utf-8")) if os.path.isfile(p) else "missing"
cmd=[]
p=os.path.join(F16,"tablet","manual-state","commands.jsonl")
if os.path.isfile(p):
    for line in open(p,encoding="utf-8"):
        line=line.strip()
        if line:
            try: j=json.loads(line)
            except: continue
            cmd.append({"name":j.get("name"),"argv":j.get("argv"),"exit":j.get("exit")})
res["manualCommands"]=cmd
# operation entries summary + adb invocations
ops=[]
for line in open(os.path.join(D,"OPERATIONS.jsonl"),encoding="utf-8"):
    line=line.strip()
    if not line: continue
    try: ops.append(json.loads(line))
    except: pass
res["operations"]={"count":len(ops),"keys":list(ops[0].keys()) if ops else [],"adbCommands":[]}
for o in ops:
    s=json.dumps(o)
    if "adb" in s.lower():
        # find argv-ish
        res["operations"]["adbCommands"].append({"id":o.get("id") or o.get("opId") or o.get("step"), "argv":o.get("argv"), "exit":o.get("exit")})
res["operations"]["ids"]=[o.get("id") or o.get("opId") or o.get("step") for o in ops]
# inputs summary
inp=json.load(open(os.path.join(D,"INPUTS.json"),encoding="utf-8"))
res["inputsKeys"]=list(inp.keys())
def pick(o,*keys):
    return {k:o.get(k) for k in keys if isinstance(o,dict) and k in o}
res["inputsSummary"]=pick(inp,"worker","round","generatedAt","taskRoot","model","thinking","capabilities","device","dependencies","delivery","source","fixedInputs","notes")
# scripts audit summary
sa=json.load(open(os.path.join(D,"checks/SCRIPTS-AUDIT.json"),encoding="utf-8"))
res["scriptsAuditKeys"]=list(sa.keys())
res["scriptsAuditSummary"]={k:sa[k] for k in ("step","summary","counts","findings","notes") if k in sa}
# source verify summary
sv=json.load(open(os.path.join(D,"checks/SOURCE-VERIFY.json"),encoding="utf-8"))
res["sourceVerifyKeys"]=list(sv.keys())
res["sourceVerifySummary"]={k:sv[k] for k in ("zip","sha256","bytes","members","assets","repos","taskRoot") if k in sv}
json.dump(res, open(os.path.join(ROOT,"logs","45-ds6-evidence2.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:9000])
