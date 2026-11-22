# -*- coding: utf-8 -*-
import os, json, hashlib, re
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106161157-76f1"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16-R1"
R0 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16"
ACCEPT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06/accepted-scripts"
TESTS = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06/ds3-r3b/ds3-after-lead16-R3b/tests"
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
def tree_digest(root, rels):
    d={r: sha_file(os.path.join(root,r)) for r in rels}
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode("utf-8")).hexdigest()
res={}
# 1. ARCHIVE-HASHES recompute
ah=json.load(open(os.path.join(D,"checks","ARCHIVE-HASHES.json"),encoding="utf-8"))
entries=ah.get("entries") or ah.get("files") or []
res["archiveHashEntries"]=len(entries)
bad=[]; missing=[]
for e in entries:
    p=e.get("path")
    if not p or not os.path.isfile(p): missing.append(p); continue
    if sha_file(p)!=e.get("sha256"): bad.append({"path":p,"expected":e.get("sha256"),"actual":sha_file(p)})
    if "bytes" in e and os.path.getsize(p)!=e["bytes"]: bad.append({"path":p,"why":"bytes"})
res["archiveHashCheck"]={"entries":len(entries),"mismatch":bad,"missing":missing,"pass":not bad and not missing}
res["archiveCategories"]={}
for e in entries:
    k=e.get("kind") or e.get("category") or ("dump" if "layout" in (e.get("path") or "") else "other")
    rest[k]=None
# coverage check: expected 5 dumps+latch+commands+3 debug semantics+launch.png
paths=[e.get("path","") for e in entries]
res["archiveCoverage"]={"dumps":sum(1 for p in paths if "layout" in p and p.endswith(".json") and "manual" not in p)+sum(1 for p in paths if "layout-" in p),
  "latch":sum(1 for p in paths if "preparation-latch" in p),"commands":sum(1 for p in paths if "commands.jsonl" in p),
  "debugSemantics":sum(1 for p in paths if "DEBUG-SEMANTICS" in p),"launchPng":sum(1 for p in paths if "launch.png" in p)}
# 2. stale 6 grep
stale=[]
for r_,d_,f_ in os.walk(D):
    for fn in f_:
        if fn.endswith((".md",".json",".jsonl",".txt")) and os.path.getsize(os.path.join(r_,fn))<3_000_000:
            p=os.path.join(r_,fn)
            try: t=open(p,encoding="utf-8",errors="ignore").read()
            except OSError: continue
            for pat in ("六份","6 份","6 dumps","six archived","6 archived"):
                if pat in t: stale.append({"file":os.path.relpath(p,D).replace("\\","/"),"pat":pat})
