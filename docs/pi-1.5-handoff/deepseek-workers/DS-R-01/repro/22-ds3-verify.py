# -*- coding: utf-8 -*-
"""DS3-R3: compare my independent replay artifacts with the delivered evidence; verify hash-method question, absences, repo state."""
import os, json, hashlib, subprocess
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
RUN = os.path.join(ROOT,"repro","ds3-r3","run1")
def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
def load(p): return json.load(open(p,encoding="utf-8"))
res={}
dfinal=load(os.path.join(D,"checks","FINAL-CHECKS.json"))
rfinal=load(os.path.join(RUN,"checks","FINAL-CHECKS.json"))
res["finalChecks"]={
 "gatesEqual": dfinal["gates"]==rfinal["gates"],
 "countsEqual": dfinal["newR3Counts"]==rfinal["newR3Counts"],
 "historicalEqual": dfinal["historicalR2Counts"]==rfinal["historicalR2Counts"],
 "notRunEqual": dfinal["notRun"]==rfinal["notRun"],
 "inputs": {"delivery":dfinal["inputs"],"mine":rfinal["inputs"],"equal":dfinal["inputs"]["r2PostImageTree"]==rfinal["inputs"]["r2PostImageTree"] and dfinal["inputs"]["r3PostImageTree"]==rfinal["inputs"]["r3PostImageTree"] and dfinal["inputs"]["r1bTree"]==rfinal["inputs"]["r1bTree"]},
 "deliveryTrees": {"delivery":dfinal["delivery"],"mine":rfinal["delivery"],"testsEqual":dfinal["delivery"]["testsTreeSha256"]==rfinal["delivery"]["testsTreeSha256"],"patchesEqual":dfinal["delivery"]["patchesTreeSha256"]==rfinal["delivery"]["patchesTreeSha256"]},
}
# compare real-request deterministic parts
dr=load(os.path.join(D,"checks","real-request-contract.json"))
rr=load(os.path.join(RUN,"checks","real-request-contract.json"))
res["realRequest"]={"expectedEqual":dr["expected"]==rr["expected"],
                    "workerResultsEqual":dr["workerResults"]==rr["workerResults"],
                    "allExpectedMine":rr.get("allExpected")}
# metadata/equivalence summaries
dm=load(os.path.join(D,"checks","metadata","run1","metadata-check.json"))
rm=load(os.path.join(RUN,"checks","metadata","run1","metadata-check.json"))
res["metadata"]={"summaryMine":rm["summary"],"negativesMine":[n["name"] for n in rm["negatives"]],"namesEqual":[c["name"] for c in dm["checks"]]==[c["name"] for c in rm["checks"]]}
de=load(os.path.join(D,"checks","equivalence","run1","equivalence.json"))
re=load(os.path.join(RUN,"checks","equivalence","run1","equivalence.json"))
res["equivalence"]={"summaryMine":re["summary"],"pairsMine":len(re["pairs"]),"negativesMine":[n["name"] for n in re["negatives"]],"checksEqual":[c["name"] for c in de["checks"]]==[c["name"] for c in re["checks"]]}
# cli suite added names + resume checks
dc=load(os.path.join(D,"checks","cli-suite-r3.json"))
rc=load(os.path.join(RUN,"checks","cli-suite-r3.json"))
def names(cli, phase=None):
    out=[]
    for rep,v in cli["reports"].items():
        for c in v.get("checks",[]):
            if phase is None or c.get("phase")==phase: out.append(rep+"|"+c["name"])
    return out
res["cli"]={"summaryMine":rc["summary"],"origNamesEqual":sorted(names(dc,"original"))==sorted(names(rc,"original")),
            "addedEqual":sorted(names(dc))==sorted(names(rc)) if False else sorted(names(dc,"R3-added"))==sorted(names(rc,"R3-added")),
            "addedChecksMine":names(rc,"R3-added")}
# r1b tree digest variants
r1b=os.path.join(RUN,"r1b")
tree={}
for r_,d_,f_ in os.walk(r1b):
    for fn in f_:
        p=os.path.join(r_,fn); rel=os.path.relpath(p,r1b).replace("\\","/")
        if "__pycache__" in rel: continue
        tree[rel]=sha256(p)
d_new=hashlib.sha256(json.dumps(tree,sort_keys=True).encode()).hexdigest()
variants={
 "json_sortkeys": d_new,
 "json_indent1": hashlib.sha256(json.dumps(tree,indent=1,sort_keys=True).encode()).hexdigest(),
 "lines_sp2": hashlib.sha256("".join("%s  %s\n"%(k,tree[k]) for k in sorted(tree)).encode()).hexdigest(),
 "lines_sp1": hashlib.sha256("".join("%s %s\n"%(k,tree[k]) for k in sorted(tree)).encode()).hexdigest(),
 "concat": hashlib.sha256("".join(tree[k] for k in sorted(tree)).encode()).hexdigest(),
 "concat_name_sha": hashlib.sha256("".join(k+tree[k] for k in sorted(tree)).encode()).hexdigest(),
}
res["r1b"]={"files":len(tree),"digest_variants":variants,
            "deliveryInputsClaim":"0629addad4ca40df47d78c96f82d13ef64fad219d934ea1ac980b14443ab1f68",
            "myFinalChecksClaim":rfinal["inputs"]["r1bTree"],
            "matches0629":{k:v for k,v in variants.items() if v=="0629addad4ca40df47d78c96f82d13ef64fad219d934ea1ac980b14443ab1f68"},
            "matches69ff":{k:v for k,v in variants.items() if v=="69ffb03a6ba85cb620a6dedf2ec673fdf28719b8542d5ba2d9ba00682a910964"}}
# cleanup paths absent
seal=load(os.path.join(D,"checks","SEAL-VERIFY-FINAL.json"))
res["cleanup"]={"paths":[{"path":x["path"],"absentNow":not os.path.exists(x["path"])} for x in seal["cleanup"]["removed"]],
                "pass":seal.get("deliverySealedAndVerified")}
# repo states
def git(args):
    p=subprocess.run(["git","-C",args[0]]+args[1:],capture_output=True,text=True)
    return p.stdout.strip()
res["repos"]={"pi-mobile_head":git([r"F:/workspace/pi-mobile","rev-parse","HEAD"]),
              "pi-mobile_status_lines":len(git([r"F:/workspace/pi-mobile","status","--porcelain"]).splitlines()),
              "pipocket_head":git([r"F:/workspace/pi-mobile/pipocket","rev-parse","HEAD"]),
              "pipocket_status_lines":len(git([r"F:/workspace/pi-mobile/pipocket","status","--porcelain"]).splitlines())}
# delivery manifest still sealed
res["deliveryManifestSha256"]=sha256(os.path.join(D,"SHA256.json"))
# fixtures claimed hashes
fx={}
for rel in ("fixtures/faux-server-r2.mjs","fixtures/faux-server-r2.patch","fixtures/CONTRACT-DISCONNECT.json"):
    fx[rel]=sha256(os.path.join(D,rel))
res["fixtures"]=fx
dest=os.path.join(ROOT,"logs","22-ds3-verify.json")
json.dump(res,open(dest,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
print("WROTE",dest)
