# -*- coding: utf-8 -*-
import os, json, hashlib, tarfile, zipfile, io, subprocess, tempfile
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
SRC = os.path.join(F16,"candidate-source.zip")
APK = os.path.join(D5,"artifacts","pipocket-engine17-ds5precheck-debug.apk")
DS4ZIP = os.path.join(D5,"inputs","ds4-schema-documents-bundle-runtime.zip")
WORK = os.path.join(ROOT,"work"); os.makedirs(WORK,exist_ok=True)
def h(b): return hashlib.sha256(b).hexdigest()
res={}
# APK identity and inner assets
res["apk"]={"bytes":os.path.getsize(APK),"sha256":h(open(APK,"rb").read())}
with zipfile.ZipFile(APK) as az:
    names=az.namelist()
    res["apk"]["members"]=len([n for n in names if not n.endswith("/")])
    res["apk"]["testzip"]=az.testzip() or "OK"
    inner={}
    for n in ["assets/flutter_assets/assets/engine/pi.tgz","assets/flutter_assets/assets/engine/npm.tgz","assets/flutter_assets/assets/engine/engine_manifest.json","assets/flutter_assets/assets/engine/lens-assets.tgz","assets/flutter_assets/assets/engine/lens-assets-manifest.json"]:
        if n in names: inner[n]={"bytes":len(az.read(n)),"sha256":h(az.read(n))}
    res["apk"]["innerAssets"]=inner
    # extract pi/npm for further checks
    if "assets/flutter_assets/assets/engine/pi.tgz" in names:
        open(os.path.join(WORK,"apk-pi.tgz"),"wb").write(az.read("assets/flutter_assets/assets/engine/pi.tgz"))
    if "assets/flutter_assets/assets/engine/npm.tgz" in names:
        open(os.path.join(WORK,"apk-npm.tgz"),"wb").write(az.read("assets/flutter_assets/assets/engine/npm.tgz"))
    abis=sorted({n.split("/")[1] for n in names if n.startswith("lib/")})
    res["apk"]["abis"]=abis
    res["apk"]["manifestEntry"]=az.read("assets/flutter_assets/assets/engine/engine_manifest.json").decode()
# bundle compare fixed prefix
with tarfile.open(os.path.join(WORK,"apk-pi.tgz"),"r:gz") as t:
    a17={m.name:h(t.extractfile(m).read()) for m in t.getmembers() if m.isfile()}
with zipfile.ZipFile(DS4ZIP) as z:
    ds4={n:h(z.read(n)) for n in z.namelist() if not n.endswith("/")}
def norm(n):
    for pref in ("pi-apk/dist/bundle/","dist/bundle/"):
        if n.startswith(pref): return n[len(pref):]
    return n
a17b={norm(k):v for k,v in a17.items() if "/dist/bundle/" in k}
ds4b={norm(k):v for k,v in ds4.items()}
inter=set(a17b)&set(ds4b)
res["bundleCompare"]={"a17":len(a17b),"ds4":len(ds4b),"common":len(inter),
 "onlyA17":sorted(set(a17b)-set(ds4b))[:10],"onlyDs4":sorted(set(ds4b)-set(a17b))[:10],
 "mismatch":[k for k in inter if a17b[k]!=ds4b[k]][:10],
 "equal": len(inter)==82 and len(a17b)==82 and len(ds4b)==82 and all(a17b[k]==ds4b[k] for k in inter)}
# npm top structure + versions
def tar_members(path):
    out=[]
    with tarfile.open(path,"r:gz") as t:
        for m in t:
            out.append({"name":m.name,"type":("dir" if m.isdir() else ("file" if m.isfile() else "other")),"size":m.size})
    return out
npm=tar_members(os.path.join(WORK,"apk-npm.tgz"))
res["npm"]={"entries":len(npm),"files":sum(1 for m in npm if m["type"]=="file"),"dirs":sum(1 for m in npm if m["type"]=="dir")}
tops=sorted({m["name"].split("/")[0] for m in npm})
res["npm"]["topDirs"]=tops[:10]
res["npm"]["sampleNames"]=[m["name"] for m in npm[:8]]
# locate version/package json members
def read_member(path, want):
    with tarfile.open(path,"r:gz") as t:
        for m in t:
            if m.isfile() and m.name.endswith(want):
                return m.name, t.extractfile(m).read()
    return None,None
cands=["/package.json","npm/package.json","npm-cli.js","package.json"]
res["npmVersionCandidates"]={}
with tarfile.open(os.path.join(WORK,"apk-npm.tgz"),"r:gz") as t:
    for m in t:
        if not m.isfile(): continue
        n=m.name
        if n.endswith("/package.json") and ("pipocket-extensions" in n or n.count("/")<=2):
            try:
                j=json.loads(t.extractfile(m).read().decode("utf-8"))
                res["npmVersionCandidates"].setdefault("packageJsons",[]).append({"member":n,"name":j.get("name"),"version":j.get("version")})
            except Exception: pass
        if n.endswith("npm-cli.js"):
            res["npmVersionCandidates"]["npmCli"]=n
        if n.endswith("/dist/bundle/cli.js") and "pi" in n:
            res["cliMember"]=n
# extract cli.js and npm-cli.js to work for host smoke
with tarfile.open(os.path.join(WORK,"apk-pi.tgz"),"r:gz") as t:
    for m in t:
        if m.isfile() and m.name.endswith("/dist/bundle/cli.js"):
            open(os.path.join(WORK,"cli.js"),"wb").write(t.extractfile(m).read()); res["cliMember"]=m.name
with tarfile.open(os.path.join(WORK,"apk-npm.tgz"),"r:gz") as t:
    for m in t:
        if m.isfile() and m.name.endswith("npm-cli.js"):
            open(os.path.join(WORK,"npm-cli.js"),"wb").write(t.extractfile(m).read()); res["npmCliMember"]=m.name
res["cliSha"]=h(open(os.path.join(WORK,"cli.js"),"rb").read()) if os.path.isfile(os.path.join(WORK,"cli.js")) else None
res["npmCliSha"]=h(open(os.path.join(WORK,"npm-cli.js"),"rb").read()) if os.path.isfile(os.path.join(WORK,"npm-cli.js")) else None
json.dump(res,open(os.path.join(ROOT,"logs","53-ds5-apk.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