res["staleSix"]={"count":len(stale),"sample":stale[:5]}
# 3. tree recipe
rec=json.load(open(os.path.join(D,"checks","TREE-HASH-RECIPE.json"),encoding="utf-8"))
ident=json.load(open(os.path.join(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06","SCRIPT-IDENTITIES.json"),encoding="utf-8"))
script_files=ident["scriptFiles"]
res["treeRecipe"]={"keys":list(rec.keys()),"recipe":rec.get("recipe") or rec.get("formula")}
res["treeHashes"]={"script":tree_digest(ACCEPT,script_files),"scriptExpected":ident.get("scriptTreeSha256")}
tests=sorted(os.path.relpath(os.path.join(r_,f_),TESTS).replace("\\","/") for r_,d_,fs in os.walk(TESTS) for f_ in fs)
res["treeHashes"]["tests"]=tree_digest(TESTS,tests); res["treeHashes"]["testsExpected"]=ident.get("authorTestsTreeSha256"); res["treeHashes"]["testsFiles"]=len(tests)
# 4. R1 log mapping
lm=json.load(open(os.path.join(D,"checks","R1-LOG-MAPPING.json"),encoding="utf-8"))
res["r1LogMappingKeys"]=list(lm.keys())
res["r1LogMappingSummary"]={"records":lm.get("records") or lm.get("recordCount"),"logNames":lm.get("logNames") or lm.get("uniqueLogs"),"mismatches":lm.get("mismatches"),
  "declared":lm.get("mappingMismatches") if "mappingMismatches" in lm else None}
mism=[]; recs=lm.get("records")
if isinstance(recs,int):
    # records is count; find rows
    rows=lm.get("rows") or lm.get("mapping") or []
else:
    rows=recs or lm.get("rows") or []
for row in rows:
    for side in ("stdout","stderr"):
        f=row.get(side+"File") or row.get(side+"Log")
        hh=row.get(side+"Sha256") or row.get(side+"sha256")
        if f and hh:
            base=os.path.basename(str(f).replace("\\","/"))
            p=os.path.join(D,"logs",base)
            if not os.path.isfile(p): mism.append({"missing":base}); continue
            if sha_file(p)!=hh: mism.append({"file":base,"expected":hh,"actual":sha_file(p)})
res["r1LogMappingRecompute"]={"mismatch":mism,"checked":len(mism)==0}
# 5. R0 history mismatch count
r0ops=[json.loads(l) for l in open(os.path.join(D,"ops","R0-OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
r0logs={fn:sha_file(os.path.join(D,"logs",fn)) for fn in os.listdir(os.path.join(D,"logs")) if os.path.isfile(os.path.join(D,"logs",fn))}
mm=[]; checked=0
for o in r0ops:
    for side in ("stdoutLog","stderrLog"):
        v=o.get(side)
        if not v: continue
        base=os.path.basename(str(v).replace("\\","/"))
        hh=o.get(side.replace("Log","Sha256")) or o.get(side.replace("Log","Sha256").lower())
        if not hh: continue
        checked+=1
        if base in r0logs and r0logs[base]!=hh: mm.append({"op":o.get("op"),"side":side,"file":base})
        elif base not in r0logs: mm.append({"op":o.get("op"),"side":side,"file":base,"missing":True})
res["r0History"]={"records":len(r0ops),"logFieldMappings":checked,"mismatchRecords":len({(m.get("op"),m.get("side")) for m in mm}),"mismatch":mm[:10],"declared":4}
# 6. old delivery unchanged
oldmf=json.load(open(os.path.join(R0,"SHA256.json"),encoding="utf-8"))
rows=oldmf.get("rows") or oldmf.get("files") or []
oldbad=[]
for row in rows:
    p=os.path.join(R0,row["path"])
    if not os.path.isfile(p) or sha_file(p)!=row.get("sha256"): oldbad.append(row.get("path"))
res["oldDeliveryUnchanged"]={"rows":len(rows),"problems":oldbad,"manifestSha256":sha_file(os.path.join(R0,"SHA256.json"))}
# 7. accepted-scripts unchanged
smis=[]; smissing=0
for rel,h in script_files.items():
    p=os.path.join(ACCEPT,rel)
    if not os.path.isfile(p): smissing+=1; continue
    if sha_file(p)!=h: smis.append(rel)
fixture=os.path.join(ACCEPT,"fixtures/faux-server-r2.mjs")
res["r3b"]={"scripts":len(script_files),"missing":smissing,"mismatch":smis,"fixtureSha256":sha_file(fixture) if os.path.isfile(fixture) else None,"fixtureExpected":"931d38f6a5061f7de0c9ff89050e110fe28265d101fa90e9bfee3e1f9f52652d"}
# 8. device state evidence
ds=json.load(open(os.path.join(D,"checks","DEVICE-STATE-R1.json"),encoding="utf-8"))
res["deviceState"]={"targetSerial":ds.get("targetSerial"),"visible":ds.get("tabletVisible"),"adbLines":ds.get("adbDevices",{}).get("lines"),"stdoutMd5":ds.get("adbDevices",{}).get("stdoutMd5"),
 "identity":ds.get("readOnlyIdentity"),"wmSize":ds.get("wmSize"),"focus":ds.get("currentFocusLines"),"note":ds.get("note")}
# 9. operations command audit
ops=[json.loads(l) for l in open(os.path.join(D,"OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
res["opsCount"]=len(ops)
adbcmds=[]; risky=[]
for o in ops:
    s=json.dumps(o).lower()
    if "adb" in s:
        adbcmds.append(o.get("op") or o.get("name"))
    for bad in ("install","uninstall","input keyevent","input tap","screencap","uiautomator dump","pm uninstall","am force-stop"):
        if bad in s: risky.append({"op":o.get("op") or o.get("name"),"pattern":bad})
res["opsAdbOps"]=adbcmds; res["opsRiskyPatterns"]=risky
# 10. ui-diag / open-items / report checks
ui=json.load(open(os.path.join(D,"checks","UI-COLLECTION-DIAGNOSIS.json"),encoding="utf-8"))
uitxt=json.dumps(ui,ensure_ascii=False)
res["uiDiag"]={"dumpCount":ui.get("dumpCount"),"hasPhoneClaim":("phone dumps" in uitxt),"hasPipocketCount":("pipocketWindowNodeCount" in uitxt),"l4":ui.get("rootCauseStatus") or ui.get("l4")}
oi=json.load(open(os.path.join(D,"OPEN-ITEMS.json"),encoding="utf-8"))
res["openItems"]={"count":len(oi) if isinstance(oi,list) else len(oi.get("items",[])),"ids":[i.get("id") for i in (oi if isinstance(oi,list) else oi.get("items",[]))]}
rep=open(os.path.join(D,"REPORT.md"),encoding="utf-8").read()
res["report"]={"hasStaleAbsent":bool(re.search(r"平板(仍|依旧)?(不可见|离线)|tablet (still )?(absent|offline)", rep)),"mentionsVisible":("已可见" in rep or "visible" in rep),"mentions15":("15/15" in rep or "15 项" in rep)}
inp=json.load(open(os.path.join(D,"INPUTS.json"),encoding="utf-8"))
res["inputs"]={"keys":list(inp.keys()),"hasRerunStatement":("r1RerunStatement" in json.dumps(inp))}
# 11. cleanup / task root
cl=json.load(open(os.path.join(D,"ops","CLEANUP-2026-11-06.json"),encoding="utf-8")) if os.path.isfile(os.path.join(D,"ops","CLEANUP-2026-11-06.json")) else None
res["cleanup"]=cl
res["taskRootAbsent"]=not os.path.exists(r"D:/PiAndroidTemp/workspaces/DS6-20261106-151803-0lyh5e")
res["r1TaskRoots"]=sorted([x for x in os.listdir(r"D:/PiAndroidTemp/workspaces") if x.startswith("DS6")])
json.dump(res,open(os.path.join(ROOT,"logs","71-ds6r1-verify.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
