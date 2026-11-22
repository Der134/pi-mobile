# -*- coding: utf-8 -*-
import os, json, hashlib, tarfile, subprocess, zipfile, shutil
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
WORK = os.path.join(ROOT,"work")
NODE = r"D:/Programs/nodejs/node.exe"
def h(p):
    x=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): x.update(b)
    return x.hexdigest()
res={}
# full pi extract (fast, 15MB)
PI=os.path.join(WORK,"pi2")
if os.path.isdir(PI): shutil.rmtree(PI)
os.makedirs(PI)
with tarfile.open(os.path.join(WORK,"apk-pi.tgz"),"r:gz") as t: t.extractall(PI, filter="data")
res["piFiles"]=sum(len(files) for _,_,files in os.walk(PI))
env=dict(os.environ); home=os.path.join(WORK,"home4"); os.makedirs(home,exist_ok=True)
env.update({"HOME":home,"USERPROFILE":home,"TEMP":os.path.join(WORK,"tmp4"),"TMP":os.path.join(WORK,"tmp4"),"TMPDIR":os.path.join(WORK,"tmp4")}); os.makedirs(env["TEMP"],exist_ok=True)
def run(args,cwd):
    try:
        p=subprocess.run(args,cwd=cwd,capture_output=True,text=True,timeout=120,env=env)
        return {"argv":args,"cwd":cwd,"exit":p.returncode,"stdout":p.stdout[:400],"stderr":p.stderr[:300]}
    except Exception as e: return {"argv":args,"error":repr(e)}
cli=os.path.join(PI,"pi-apk","dist","bundle","cli.js")
res["cliVersionFull"]=run([NODE,cli,"--version"],os.path.join(PI,"pi-apk"))
res["cliHelpFull"]=run([NODE,cli,"--help"],os.path.join(PI,"pi-apk"))
res["piPackageJson"]=None
pj=os.path.join(PI,"pi-apk","package.json")
if os.path.isfile(pj):
    try:
        j=json.load(open(pj,encoding="utf-8")); res["piPackageJson"]={"name":j.get("name"),"version":j.get("version")}
    except Exception as e: res["piPackageJson"]={"error":str(e)}
# runtime patch: patch paths are node_modules/... ; tree root is PI/pi-apk
rt=os.path.join(D5,"patches","ds4","product-runtime-modules-schema-documents.patch")
rtxt=open(rt,encoding="utf-8",errors="replace").read()
rtargets=[l[6:] for l in rtxt.splitlines() if l.startswith("--- a/")]
base=os.path.join(PI,"pi-apk")
# create git repo around pi-apk content: move? instead git init in PI and patch with -p1 relative pi-apk? patch paths are a/node_modules/...; set workdir base
subprocess.run(["git","init","-q"],cwd=base,capture_output=True); subprocess.run(["git","add","-A"],cwd=base,capture_output=True)
chk=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",rt],cwd=base,capture_output=True,text=True)
ap=subprocess.run(["git","-c","core.autocrlf=false","apply",rt],cwd=base,capture_output=True,text=True)
res["runtimePatch"]={"targets":rtargets,"checkExit":chk.returncode,"checkErr":chk.stderr[:200],"applyExit":ap.returncode,"applyErr":ap.stderr[:200],
  "after":{t:(h(os.path.join(base,t)) if os.path.isfile(os.path.join(base,t)) else None) for t in rtargets}}
# evidence
def load(p): return json.load(open(os.path.join(D5,p),encoding="utf-8"))
di=load("checks/DS4-INCREMENT.json")
res["ds4Fields"]={k:di.get(k) for k in ("officialSourceArchive","sourcePatchFile","runtimePatch","afterImagesBundle","officialBuild") if k!="runtimePatch"}
res["officialSourceArchive"]=di.get("officialSourceArchive")
rp=load("checks/REPACK.json")
res["repackBaseline"]=rp.get("baselineReproduction")
res["repackKeys"]=list(rp.keys())
hs=load("checks/HOST-SMOKE.json")
res["hostSmoke"]={k:hs.get(k) for k in ("verdict","actualCli","actualNpmCli","sixPackages","extraction","apkInnerBundle")}
pe=load("checks/PACKAGE-AND-ENV.json")
res["modelRecord"]=pe.get("environment")
res["cleanup"]=load("CLEANUP.json")
ops=[json.loads(l) for l in open(os.path.join(D5,"OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
res["opsCount"]=len(ops); res["opsSample"]=ops[0]
names=[o.get("name") for o in ops]
res["opsNames"]=names
adb=[]; net=[]
for o in ops:
    s=json.dumps(o).lower()
    if "adb" in s: adb.append(o.get("name"))
    if "http://" in s or "https://" in s or "curl" in s: net.append(o.get("name"))
res["opsAdb"]=adb; res["opsNetwork"]=net
# baseline inputs existence/hashes
bl=rp.get("baselineReproduction") or {}
res["baselineInputs"]=[]
for k in ("source","bundle"):
    p=bl.get(k)
    if p:
        e={"key":k,"path":p,"exists":os.path.isfile(p)}
        if e["exists"]: e["bytes"]=os.path.getsize(p); e["sha256"]=h(p)
        res["baselineInputs"].append(e)
json.dump(res,open(os.path.join(ROOT,"logs","56-ds5-final.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
