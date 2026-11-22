
import hashlib, json, os
EX = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672/lens"
MAN = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672/src/app/assets/engine/lens-assets-manifest.json"
NAT = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672/src/app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/LENS-MEMBERS.json"
m = json.load(open(MAN, encoding="utf-8")); files = m["files"]
def sha(p):
    h = hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()
prefix = "package/"
missing=[]; mism=[]; seen=set()
for rel, want in files.items():
    p = os.path.join(EX, (prefix+rel).replace("/", os.sep))
    if not os.path.isfile(p): missing.append(rel); continue
    if sha(p) != want: mism.append(rel)
allrels = []
for root,_,fns in os.walk(EX):
    for fn in fns:
        p = os.path.join(root,fn); rel = os.path.relpath(p,EX).replace("\\","/")
        allrels.append(rel); seen.add(rel)
extra = [r for r in allrels if r[len(prefix):] not in files or not r.startswith(prefix)]
res = {"manifestFiles": len(files), "extractedFiles": len(allrels),
       "missing": missing[:10], "missingCount": len(missing), "mismatch": mism[:10], "mismatchCount": len(mism),
       "extra": extra[:10], "extraCount": len(extra)}

nat_sha = sha(NAT)
cands = ["npm/node_modules/@ast-grep/cli/ast-grep","npm/node_modules/@ast-grep/cli/sg"]
res["astGrepCli"] = {}
for c in cands:
    p = os.path.join(EX, (prefix+c).replace("/", os.sep))
    if os.path.isfile(p):
        b = open(p,"rb").read()
        res["astGrepCli"][c] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
            "isELF": b[:4] == b"\x7fELF", "equalsJniLib": hashlib.sha256(b).hexdigest() == nat_sha,
            "headHex": b[:16].hex()}
# npm packages
npmroot = os.path.join(EX, "package/npm/node_modules")
def pkglist(root):
    out = {}
    if not os.path.isdir(root): return out
    for name in sorted(os.listdir(root)):
        d = os.path.join(root,name)
        if not os.path.isdir(d): continue
        if name.startswith("@"):
            for sub in sorted(os.listdir(d)):
                pj = os.path.join(d,sub,"package.json")
                if os.path.isfile(pj):
                    j=json.load(open(pj, encoding="utf-8")); out[name+"/"+sub] = j.get("version")
        else:
            pj = os.path.join(d,"package.json")
            if os.path.isfile(pj):
                j=json.load(open(pj, encoding="utf-8")); out[name] = j.get("version")
    return out
res["npmPackages"] = pkglist(npmroot)
res["npmPackageCount"] = len(res["npmPackages"])
# pi-lens identity
pj = json.load(open(os.path.join(EX,"package/npm/node_modules/pi-lens/package.json"), encoding="utf-8"))
res["piLens"] = {k: pj.get(k) for k in ("name","version","license")}
res["piLens_dist"] = {"bytes": os.path.getsize(os.path.join(EX,"package/npm/node_modules/pi-lens/dist/index.js")),
                      "sha256": sha(os.path.join(EX,"package/npm/node_modules/pi-lens/dist/index.js"))}
# .installed marker
inst = os.path.join(EX,"package/.installed")
if os.path.isfile(inst):
    res["installedMarker"] = {"bytes": os.path.getsize(inst), "sha256": sha(inst), "text": open(inst,encoding="utf-8").read()[:500]}
# grammars
gr = {}
for root,_,fns in os.walk(EX):
    for fn in fns:
        if fn.endswith(".wasm"):
            p=os.path.join(root,fn); rel=os.path.relpath(p,os.path.join(EX,"package")).replace("\\","/")
            gr[rel]={"bytes":os.path.getsize(p),"sha256":sha(p)}
res["wasmFiles"]=gr; res["wasmCount"]=len(gr)
# notices dir
nd = os.path.join(EX,"package/notices")
res["notices"] = sorted(os.listdir(nd)) if os.path.isdir(nd) else None
res["ok"] = not missing and not mism and not extra
json.dump(res, open(OUT,"w",encoding="utf-8"), indent=2)
print(json.dumps({k:res[k] for k in ("manifestFiles","extractedFiles","missingCount","mismatchCount","extraCount","astGrepCli","npmPackageCount","piLens","piLens_dist","installedMarker","wasmCount","notices","ok")}, indent=1)[:6000])
