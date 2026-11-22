import os,sys,json,hashlib,stat,zipfile,datetime,psutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8")
out=Path(__file__).parent
targets=json.loads((out/"TARGETS.json").read_text(encoding="utf-8"))
expected=Path(r"C:\Users\12648\AppData\Local\Temp").resolve()
def hfile(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(4*1024*1024),b""):h.update(b)
    return h.hexdigest()
def save(name,x):(out/name).write_text(json.dumps(x,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
def emit(x):print(json.dumps(x,ensure_ascii=True),flush=True)
results=[]
excluded_dirs={"node_modules",".git",".dart_tool",".gradle","build","avd","avd-home","__pycache__",".pi","node-compile-cache","npm-cache","ondevice-android"}
excluded_ext={".so",".apk",".tgz",".gz",".tar",".zip",".jar",".dll",".exe",".xz",".img",".qcow2",".vhdx"}
excluded_names={"auth.json","key.properties",".env"}
for target in targets:
    name=target["name"];ar=Path(target["archive"]);root=Path(target["path"])
    manifest=json.loads(Path(target["manifest"]).read_text(encoding="utf-8-sig"))
    records=manifest if isinstance(manifest,list) else manifest["files"]
    def check(r):
        p=(ar/r["path"]).resolve()
        if not p.is_relative_to(ar.resolve()):return {"path":r["path"],"status":"UNSAFE_PATH"}
        if p.name.lower()=="auth.json" or ".pi" in [s.lower() for s in p.parts]:return {"path":r["path"],"status":"SKIPPED_CREDENTIAL_OR_PI"}
        if not p.is_file():return {"path":r["path"],"status":"MISSING"}
        size=p.stat().st_size;digest=hfile(p)
        ok=digest.lower()==r["sha256"].lower() and size==r.get("bytes",size)
        return {"path":r["path"],"status":"PASS" if ok else "MISMATCH","bytes":size,"sha256":digest,"expectedSha256":r["sha256"],"expectedBytes":r.get("bytes")}
    with ThreadPoolExecutor(max_workers=4) as pool:checks=list(pool.map(check,records))
    save(name+"-archive-check.json",checks)
    counts={}
    for r in checks:counts[r["status"]]=counts.get(r["status"],0)+1
    by_hash={}
    for r in checks:
        if r["status"]=="PASS":by_hash.setdefault(r["sha256"],str(ar/r["path"]))
    issues=[r for r in checks if r["status"] not in ["PASS","SKIPPED_CREDENTIAL_OR_PI"]]
    emit({"kind":"ARCHIVE","name":name,"counts":counts,"issues":issues})
    total=files=0;reparse=[];sensitive=[];keys=[];preserved=[];matched=[];oversized=[];excluded=[];newest=0
    archivezip=out/(name+"-unique-source.zip")
    root_ok=root.exists() and root.resolve().parent==expected and not (root.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    if root_ok:
        for d,ds,fs in os.walk(root,followlinks=False):
            safe=[]
            for n in ds:
                q=Path(d)/n
                if q.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:reparse.append(str(q))
                else:safe.append(n)
            ds[:]=safe
            for n in fs:
                q=Path(d)/n
                try:s=q.lstat()
                except OSError:continue
                if s.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:reparse.append(str(q));continue
                files+=1;total+=s.st_size;newest=max(newest,s.st_mtime)
                if n.lower()=="auth.json":sensitive.append(str(q.relative_to(root)))
                if n.lower().endswith((".keystore",".jks",".p12",".pfx")):keys.append(str(q.relative_to(root)))
        with zipfile.ZipFile(archivezip,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
            for d,ds,fs in os.walk(root,followlinks=False):
                ds[:]=[n for n in ds if n.lower() not in excluded_dirs and not n.lower().startswith("chrome-profile") and not ((Path(d)/n).lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT)]
                for n in fs:
                    q=Path(d)/n;rel=str(q.relative_to(root)).replace("\\","/")
                    if n.lower() in excluded_names or q.suffix.lower() in excluded_ext or n.lower().endswith((".keystore",".jks",".p12",".pfx")):
                        excluded.append(rel);continue
                    s=q.lstat()
                    if s.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT:continue
                    if s.st_size>64*1024**2:oversized.append({"path":str(q),"bytes":s.st_size});continue
                    h=hfile(q)
                    r={"source":str(q),"relative":rel,"bytes":s.st_size,"sha256":h}
                    if h in by_hash:r["archiveMatch"]=by_hash[h];matched.append(r)
                    else:
                        entry=root.name+"/"+rel
                        z.write(q,entry);r["zipEntry"]=entry;preserved.append(r)
        with zipfile.ZipFile(archivezip) as z:
            assert z.testzip() is None
            for r in preserved:
                h=hashlib.sha256()
                with z.open(r["zipEntry"]) as f:
                    for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
                assert h.hexdigest()==r["sha256"]
    details={"path":str(root),"logicalBytes":total,"files":files,"parentAndRootValid":root_ok,"reparsePaths":reparse,"credentialPathsNotRead":sensitive,"signingPaths":keys,"archiveMatchedSources":matched,"additionalPreservedSources":preserved,"backup":str(archivezip) if archivezip.exists() else None,"backupSha256":hfile(archivezip) if archivezip.exists() else None,"backupBytes":archivezip.stat().st_size if archivezip.exists() else 0,"oversizedUnclassified":oversized,"excludedDirs":sorted(excluded_dirs),"excludedBinaryAndCredentialPaths":excluded,"newestModification":datetime.datetime.fromtimestamp(newest).astimezone().isoformat() if newest else None}
    save(name+"-source-preservation.json",details)
    current={"name":name,"path":str(root),"archive":str(ar),"cleanup":target["cleanup"],"manifest":target["manifest"],"manifestSha256":target["manifestSha256"],"archiveCounts":counts,"archiveIssues":issues,"rootValid":root_ok,"reparseCount":len(reparse),"signingCount":len(keys),"credentialCountNotRead":len(sensitive),"logicalBytes":total,"files":files,"archiveMatchedSourceCount":len(matched),"preservedSourceCount":len(preserved),"sourceBackup":str(archivezip) if archivezip.exists() else None,"sourceBackupSha256":details["backupSha256"],"sourceBackupBytes":details["backupBytes"],"oversized":oversized}
    results.append(current);save("RESULTS-IN-PROGRESS.json",results)
    emit({"kind":"PRESERVATION","name":name,"rootValid":root_ok,"reparse":len(reparse),"signing":len(keys),"logicalBytes":total,"matched":len(matched),"preserved":len(preserved),"backupBytes":details["backupBytes"],"oversized":oversized})
matches=[];related_unavailable=[];other_unavailable=[]
for p in psutil.process_iter(["pid","name"]):
    if p.pid in [os.getpid(),os.getppid()]:continue
    cmd="";cwd="";failed=[]
    try:cmd=" ".join(p.cmdline())
    except (psutil.Error,OSError):failed.append("cmdline")
    try:cwd=p.cwd()
    except (psutil.Error,OSError):failed.append("cwd")
    if failed:
        item={"pid":p.pid,"name":p.info["name"],"unavailable":failed}
        if (p.info["name"] or "").lower().startswith(("java","node","dart","python","qemu","emulator","codex")):related_unavailable.append(item)
        else:other_unavailable.append(item)
    hits=[t["path"] for t in targets if t["path"].lower() in cmd.lower() or cwd.lower()==t["path"].lower() or cwd.lower().startswith(t["path"].lower()+"\\")]
    if hits:matches.append({"pid":p.pid,"name":p.info["name"],"cwd":cwd,"roots":hits})
save("PROCESS-CHECK.json",{"at":datetime.datetime.now().astimezone().isoformat(),"matches":matches,"relatedUnavailable":related_unavailable,"systemOrOtherUnavailable":other_unavailable})
for r in results:
    blockers=[]
    if not r["rootValid"]:blockers.append("ROOT_NOT_VALID_OR_ALREADY_ABSENT")
    if r["reparseCount"]:blockers.append("REPARSE_PRESENT")
    if r["signingCount"]:blockers.append("SIGNING_MATERIAL_PRESENT")
    if r["oversized"]:blockers.append("UNCLASSIFIED_LARGE_FILES")
    if r["archiveIssues"]:blockers.append("ARCHIVE_DIFFERENCES_REQUIRE_CLASSIFICATION")
    if related_unavailable:blockers.append("RELATED_PROCESS_INFORMATION_UNAVAILABLE")
    if any(r["path"] in m["roots"] for m in matches):blockers.append("CURRENT_PROCESS_REFERENCE")
    r["status"]="READY" if not blockers else "RETAIN"
    r["blockers"]=blockers
save("RESULTS.json",results)
save("READY-TARGETS.json",[r for r in results if r["status"]=="READY"])
emit({"kind":"FINAL","results":results,"processMatches":matches,"relatedProcessUnavailable":related_unavailable})
