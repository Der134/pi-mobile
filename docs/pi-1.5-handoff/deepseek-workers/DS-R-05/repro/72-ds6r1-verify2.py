# -*- coding: utf-8 -*-
import os, json, hashlib
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106161157-76f1"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16-R1"
ACCEPT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06/accepted-scripts"
DISP = r"D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res={}
# archive hashes
ah=json.load(open(os.path.join(D,"checks","ARCHIVE-HASHES.json"),encoding="utf-8"))
check=[]
def verify(path, expected, label):
    e={"label":label,"path":path,"expected":expected}
    e["exists"]=os.path.isfile(path)
    if e["exists"]:
        e["actual"]=sha(path); e["bytes"]=os.path.getsize(path); e["match"]=e["actual"]==expected
    check.append(e)
for d in ah.get("dumpFiles",[]): verify(d["path"], d["sha256"], "dump:"+os.path.basename(d["path"]))
for f in ah.get("archiveFiles",[]):
    if isinstance(f,dict): verify(f.get("path"), f.get("sha256"), "archive:"+os.path.basename(f.get("path","")))
cl=ah.get("commandLog")
if isinstance(cl,dict): verify(cl.get("path"), cl.get("sha256"), "commands.jsonl")
for k in ("launchOriginal","launchViewedThumbnail"):
    v=ah.get(k)
    if isinstance(v,dict) and v.get("path"): verify(v["path"], v.get("sha256"), k)
res["archiveVerify"]={"checked":len(check),"mismatch":[c for c in check if not c.get("match")],"missing":[c for c in check if not c.get("exists")],
  "allMatch":all(c.get("match") for c in check)}
res["archiveCoverage"]={"dumpFiles":len(ah.get("dumpFiles",[])),"archiveFiles":len(ah.get("archiveFiles",[])),
  "hasCommandLog":bool(ah.get("commandLog")),"launchOriginal":ah.get("launchOriginal"),"launchThumbnail":ah.get("launchViewedThumbnail")}
# tree tests: locate 13 files
test_names=json.load(open(os.path.join(D,"checks","TREE-HASH-RECIPE.json"),encoding="utf-8"))["testsTree"]["testFileList"]
found=None
for base in [DISP+"/accepted-scripts", ACCEPT, DISP, r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3b", r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06"]:
    for r_,d_,f_ in os.walk(base):
        if set(test_names).issubset(set(f_)):
            found=r_; break
    if found: break
res["testsTreeDir"]=found
if found:
    m={n:sha(os.path.join(found,n)) for n in test_names}
    res["testsTreeHash"]=hashlib.sha256(json.dumps(m,sort_keys=True).encode("utf-8")).hexdigest()
    res["testsTreeExpected"]="f1132e05cf585c854324dee2e12657e3050bbd5d365410ee2375b61715bcac04"
# r1 log mapping
lm=json.load(open(os.path.join(D,"checks","R1-LOG-MAPPING.json"),encoding="utf-8"))
mm=[]; names=set(); files=[]
for c in lm.get("checks",[]):
    for side in ("stdout","stderr"):
        s=c.get(side) or {}
        f=s.get("file"); h=s.get("expected") or s.get("sha256")
        if f and h:
            names.add(os.path.basename(f)); files.append(f)
            p=os.path.join(D,f)
            if not os.path.isfile(p): mm.append({"file":f,"why":"missing"}); continue
            if sha(p)!=h: mm.append({"file":f,"expected":h,"actual":sha(p)})
res["r1LogMapping"]={"records":lm.get("records"),"recordsWithLogs":lm.get("recordsWithLogs"),"uniqueLogNamesDeclared":lm.get("uniqueLogNames"),
  "uniqueFilesObserved":len(names),"mismatch":mm,"declaredMismatchCount":lm.get("mismatchCount")}
# operations read-only check via device-state log
dslog=os.path.join(D,"logs","device-state.stdout.txt")
dtxt=open(dslog,encoding="utf-8",errors="ignore").read() if os.path.isfile(dslog) else ""
res["deviceStateLog"]={"exists":bool(dtxt),"length":len(dtxt),
  "hasAdbDevices":("adb devices" in dtxt.lower() or "list of devices" in dtxt.lower()),
  "hasGetprop":("getprop" in dtxt.lower()),"hasWmSize":("wm size" in dtxt.lower() or "physical size" in dtxt.lower()),
  "hasDumpsys":("dumpsys" in dtxt.lower()),"hasInput":("input keyevent" in dtxt.lower() or "input tap" in dtxt.lower()),
  "hasInstall":(" install " in dtxt.lower() or "pm install" in dtxt.lower()),"sample":dtxt[:400]}
ops=[json.loads(l) for l in open(os.path.join(D,"OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
op_last=ops[-1]
res["r1Cleanup"]={"op":op_last.get("op"),"argv":op_last.get("argv"),"exit":op_last.get("exitCode"),"result":op_last.get("result"),
  "stdoutLog":op_last.get("stdoutLog"),"files":op_last.get("fileCount") or op_last.get("files"),"taskRoot":op_last.get("taskRoot")}
res["r1TaskRootsPresent"]=[x for x in os.listdir(r"D:/PiAndroidTemp/workspaces") if x.startswith("DS6")]
# open items notes owners, ui diag details
oi=json.load(open(os.path.join(D,"OPEN-ITEMS.json"),encoding="utf-8"))
items=oi if isinstance(oi,list) else oi.get("items",[])
res["openItemNotes"]=[{k:i.get(k) for k in ("id","owner","closeWhen","status")} for i in items if i.get("id") in ("NOTE-ACL-DIR","NOTE-TEMP-DIRS","ACL-RESIDUAL","TABLET-COLLECTION")]
ui=json.load(open(os.path.join(D,"checks","UI-COLLECTION-DIAGNOSIS.json"),encoding="utf-8"))
res["uiDiag"]={"keys":list(ui.keys()),"dumpCount":ui.get("dumpCount"),"pipocket":ui.get("pipocketWindowNodeCount") or ui.get("appWindowNodeCount"),
  "evidencePath":(json.dumps(ui).count("checks/LAYOUT-ANALYSIS.json")),"phoneDumps":("phone dumps" in json.dumps(ui).lower()),
  "h1":ui.get("rankedHypotheses") if "rankedHypotheses" in ui else ui.get("h1")}
# report file count wording
rep=open(os.path.join(D,"REPORT.md"),encoding="utf-8").read()
import re
for m in re.finditer(r"[^\n]{0,120}(62|63)\s*(?:文件|files)[^\n]{0,120}", rep): res.setdefault("reportCounts",[]).append(m.group(0).strip())
res["r1VerifyDeviceCheck"]=[c for c in json.load(open(os.path.join(D,"checks","R1-VERIFY.json"),encoding="utf-8"))["checks"] if c["id"]=="R1-DEVICE-OBSERVATION"]
json.dump(res,open(os.path.join(ROOT,"logs","72-ds6r1-verify2.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:8000])
