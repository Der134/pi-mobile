# -*- coding: utf-8 -*-
"""DS-R identity double-read: r2 dispatch, DS-R package, candidate-source.zip."""
import os, json, hashlib, zipfile, datetime, sys
ROOT  = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
DISP  = r"D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2"
DSR   = r"D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106"
FDISP = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r2-receipt-2026-11-06"
ZIP   = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"
EXPECT = {
 "dipatchManifestSha": "7bb5a5c5ca08d8f7d479a2540890ce8baa0417d335e373f33522d7225ca6b8d2",
 "zipSha": "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659",
 "zipSize": 427334154, "zipFiles": 622,
 "piTgz": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
 "npmTgz": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866",
 "engineManifest": "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2",
}
def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()

def verify_pkg(pkg, manifest_rel="SHA256.json"):
    mp=os.path.join(pkg,manifest_rel)
    raw=open(mp,"rb").read(); m=json.loads(raw)
    res={"pkg":pkg,"manifestSha256":hashlib.sha256(raw).hexdigest(),
         "declaredFileCount":m.get("fileCount"),"algorithm":m.get("algorithm")}
    files=m.get("files"); listed={}
    if isinstance(files,dict):
        for k,v in files.items():
            listed[k.replace("\\","/")] = v if isinstance(v,str) else (v.get("sha256") if isinstance(v,dict) else None)
    res["listed"]=len(listed)
    rows=[]; missing=[]; mismatch=[]
    for rel,want in sorted(listed.items()):
        p=os.path.join(pkg,rel)
        if not os.path.exists(p): missing.append(rel); continue
        got=sha256(p)
        rows.append({"path":rel,"sha256":got,"declared":want})
        if want and want.lower()!=got: mismatch.append({"path":rel,"want":want,"got":got})
    res.update({"missing":missing,"mismatch":mismatch,"rows":rows})
    return res

res={"now":datetime.datetime.now().astimezone().isoformat(timespec="seconds")}
# read #2 of dispatch + F copy + DS-R pkg
res["dispatchRead2"]=verify_pkg(DISP)
res["fCopyDispatch"]=verify_pkg(FDISP)
res["dsrRead2"]=verify_pkg(DSR)
res["expect"]=EXPECT
res["dispatchRead2"]["manifestMatchesExpected"] = res["dispatchRead2"]["manifestSha256"]==EXPECT["dipatchManifestSha"]
res["dsrRead2"]["manifestSha256"] # no expected

# compare F copy rows against D rows
d={r["path"]:r["sha256"] for r in res["dispatchRead2"]["rows"]}
f={r["path"]:r["sha256"] for r in res["fCopyDispatch"]["rows"]}
res["dispatchVsF"]={"dOnly":sorted(set(d)-set(f))[:20],"fOnly":sorted(set(f)-set(d))[:20],
                    "hashDiff":[k for k in set(d)&set(f) if d[k]!=f[k]][:20]}

# candidate-source.zip
z={"path":ZIP,"exists":os.path.exists(ZIP)}
if z["exists"]:
    st=os.stat(ZIP); z["size"]=st.st_size; z["mtime"]=datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")
    z["sha256"]=sha256(ZIP)
    z["sizeMatches"]=z["size"]==EXPECT["zipSize"]; z["shaMatches"]=z["sha256"]==EXPECT["zipSha"]
    with zipfile.ZipFile(ZIP) as zf:
        names=zf.namelist()
        z["members"]=len(names)
        z["fileMembers"]=sum(1 for n in names if not n.endswith("/"))
        bad=[]; links=[]
        for info in zf.infolist():
            n=info.filename
            if n.startswith("/") or n.startswith("\\\\") or ":" in n.split("/")[0] or ".." in n.split("/"):
                bad.append(n)
            # symlink check: unix mode in external_attr
            mode=(info.external_attr>>16)&0xFFFF
            if mode and (mode & 0xF000)==0xA000: links.append(n)
        z["unsafePaths"]=bad[:20]; z["symlinks"]=links[:20]
        z["topLevel"]=sorted({n.split("/")[0] for n in names})[:20]
        # locate tgz & manifest members
        z["piTgzMembers"]=[n for n in names if n.endswith("pi.tgz")]
        z["npmTgzMembers"]=[n for n in names if n.endswith("npm.tgz")]
        z["manifestMembers"]=[n for n in names if "engine_manifest" in n or "ENGINE-MANIFEST" in n.upper()]
        cnt=0
        for n in z["piTgzMembers"]+z["npmTgzMembers"]+z["manifestMembers"]:
            h=hashlib.sha256()
            with zf.open(n) as fh:
                for b in iter(lambda: fh.read(1<<20), b""): h.update(b)
            z.setdefault("memberHashes",{})[n]=h.hexdigest()
        z["testzip"]="running"
    # full CRC test (slow) in same pass
    with zipfile.ZipFile(ZIP) as zf:
        badcrc=zf.testzip()
    z["testzip"]=badcrc if badcrc else "OK"
    z["piTgzOk"]=all(v==EXPECT["piTgz"] for k,v in z.get("memberHashes",{}).items() if k.endswith("pi.tgz"))
    z["npmTgzOk"]=all(v==EXPECT["npmTgz"] for k,v in z.get("memberHashes",{}).items() if k.endswith("npm.tgz"))
    z["manifestOk"]=all(v==EXPECT["engineManifest"] for k,v in z.get("memberHashes",{}).items() if "manifest" in k.lower())
res["zip"]=z
dest=os.path.join(ROOT,"logs","02-inputs.json")
json.dump(res,open(dest,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps({k:({"manifestSha256":v.get("manifestSha256"),"listed":v.get("listed"),"declared":v.get("declaredFileCount"),
                      "missing":len(v.get("missing",[])),"mismatch":len(v.get("mismatch",[]))} if "rows" in v else v)
                  for k,v in res.items() if k in ("dispatchRead2","fCopyDispatch","dsrRead2","dispatchVsF")},ensure_ascii=False,indent=1))
print(json.dumps({k:v for k,v in z.items() if k not in ("memberHashes",)},ensure_ascii=False,indent=1))
print("WROTE",dest)
