# -*- coding: utf-8 -*-
import os, json, hashlib, tarfile, subprocess, random
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
DISP = r"D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106"
WORK = os.path.join(ROOT,"work")
def h(p):
    x=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): x.update(b)
    return x.hexdigest()
def load(p): return json.load(open(os.path.join(D5,p),encoding="utf-8"))
res={}
j56=json.load(open(os.path.join(ROOT,"logs","56-ds5-final.json"),encoding="utf-8"))
res["modelRecord"]=j56.get("modelRecord")
res["cleanup"]=j56.get("cleanup")
res["opsCount"]=j56.get("opsCount"); res["opsSample"]=j56.get("opsSample"); res["opsNames"]=j56.get("opsNames"); res["opsAdb"]=j56.get("opsAdb"); res["opsNetwork"]=j56.get("opsNetwork")
res["hostSmoke"]=j56.get("hostSmoke")
# INPUTS presence of repack baseline references
inp=load("INPUTS.json")
s=json.dumps(inp)
res["inputsHasSchemaNine"]=("schema-nine-fix" in s); res["inputsHasBundleV2"]=("BUNDLE-V2" in s); res["inputsHasNpmMembers"]=("NPM-V2-MEMBERS" in s); res["inputsKeys"]=list(inp.keys())
# CHANGED_FILES
res["changedFiles"]=load("CHANGED_FILES.json")
# source manifest recipe & tree hash check sourceManifestRules
iv=load("checks/INPUTS-VERIFY.json")
res["sourceManifestRules"]=iv.get("sourceManifestRules"); res["sourceManifestSha256"]=iv.get("sourceManifestSha256")
# NPM-V2-MEMBERS reference in dispatch; sample verify
ref=None
for base in (DISP,):
    for root_,dirs,files in os.walk(base):
        for fn in files:
            if "NPM-V2-MEMBERS" in fn:
                ref=os.path.join(root_,fn)
res["npmMembersRefPath"]=ref
if ref:
    try:
        mm=json.load(open(ref,encoding="utf-8"))
        files=mm.get("files") if isinstance(mm,dict) else None
        if files is None and isinstance(mm,dict): files=mm
        if isinstance(files,dict):
            res["npmMembersRef"]={"entries":len(files),"sampleKeys":list(files)[:3]}
            # sample 30 members from apk-npm.tar
            sample=random.Random(7).sample(list(files.items()), min(30,len(files)))
            got=0; bad=[]
            need={k.split("/")[-1] if False else k for k,_ in sample}
            with tarfile.open(os.path.join(WORK,"apk-npm.tgz"),"r:gz") as t:
                hashes={}
                for m in t:
                    if not m.isfile(): continue
                    n=m.name
                    # ref may use member names like npm/... or without? try both
                    if any(n==k or n==("npm/"+k) for k,_ in sample):
                        hashes[n]=hashlib.sha256(t.extractfile(m).read()).hexdigest()
            for k,v in sample:
                hh=hashes.get(k) or hashes.get("npm/"+k)
                if hh is None: continue
                got+=1
                if hh!=v: bad.append(k)
            res["npmMembersSample"]={"checked":got,"mismatch":bad}
    except Exception as e: res["npmMembersRefError"]=repr(e)
# official source patch apply from C1-R4 archive
osa=r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz"
sp=os.path.join(D5,"patches","ds4","product-source-schema-documents.patch")
res["sourcePatch"]={"archiveExists":os.path.isfile(osa),"archiveSha":h(osa) if os.path.isfile(osa) else None}
if os.path.isfile(osa):
    stxt=open(sp,encoding="utf-8",errors="replace").read()
    targets=[l[6:] for l in stxt.splitlines() if l.startswith("--- a/")]
    sdir=os.path.join(WORK,"src2")
    import shutil
    if os.path.isdir(sdir): shutil.rmtree(sdir)
    os.makedirs(sdir)
    with tarfile.open(osa,"r:gz") as t:
        members={m.name:m for m in t if m.isfile()}
        # tar may have top prefix; find by suffix
        for tg in targets:
            cand=[n for n in members if n==tg or n.endswith("/"+tg)]
            if cand:
                dst=os.path.join(sdir,tg); os.makedirs(os.path.dirname(dst),exist_ok=True)
                open(dst,"wb").write(t.extractfile(members[cand[0]]).read())
    subprocess.run(["git","init","-q"],cwd=sdir,capture_output=True); subprocess.run(["git","add","-A"],cwd=sdir,capture_output=True)
    chk=subprocess.run(["git","-c","core.autocrlf=false","apply","--check",sp],cwd=sdir,capture_output=True,text=True)
    ap=subprocess.run(["git","-c","core.autocrlf=false","apply",sp],cwd=sdir,capture_output=True,text=True)
    res["sourcePatch"].update({"targets":targets,"checkExit":chk.returncode,"checkErr":chk.stderr[:200],"applyExit":ap.returncode,"applyErr":ap.stderr[:200],
      "after":{tg:(h(os.path.join(sdir,tg)) if os.path.isfile(os.path.join(sdir,tg)) else None) for tg in targets}})
# task root absence current
res["taskRootAbsent"]=not os.path.exists(r"D:/PiAndroidTemp/workspaces/DS5-2c1ac9e16e347716")
json.dump(res,open(os.path.join(ROOT,"logs","57-ds5-final2.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps({k:res[k] for k in ("modelRecord","cleanup","opsCount","opsAdb","opsNetwork","inputsHasSchemaNine","inputsHasBundleV2","inputsHasNpmMembers","sourceManifestRules","sourceManifestSha256","npmMembersRefPath","npmMembersRef","npmMembersSample","sourcePatch","taskRootAbsent")},ensure_ascii=False,indent=1)[:8000])
