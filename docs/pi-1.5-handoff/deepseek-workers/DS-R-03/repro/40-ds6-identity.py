# -*- coding: utf-8 -*-
import os, json, hashlib
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16"
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
raw = open(os.path.join(D,"SHA256.json"),"rb").read()
mf = json.loads(raw)
res = {"manifestSha256": hashlib.sha256(raw).hexdigest(), "manifestBytes": len(raw), "keys": list(mf.keys())}
files = mf.get("files")
if isinstance(files, dict):
    entries = [{"path":k, **({"sha256":v} if isinstance(v,str) else v)} for k,v in files.items()]
else:
    entries = files or []
res["fileCountDeclared"] = mf.get("fileCount")
res["listed"] = len(entries)
res["excluded"] = mf.get("excluded") or mf.get("excludes")
res["actualFiles"] = sum(len(f_) for _,_,f_ in os.walk(D))
problems = []
for e in entries:
    rel = e.get("path"); p = os.path.join(D, rel)
    if not os.path.isfile(p): problems.append({"path": rel, "why": "missing"}); continue
    got = sha(p)
    want = (e.get("sha256") or "").lower()
    if got != want: problems.append({"path": rel, "why": "sha256", "got": got, "want": want})
res["firstPassProblems"] = problems
actual = set()
for r_,d_,f_ in os.walk(D):
    for fn in f_: actual.add(os.path.relpath(os.path.join(r_,fn), D).replace("\\","/"))
listed = {e["path"] for e in entries}
excl = set()
if isinstance(res["excluded"], list):
    for x in res["excluded"]:
        excl.add(x if isinstance(x,str) else (x.get("path") or ""))
res["unlisted"] = sorted(actual - listed - excl - {"SHA256.json"})
res["missingFromDiskCount"] = len([p for p in problems if p["why"]=="missing"])
json.dump(res, open(os.path.join(ROOT,"logs","40-ds6-identity.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:4000])
