# -*- coding: utf-8 -*-
import os, json, hashlib, tarfile, subprocess, zipfile, shutil
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
WORK = os.path.join(ROOT,"work")
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
NODE = r"D:/Programs/nodejs/node.exe"
def h(p):
    x=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): x.update(b)
    return x.hexdigest()
res={}
# 1. extract bundle only
bd=os.path.join(WORK,"bundle")
if os.path.isdir(bd): shutil.rmtree(bd)
os.makedirs(bd)
with tarfile.open(os.path.join(WORK,"apk-pi.tgz"),"r:gz") as t:
    for m in t:
        if m.isfile() and "/dist/bundle/" in m.name:
            rel=m.name.split("/dist/bundle/",1)[1]
            dst=os.path.join(bd,"pi-apk","dist","bundle",rel)
            os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,"wb").write(t.extractfile(m).read())
res["bundleFiles"]=sum(len(files) for _,_,files in os.walk(bd))
env=dict(os.environ); home=os.path.join(WORK,"home3"); os.makedirs(home,exist_ok=True)
env.update({"HOME":home,"USERPROFILE":home,"TEMP":os.path.join(WORK,"tmp3"),"TMP":os.path.join(WORK,"tmp3"),"TMPDIR":os.path.join(WORK,"tmp3")}); os.makedirs(env["TEMP"],exist_ok=True)
def run(args,cwd,timeout=120):
    try:
        p=subprocess.run(args,cwd=cwd,capture_output=True,text=True,timeout=timeout,env=env)
        return {"argv":args,"cwd":cwd,"exit":p.returncode,"stdout":p.stdout[:500],"stderr":p.stderr[:400]}
    except Exception as e: return {"argv":args,"error":repr(e)}
cli=os.path.join(bd,"pi-apk","dist","bundle","cli.js")
res["cliExists"]=os.path.isfile(cli); res["cliSha"]=h(cli) if os.path.isfile(cli) else None
if res["cliExists"]:
    res["cliVersion"]=run([NODE,cli,"--version"],os.path.join(bd,"pi-apk"))
    res["cliHelp"]=run([NODE,cli,"--help"],os.path.join(bd,"pi-apk"))
# 2. extract npm core (exclude extensions) and run npm --version
nd=os.path.join(WORK,"npmcore")
if os.path.isdir(nd): shutil.rmtree(nd)
os.makedirs(nd)
with tarfile.open(os.path.join(WORK,"apk-npm.tgz"),"r:gz") as t:
    for m in t:
        if not m.isfile(): continue
        n=m.name
        if n.startswith("npm/") and not n.startswith("npm/pipocket-extensions/"):
            dst=os.path.join(nd,n)
            os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,"wb").write(t.extractfile(m).read())
res["npmCoreFiles"]=sum(len(files) for _,_,files in os.walk(nd))
npmcli=os.path.join(nd,"npm","bin","npm-cli.js")
res["npmCliExists"]=os.path.isfile(npmcli)
if res["npmCliExists"]:
    res["npmVersion"]=run([NODE,npmcli,"--version"],os.path.join(nd,"npm"))
# 3. runtime patch
rt=os.path.join(D5,"patches","ds4","product-runtime-modules-schema-documents.patch")
rtxt=open(rt,encoding="utf-8",errors="replace").read()
rtargets=[l[6:] for l in rtxt.splitlines() if l.startswith("--- a/")]
rtdir=os.path.join(WORK,"rt"); 
if os.path.isdir(rtdir): shutil.rmtree(rtdir)
os.makedirs(rtdir)
with tarfile.open(os.path.join(WORK,"apk-pi.tgz"),"r:gz") as t:
    members={m.name:m for m in t if m.isfile()}
    for tg in rtargets:
        if tg in members:
            dst=os.path.join(rtdir,tg); os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,"wb").write(t.extractfile(members[tg]).read())
subprocess.run(["git","init","-q"],cwd=rtdir,capture_output=True); subprocess.run(["git","add","-A"],cwd=rtdir,capture_output=True)
chk=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",rt],cwd=rtdir,capture_output=True,text=True)
ap=subprocess.run(["git","-c","core.autocrlf=false","apply",rt],cwd=rtdir,capture_output=True,text=True)
res["runtimePatch"]={"targets":rtargets,"checkExit":chk.returncode,"checkErr":chk.stderr[:300],"applyExit":ap.returncode,"applyErr":ap.stderr[:300],
                     "after":{tg:(h(os.path.join(rtdir,tg)) if os.path.isfile(os.path.join(rtdir,tg)) else None) for tg in rtargets}}
# 4. source patch
sp=os.path.join(D5,"patches","ds4","product-source-schema-documents.patch")
stxt=open(sp,encoding="utf-8",errors="replace").read()
stargets=[l[6:] for l in stxt.splitlines() if l.startswith("--- a/")]
sdir=os.path.join(WORK,"src"); 
if os.path.isdir(sdir): shutil.rmtree(sdir)
os.makedirs(sdir)
with zipfile.ZipFile(os.path.join(F16,"candidate-source.zip")) as z:
    for tg in stargets:
        if tg in z.namelist():
            dst=os.path.join(sdir,tg); os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,"wb").write(z.read(tg))
subprocess.run(["git","init","-q"],cwd=sdir,capture_output=True); subprocess.run(["git","add","-A"],cwd=sdir,capture_output=True)
chk2=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",sp],cwd=sdir,capture_output=True,text=True)
ap2=subprocess.run(["git","-c","core.autocrlf=false","apply",sp],cwd=sdir,capture_output=True,text=True)
res["sourcePatch"]={"targets":stargets,"checkExit":chk2.returncode,"checkErr":chk2.stderr[:300],"applyExit":ap2.returncode,"applyErr":ap2.stderr[:300],
                    "after":{tg:(h(os.path.join(sdir,tg)) if os.path.isfile(os.path.join(sdir,tg)) else None) for tg in stargets}}
# 5. evidence fields
def load(p): return json.load(open(os.path.join(D5,p),encoding="utf-8"))
di=load("checks/DS4-INCREMENT.json")
res["ds4Evidence"]={k:di.get(k) for k in ("verdict","runtimePatch","sourcePatchFile","afterImagesBundle","officialBuild","schemaInputs","localModificationsBeforePatch","localModificationsAfterPatch","officialSourceArchive","preflightNegative")}
hs=load("checks/HOST-SMOKE.json")
res["hostSmokeEvidence"]={k:hs.get(k) for k in ("verdict","scope","actualCli","actualNpmCli","sixPackages","extraction","apkInnerBundle")}
res["repackBaseline"]=load("checks/REPACK.json").get("baselineReproduction")
res["cleanup"]=load("CLEANUP.json")
res["modelRecord"]=load("checks/PACKAGE-AND-ENV.json").get("environment")
ops=[json.loads(l) for l in open(os.path.join(D5,"OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
res["opsCount"]=len(ops); res["opsSample"]=ops[0]; res["opsNames"]=[o.get("name") for o in ops][:40]
json.dump(res,open(os.path.join(ROOT,"logs","55b-ds5-smoke.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:12000])
