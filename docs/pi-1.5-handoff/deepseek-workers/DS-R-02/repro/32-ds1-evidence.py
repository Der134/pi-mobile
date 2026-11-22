# -*- coding: utf-8 -*-
import os, json, hashlib, subprocess
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106135656-aa32"
R = os.path.join(ROOT, "repro", "ds1r4", "root")
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4"
DISP = r"D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2"
R3 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res={}
# 1. compare my step1 vs delivered
mine=json.load(open(os.path.join(R,"checks","step1","STEP1-GATES.json"),encoding="utf-8"))
theirs=json.load(open(os.path.join(D,"checks","step1","STEP1-GATES.json"),encoding="utf-8"))
res["step1Compare"]={
 "mineOk":mine.get("ok"),"theirsOk":theirs.get("ok"),
 "afterShaEqual": mine["detail"]["steps"]["patchApply"]["afterSha256"]==theirs["detail"]["steps"]["patchApply"]["afterSha256"],
 "afterEqualsCandidate": mine["detail"]["steps"]["patchApply"]["afterEqualsLeaderCandidate"],
 "matrixEqual": mine["detail"]["steps"]["matrix"]==theirs["detail"]["steps"]["matrix"],
 "jobBeforeExit": mine["detail"]["steps"]["jobGatesBefore"]["exit"],
 "jobAfterExit": mine["detail"]["steps"]["jobGatesAfterPatch"]["exit"],
 "handshakeExit": mine["detail"]["steps"]["handshakeBefore"]["exit"],
 "theirsJobBefore": theirs["detail"]["steps"]["jobGatesBefore"]["exit"],
 "theirsJobAfter": theirs["detail"]["steps"]["jobGatesAfterPatch"]["exit"]}
# 2. compare my entry-static vs delivered
me=json.load(open(os.path.join(R,"checks","entry","ENTRY-STATIC-R4.json"),encoding="utf-8"))
th=json.load(open(os.path.join(D,"checks/entry/ENTRY-STATIC-R4.json"),encoding="utf-8"))
res["entryStaticCompare"]={"mineOk":me["ok"],"theirsOk":th["ok"],
 "parserErrors":me["detail"]["parserErrors"],"leaderGateExit":me["detail"]["leaderGateCheckExit"],
 "matrixEqual": me["detail"]["matrix"]==th["detail"]["matrix"],
 "markersEqual": me["detail"]["markers"]==th["detail"]["markers"],
 "hasGotoRunFallback": me["detail"]["hasGotoRunFallback"], "uniqueNonceInPaths": me["detail"]["uniqueNonceInPaths"]}
# 3. original assertions + added files
oa=json.load(open(os.path.join(D,"checks/ORIGINAL-ASSERTIONS-R4.json"),encoding="utf-8"))
cats={}
for a in oa.get("addedFiles",[]): cats[a.get("category")]=cats.get(a.get("category"),0)+1
res["originalAssertions"]={"ok":oa.get("ok"),"zipMembers":oa.get("zipMembers"),"zipMemberMismatches":len(oa.get("zipMemberMismatches") or []),
 "appLibMembers":oa["productSource"]["appLibMembers"],"allIdentical":oa["productSource"]["allIdentical"],
 "exact":oa["exactAssertions"],"addedCategories":cats,"unexpectedAdded":oa.get("unexpectedAdded"),
 "assetHashes":oa.get("assetHashes")}
# 4. delivery has no product dirs and no app/lib files
prod=[]
for r_,d_,f_ in os.walk(D):
    for fn in f_:
        rel=os.path.relpath(os.path.join(r_,fn),D).replace("\\","/")
        if rel.startswith("app/") or rel.startswith("ondevice-android/"): prod.append(rel)
