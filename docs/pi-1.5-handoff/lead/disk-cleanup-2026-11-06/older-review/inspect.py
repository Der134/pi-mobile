import sys,json,hashlib,os,datetime
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
base=Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff")
out=Path(__file__).parent
targets=[
("C1-R2","C1-R2","CLEANUP.json","newTaskRoot"),
("C1-R4","C1-R4","CLEANUP.json","ownWindowsRoot"),
("C1-R5-bench","C1-R5/benchmark-platform","WINDOWS-CLEANUP.json","root"),
("lead-C3-R3","lead/C3-R3-review","cleanup.json","leaderRoot"),
("lead-C3-R4-independent","lead/C3-R4-independent-audit","cleanup.json","path")]
records=[]
for name,rel,cleanup,key in targets:
    root=base/rel;f=root/cleanup;raw=f.read_bytes();data=json.loads(raw.decode("utf-8-sig"));p=Path(data[key])
    rec={"name":name,"archive":str(root),"cleanup":str(f),"cleanupSha256":hashlib.sha256(raw).hexdigest(),"path":str(p),"exists":p.exists(),"children":[e.name for e in p.iterdir()] if p.exists() else [],"archiveCandidates":[e.name for e in root.iterdir() if e.is_file() and any(s in e.name.lower() for s in ["sha","source","verify","final","manifest","cleanup"])]}
    manifest=root/"SHA256.json"
    if manifest.exists():
        mraw=manifest.read_bytes();m=json.loads(mraw.decode("utf-8-sig"))
        rec["manifest"]=str(manifest);rec["manifestSha256"]=hashlib.sha256(mraw).hexdigest();rec["manifestType"]=type(m).__name__;rec["schema"]=list(m.keys()) if isinstance(m,dict) else None;rec["sample"]=str(m)[:1200]
    records.append(rec)
    print(json.dumps(rec,ensure_ascii=True),flush=True)
(out/"TARGETS.json").write_text(json.dumps(records,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
