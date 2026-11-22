# -*- coding: utf-8 -*-
"""DS3-R3: docs patch fidelity, seal tree hash reproduction, scope/safety scans."""
import os, json, hashlib, shutil, subprocess, re, datetime
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
R2 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2"
RUN = os.path.join(ROOT,"repro","ds3-r3","run1")
WORK = os.path.join(ROOT,"repro","ds3-r3","docscheck")
def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res={}
# a) docs patch fidelity: copy R2 docs files, apply patch, compare post images
if os.path.exists(WORK): shutil.rmtree(WORK)
os.makedirs(WORK)
r2docs=os.path.join(R2,"docs")
copied=[]
if os.path.isdir(r2docs):
    for fn in os.listdir(r2docs):
        src=os.path.join(r2docs,fn)
        if os.path.isfile(src):
            os.makedirs(os.path.join(WORK,"docs"),exist_ok=True)
            shutil.copy2(src,os.path.join(WORK,"docs",fn)); copied.append(fn)
res["docsPatch"]={"r2DocsFiles":copied}
patch=os.path.join(D,"patches","DS3-R3-docs-narrow.patch")
subprocess.run(["git","init","-q"],cwd=WORK)
subprocess.run(["git","add","-A"],cwd=WORK)
chk=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",patch],cwd=WORK,capture_output=True,text=True)
res["docsPatch"]["strictCheck"]={"exit":chk.returncode,"stderr":chk.stderr.strip()[:500]}
if chk.returncode!=0:
    ib=subprocess.run(["git","-c","core.autocrlf=false","apply","--check","--ignore-whitespace",patch],cwd=WORK,capture_output=True,text=True)
    res["docsPatch"]["ignoreWhitespaceCheck"]={"exit":ib.returncode,"stderr":ib.stderr.strip()[:500]}
    norm=os.path.join(WORK,"docs.normalized-lf.patch")
    open(norm,"wb").write(open(patch,"rb").read().replace(b"\r\n",b"\n"))
    chk2=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",norm],cwd=WORK,capture_output=True,text=True)
    res["docsPatch"]["normalizedCheck"]={"exit":chk2.returncode,"stderr":chk2.stderr.strip()[:500]}
    if chk2.returncode==0:
        ap=subprocess.run(["git","-c","core.autocrlf=false","apply",norm],cwd=WORK,capture_output=True,text=True)
        res["docsPatch"]["normalizedApply"]={"exit":ap.returncode,"stderr":ap.stderr.strip()[:500]}
else:
    ap=subprocess.run(["git","-c","core.autocrlf=false","apply",patch],cwd=WORK,capture_output=True,text=True)
    res["docsPatch"]["apply"]={"exit":ap.returncode,"stderr":ap.stderr.strip()[:500]}
# compare post images with delivered docs
postdocs=[]
for fn in ("OPEN-ITEMS.json","REPORT.md","TESTS-README.md","DS6-RUNBOOK-R3.md","REQUEST-CONTRACT.md"):
    p=os.path.join(WORK,"docs",fn); q=os.path.join(D,"docs",fn)
    e={"file":fn,"postExists":os.path.exists(p),"deliveredExists":os.path.exists(q)}
    if e["postExists"] and e["deliveredExists"]:
        e["postSha"]=sha256(p); e["deliveredSha"]=sha256(q); e["equal"]=e["postSha"]==e["deliveredSha"]
    postdocs.append(e)