res["deliveryProductPaths"]={"count":len(prod),"sample":prod[:10]}
# 5. cleanup + acl
res["cleanup"]={"target":"D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3","absent":not os.path.exists("D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3")}
acl=r"F:/workspace/acl-recovery-DS1-20261106"
res["aclRecord"]={"exists":os.path.isdir(acl),"files":os.listdir(acl)[:10] if os.path.isdir(acl) else []}
# 6. R3 gate matrix ids vs R4 real case ids
r3files=[f for f in os.listdir(os.path.join(R3,"checks")) if "MATRIX" in f or "matrix" in f]
res["r3ChecksCandidates"]=r3files
r3ids=[]; r3expect={}
for f in r3files:
    try:
        j=json.load(open(os.path.join(R3,"checks",f),encoding="utf-8"))
        def walk(o):
            if isinstance(o,dict):
                if "id" in o and isinstance(o.get("id"),str) and o["id"].startswith("gate-"): r3ids.append(o["id"]); 
                for v in o.values(): walk(v)
            elif isinstance(o,list):
                for v in o: walk(v)
        walk(j)
    except Exception as e: pass
res["r3GateIds"]=sorted(set(r3ids))
# 7. dispatch input hashes vs claims
claims={
 "dispatchDS1":(os.path.join(DISP,"DS1.md"),"0d9be02502f13001a01d604a5b16e76040ea6aeca79f9cab22f1fae1a9dec218"),
 "review":(os.path.join(DISP,"DS1-REVIEW.md"),"36de29a6d057cfe6d71f7151ed3e15bfde9cf42469ca40767f018bcc51389554"),
 "correction":(os.path.join(DISP,"DS1-CORRECTION.json"),"52fabc03d45382b897e0bf86c515c8e85682f8ec399c9b3526f7df513538432b"),
 "leaderGates":(os.path.join(DISP,"check-job-gates.ps1"),"150041f55eb87d3ab9d65a017074d7fc0d56eb5e4bdb22f671bb1c174dbc9282"),
 "leaderHandshake":(os.path.join(DISP,"check-handshake.ps1"),"8fa225cd4ce0aa1e5343854e56edf39a513fd2aeb07613e654cbaee0cfb1625f"),
 "leaderPatch":(os.path.join(DISP,"DS1-job-result-gates.patch"),"18a585be4d70309ea5f25d6cf0f5775979671b87290d8a371936af0b68ef010e"),
 "r3Entry":(os.path.join(R3,"entry","Run-IsolatedHostCase.ps1"),"c31ef59c5fc98015afb9d1713914c3d16001fe26402ac8e29b2bff4a33655edf"),
 "r3Manifest":(os.path.join(R3,"SHA256.json"),"d7e62b7abad62c624c759705aa98373b9adc5efbeba5cc8094977c008bdcb38a"),
}
chk={}
for k,(p,exp) in claims.items():
    chk[k]={"exists":os.path.isfile(p),"sha":sha(p) if os.path.isfile(p) else None,"expected":exp,"match":os.path.isfile(p) and sha(p)==exp}
res["inputHashes"]=chk
# 8. probes hashes vs delivered FIXTURES-R4
fx=json.load(open(os.path.join(D,"checks/FIXTURES-R4.json"),encoding="utf-8"))
probeChk=[]
for name,info in (fx.get("fixtures",{}).get("cmdProbes") or {}).items():
    p=os.path.join(R,"probes",name)
    e={"name":name,"exists":os.path.isfile(p)}
    if e["exists"]: e["sha"]=sha(p); e["expected"]=info.get("sha256"); e["match"]=e["sha"]==info.get("sha256")
    probeChk.append(e)
res["probeHashes"]=probeChk
# 9. all *R4 matrices entry sha
entries={}
for f in os.listdir(os.path.join(D,"checks")):
    if f.endswith("R4.json"):
        try:
            j=json.load(open(os.path.join(D,"checks",f),encoding="utf-8"))
            e=j.get("entrySha256") or (j.get("killOnClose") or {}).get("entrySha256")
            entries[f]=e
        except Exception: pass
res["matrixEntrySha"]=entries
json.dump(res,open(os.path.join(ROOT,"logs","32-ds1-evidence-check.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:8000])
