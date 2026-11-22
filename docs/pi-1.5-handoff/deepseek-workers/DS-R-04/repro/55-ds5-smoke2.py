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
# 1. extract full pi + npm from APK tars
PI=os.path.join(WORK,"pi"); NPM=os.path.join(WORK,"npmtree")
if os.path.isdir(PI): shutil.rmtree(PI)
if os.path.isdir(NPM): shutil.rmtree(NPM)
os.makedirs(PI); os.makedirs(NPM)
with tarfile.open(os.path.join(WORK,"apk-pi.tgz"),"r:gz") as t: t.extractall(PI, filter="data")
with tarfile.open(os.path.join(WORK,"apk-npm.tgz"),"r:gz") as t: t.extractall(NPM, filter="data")
res["extractedPiFiles"]=sum(len(files) for _,_,files in os.walk(PI))
res["extractedNpmFiles"]=sum(len(files) for _,_,files in os.walk(NPM))
env=dict(os.environ)
home=os.path.join(WORK,"home2"); os.makedirs(home,exist_ok=True)
env.update({"HOME":home,"USERPROFILE":home,"TEMP":os.path.join(WORK,"tmp2"),"TMP":os.path.join(WORK,"tmp2"),"TMPDIR":os.path.join(WORK,"tmp2")})
os.makedirs(env["TEMP"],exist_ok=True)
def run(args, cwd):
    try:
        p=subprocess.run(args,cwd=cwd,capture_output=True,text=True,timeout=120,env=env)
        return {"argv":args,"cwd":cwd,"exit":p.returncode,"stdout":p.stdout[:600],"stderr":p.stderr[:400]}
    except Exception as e: return {"argv":args,"error":repr(e)}
cli=os.path.join(PI,"pi-apk","dist","bundle","cli.js")
npmcli=os.path.join(NPM,"npm","bin","npm-cli.js")
res["cliExists"]=os.path.isfile(cli); res["npmCliExists"]=os.path.isfile(npmcli)
res["cliSha"]=h(cli) if os.path.isfile(cli) else None
res["npmCliSha"]=h(npmcli) if os.path.isfile(npmcli) else None
res["cliVersion"]=run([NODE,cli,"--version"],os.path.join(PI,"pi-apk")) if res["cliExists"] else None
res["cliHelp"]=run([NODE,cli,"--help"],os.path.join(PI,"pi-apk")) if res["cliExists"] else None
res["npmVersion"]=run([NODE,npmcli,"--version"],os.path.join(NPM,"npm")) if res["npmCliExists"] else None
# 2. hashes of changed non-bundle modules
for name in ["pi-apk/node_modules/@earendil-works/pi-ai/dist/utils/validation.js","pi-apk/dist/core/tools/tool-definition-wrapper.js"]:
    p=os.path.join(PI,name)
    res.setdefault("changedModules",{})[name]=h(p) if os.path.isfile(p) else None
# 3. patch applications
# runtime patch base tree = pi-apk extracted; source patch base = FINAL16 app source extracted subset
rt=os.path.join(D5,"patches","ds4","product-runtime-modules-schema-documents.patch")
sp=os.path.join(D5,"patches","ds4","product-source-schema-documents.patch")
res["patches"]={"runtimeSha":h(rt),"sourceSha":h(sp)}
# extract source app subset for source patch: full source zip extract needed files referenced by patch
with open(sp,"rb") as f: ptxt=f.read().decode("utf-8",errors="replace")
targets=[l[6:] for l in ptxt.splitlines() if l.startswith("--- a/")]
res["sourcePatchTargets"]=targets[:10]
srcroot=os.path.join(WORK,"src")
if os.path.isdir(srcroot): shutil.rmtree(srcroot)
os.makedirs(srcroot)
with zipfile.ZipFile(os.path.join(F16,"candidate-source.zip")) as z:
    for t in targets:
        if t in z.namelist():
            dst=os.path.join(srcroot,t); os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,"wb").write(z.read(t))
# runtime targets in pi tree
with open(rt,"rb") as f: rtxt=f.read().decode("utf-8",errors="replace")
rtargets=[l[6:] for l in rtxt.splitlines() if l.startswith("--- a/")]
res["runtimePatchTargets"]=rtargets[:10]
def git_init(d):
    subprocess.run(["git","init","-q"],cwd=d,capture_output=True)
    subprocess.run(["git","add","-A"],cwd=d,capture_output=True)
def apply_patch(workdir, patch, relcheck):
    git_init(workdir)
    chk=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",patch],cwd=workdir,capture_output=True,text=True)
    ap=subprocess.run(["git","-c","core.autocrlf=false","apply",patch],cwd=workdir,capture_output=True,text=True)
    return {"checkExit":chk.returncode,"checkErr":chk.stderr[:300],"applyExit":ap.returncode,"applyErr":ap.stderr[:300]}
# runtime patch needs base path matching pi-apk root: patch paths likely a/pi-apk/... ; workdir PI
res["runtimePatchApply"]=apply_patch(PI, rt, True)
# capture after hashes for runtime patch targets
res["runtimeAfter"]={}
for t in rtargets:
    p=os.path.join(PI,t)
    res["runtimeAfter"][t]=h(p) if os.path.isfile(p) else None
res["sourcePatchApply"]=apply_patch(srcroot, sp, True)
res["sourceAfter"]={}
for t in targets:
    p=os.path.join(srcroot,t)
    res["sourceAfter"][t]=h(p) if os.path.isfile(p) else None
# 4. evidence details
def load(p): return json.load(open(os.path.join(D5,p),encoding="utf-8"))
di=load("checks/DS4-INCREMENT.json")
res["ds4Increment"]={k:di.get(k) for k in ("verdict","officialBuild","afterImagesBundle","schemaInputs","localModificationsBeforePatch","localModificationsAfterPatch","runtimePatch","sourcePatchFile","officialSourceArchive","preflightNegative","bundleArchive","bundleDiffVsAsset16")}
hs=load("checks/HOST-SMOKE.json")
res["hostSmokeEvidence"]={k:hs.get(k) for k in ("verdict","scope","isolatedHome","actualCli","actualNpmCli","sixPackages","apkInnerBundle","extraction")}
at=load("checks/ASSET-TREE-VERIFY.json")
res["assetTreeEvidence"]={"pi":at.get("pi"),"npm":at.get("npm"),"verdict":at.get("verdict")}
rp=load("checks/REPACK.json")
res["repackBaselineInputs"]=rp.get("baselineReproduction")
res["repackBundleSource"]=rp.get("bundleSource")
res["modelRecord"]=(load("checks/PACKAGE-AND-ENV.json").get("environment") or {})
res["cleanup"]=load("CLEANUP.json")
ops=[json.loads(l) for l in open(os.path.join(D5,"OPERATIONS.jsonl"),encoding="utf-8") if l.strip()]
res["opsSample"]=ops[:2]
res["opsNames"]=[o.get("name") for o in ops]
res["opsAdb"]=[o.get("name") for o in ops if any("adb" in str(x).lower() for x in (o.get("argv") or [])+[o.get("wrapperArgv") or ""])]
res["opsNetwork"]=[o.get("name") for o in ops if any(str(x).lower().startswith(("curl","wget","http")) or "http://" in str(x) or "https://" in str(x) for x in (o.get("argv") or []))]
json.dump(res,open(os.path.join(ROOT,"logs","55-ds5-smoke2.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:12000])
