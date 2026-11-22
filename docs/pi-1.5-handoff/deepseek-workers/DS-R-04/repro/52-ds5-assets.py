# -*- coding: utf-8 -*-
import os, json, hashlib, tarfile, zipfile, io, gzip
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
SRC = os.path.join(F16,"candidate-source.zip")
ASSET17 = os.path.join(D5,"after-images","pi-asset17-provisional.tgz")
DS4ZIP = os.path.join(D5,"inputs","ds4-schema-documents-bundle-runtime.zip")
WORK = os.path.join(ROOT,"work"); os.makedirs(WORK, exist_ok=True)
def hbytes(b): return hashlib.sha256(b).hexdigest()
res={}
# extract source pi.tgz + npm.tgz from sealed zip
with zipfile.ZipFile(SRC) as z:
    src_pi = z.read("app/assets/engine/pi.tgz")
    src_npm = z.read("app/assets/engine/npm.tgz")
open(os.path.join(WORK,"source-pi.tgz"),"wb").write(src_pi)
open(os.path.join(WORK,"source-npm.tgz"),"wb").write(src_npm)
res["sourcePiSha"]=hbytes(src_pi); res["sourceNpmSha"]=hbytes(src_npm)
def tar_map(path_or_bytes):
    m={}; dirs=0; files=0
    fh = io.BytesIO(path_or_bytes) if isinstance(path_or_bytes,bytes) else path_or_bytes
    with tarfile.open(fileobj=fh, mode="r:gz") as t:
        for mbr in t:
            if mbr.isdir(): dirs+=1; continue
            if not mbr.isfile(): continue
            files+=1
            f=t.extractfile(mbr)
            m[mbr.name]={"sha":hbytes(f.read()),"size":mbr.size}
    return m, dirs, files
src_pi_map, src_pi_dirs, src_pi_files = tar_map(src_pi)
a17_map, a17_dirs, a17_files = tar_map(open(ASSET17,"rb").read())
res["sourcePi"]={"files":src_pi_files,"dirs":src_pi_dirs,"members":src_pi_files+src_pi_dirs}
res["asset17"]={"files":a17_files,"dirs":a17_dirs,"members":a17_files+a17_dirs,"bytes":os.path.getsize(ASSET17),"sha256":hbytes(open(ASSET17,"rb").read())}
# diff maps
changed=[k for k in src_pi_map if k in a17_map and src_pi_map[k]["sha"]!=a17_map[k]["sha"]]
added=[k for k in a17_map if k not in src_pi_map]
removed=[k for k in src_pi_map if k not in a17_map]
res["asset17Diff"]={"changedCount":len(changed),"addedCount":len(added),"removedCount":len(removed),
  "changed":sorted(changed)[:40],"added":sorted(added)[:40],"removed":sorted(removed)[:40]}
# classify bundle
def isbundle(k): return "/dist/bundle/" in k or k.startswith("dist/bundle/")
res["asset17Diff"]["changedNonBundle"]=[k for k in changed if not isbundle(k)]
res["asset17Diff"]["changedBundle"]=[k for k in changed if isbundle(k)]
res["asset17Diff"]["addedNonBundle"]=[k for k in added if not isbundle(k)]
res["asset17Diff"]["removedNonBundle"]=[k for k in removed if not isbundle(k)]
# DS4 zip map
with zipfile.ZipFile(DS4ZIP) as z:
    names=[n for n in z.namelist() if not n.endswith("/")]
    ds4map={n: hbytes(z.read(n)) for n in names}
res["ds4Zip"]={"files":len(names),"sample":sorted(names)[:5]}
# normalize ds4 names to any bundle prefix; compare asset17 bundle hashes set
a17_bundle={k: v["sha"] for k,v in a17_map.items() if isbundle(k)}
def norm(n):
    for pref in ("dist/bundle/","bundle/"):
        if n.startswith(pref): return n[len(pref):]
    return n
ds4_norm={norm(n):h for n,h in ds4map.items()}
a17_norm={norm(n):h for n,h in a17_bundle.items()}
inter=set(ds4_norm)&set(a17_norm)
res["bundleCompare"]={"a17BundleFiles":len(a17_norm),"ds4Files":len(ds4_norm),
  "common":len(inter),"onlyA17":sorted(set(a17_norm)-set(ds4_norm))[:10],"onlyDs4":sorted(set(ds4_norm)-set(a17_norm))[:10],
  "hashMismatch":[k for k in inter if a17_norm[k]!=ds4_norm[k]][:10],
  "equal": len(inter)==len(a17_norm)==len(ds4_norm) and all(a17_norm[k]==ds4_norm[k] for k in inter)}
# npm tar counts and versions
npm_map, npm_dirs, npm_files = tar_map(src_npm)
res["npm"]={"files":npm_files,"dirs":npm_dirs,"members":npm_files+npm_dirs}
def get(p):
    e=npm_map.get(p)
    if not e: return None
    # re-read to extract content
    with tarfile.open(fileobj=io.BytesIO(src_npm), mode="r:gz") as t:
        f=t.extractfile(p)
        return f.read() if f else None
version_files={}
for p in ["package/package.json","package/npm/package.json","package/npm/pipocket-extensions/node_modules/@juicesharp/rpiv-ask-user-question/package.json","package/npm/pipocket-extensions/node_modules/@juicesharp/rpiv-todo/package.json","package/npm/pipocket-extensions/node_modules/pi-lens/package.json","package/npm/pipocket-extensions/node_modules/pi-powerline-footer/package.json","package/npm/pipocket-extensions/node_modules/pi-subagents/package.json","package/npm/pipocket-extensions/node_modules/pi-web-access/package.json"]:
    b=get(p)
    if b:
        try: version_files[p]=json.loads(b.decode("utf-8")).get("version")
        except Exception: version_files[p]="parse-error"
res["npmVersions"]=version_files
# npm partitions
ext=[k for k in npm_map if k.startswith("package/npm/pipocket-extensions/")]
extdirs=0
# recompute dirs under extension by scanning tar again
with tarfile.open(fileobj=io.BytesIO(src_npm), mode="r:gz") as t:
    for mbr in t:
        if mbr.isdir() and mbr.name.startswith("package/npm/pipocket-extensions/"): extdirs+=1
res["npmPartition"]={"extFiles":len(ext),"extDirs":extdirs,"extEntries":len(ext)+extdirs,
  "restFiles":npm_files-len(ext),"restDirs":npm_dirs-extdirs,"restEntries":(npm_files-len(ext))+(npm_dirs-extdirs)}
# extract cli.js & npm-cli.js for host smoke later
with tarfile.open(fileobj=io.BytesIO(src_pi), mode="r:gz") as t:
    for name in t.getnames():
        if name.endswith("/dist/bundle/cli.js") or name=="dist/bundle/cli.js" or name.endswith("dist/bundle/index.js"):
            f=t.extractfile(name); 
            if f: open(os.path.join(WORK,"pi-"+os.path.basename(name)),"wb").write(f.read())
# delivered asset manifest & provenance
res["deliveredManifestJson"]=open(os.path.join(D5,"after-images","engine_manifest-asset17.json"),"rb").read().decode()
res["provenanceSha"]=hbytes(open(os.path.join(D5,"after-images","pipocket-local-modifications-asset17.json"),"rb").read())
json.dump(res,open(os.path.join(ROOT,"logs","52-ds5-assets.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