res["docsPatch"]["postImages"]=postdocs
res["docsPatch"]["r2RunbookDeleted"]=not os.path.exists(os.path.join(WORK,"docs","DS6-RUNBOOK-R2.md"))
# b) seal tree hash reproduction attempts (118 manifest files)
doc=json.load(open(os.path.join(D,"SHA256.json"),encoding="utf-8"))
files=doc["files"]
tree={rel:info["sha256"] for rel,info in files.items()}
cands={
 "json_sortkeys": hashlib.sha256(json.dumps(tree,sort_keys=True).encode()).hexdigest(),
 "json_indent1": hashlib.sha256(json.dumps(tree,indent=1,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
 "lines_sp2": hashlib.sha256("".join("%s  %s\n"%(k,tree[k]) for k in sorted(tree)).encode()).hexdigest(),
 "lines_name_sha": hashlib.sha256("".join("%s %s\n"%(k,tree[k]) for k in sorted(tree)).encode()).hexdigest(),
}
res["sealTree"]={"claimed":"d7ea28c1dd51470fb3a46807bbf3cf29057559ff480afc4189c95ddfd5f932d1","candidates":cands,
                 "matches":[k for k,v in cands.items() if v=="d7ea28c1dd51470fb3a46807bbf3cf29057559ff480afc4189c95ddfd5f932d1"]}
# c) early case non-PASS
cli=json.load(open(os.path.join(D,"checks","cli-suite-r3.json"),encoding="utf-8"))
early=None
for rep,v in cli["reports"].items():
    if "early" in rep or "case-c" == rep:
        early={"report":rep,"keys":list(v.keys()),"finalStatus":(v.get("drive") or v).get("finalStatus"),"finalExit":(v.get("drive") or v).get("finalExit")}
res["earlyCase"]=early
# d) r1b defects compare
dr1b=json.load(open(os.path.join(D,"checks","repro-r1b.json"),encoding="utf-8"))
rr1b=json.load(open(os.path.join(RUN,"checks","repro-r1b.json"),encoding="utf-8"))
res["r1bDefects"]={"delivery":dr1b.get("defects"),"mine":rr1b.get("defects"),"equal":dr1b.get("defects")==rr1b.get("defects")}
# e) operations scan
ops=[]
text=""
op=os.path.join(D,"OPERATIONS.jsonl")
if os.path.exists(op):
    lines=[json.loads(l) for l in open(op,encoding="utf-8") if l.strip()]
    res["operations"]={"count":len(lines),"hasAdb":any("adb" in json.dumps(x).lower() for x in lines),
                       "hasDeviceToken":any("device" in json.dumps(x).lower() for x in lines),
                       "firstKeys":list(lines[0].keys()) if lines else []}
# f) destructive ops scan in tests
pat=re.compile(r"rmSync|rmtree|unlink|\.remove\(|shutil\.rmtree|Remove-Item")
hits=[]
testsdir=os.path.join(D,"tests")
for r_,d_,f_ in os.walk(testsdir):
    for fn in f_:
        if fn.endswith((".py",".mjs",".js",".ps1")):
            p=os.path.join(r_,fn)
            for i,line in enumerate(open(p,encoding="utf-8",errors="replace"),1):
                if pat.search(line) and not line.strip().startswith("#"):
                    hits.append({"file":os.path.relpath(p,D),"line":i,"text":line.strip()[:160]})
res["destructiveOps"]={"count":len(hits),"hits":hits[:25]}
# g) delivery top-level and product-path scan
tops=sorted(os.listdir(D))
res["deliveryTop"]=tops
prod=[f for f in ["app","lib","releases","android"] if f in tops]
res["productDirs"]=prod
# h) manifest bytes check
bad=[]
for rel,info in files.items():
    p=os.path.join(D,rel)
    if info.get("bytes") is not None and os.path.getsize(p)!=info["bytes"]:
        bad.append({"path":rel,"declared":info["bytes"],"actual":os.path.getsize(p)})
res["manifestBytes"]={"mismatch":bad[:20],"checked":len(files)}
# i) R2/R1b delivery mtimes
res["sealedMtimes"]={"r2":datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(R2,"SHA256.json"))).isoformat(timespec="seconds"),
                     "r1b":datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R1b","SHA256.json"))).isoformat(timespec="seconds")}
dest=os.path.join(ROOT,"logs","23-ds3-verify2.json")
json.dump(res,open(dest,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
print("WROTE",dest)
