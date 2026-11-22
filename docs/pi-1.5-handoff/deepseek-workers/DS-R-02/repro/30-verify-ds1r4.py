# -*- coding: utf-8 -*-
"""DS1-R4 identity: two-pass manifest verification + excluded-file binding + bytes total."""
import os, json, hashlib, datetime
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4"
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106135656-aa32"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
mf_path = os.path.join(D,"SHA256.json")
raw = open(mf_path,"rb").read()
mf = json.loads(raw)
listed = mf["files"]
if isinstance(listed, dict):
    entries = [{"path": k, **({"sha256": v} if isinstance(v,str) else v)} for k,v in listed.items()]
else:
    entries = listed
excluded = {e["path"]: e.get("why") for e in mf.get("excluded", [])}
res = {"delivery": D, "manifest": "SHA256.json", "manifestSha256": hashlib.sha256(raw).hexdigest(),
       "manifestBytes": os.path.getsize(mf_path), "fileCountDeclared": mf.get("fileCount"),
       "listed": len(entries), "excluded": excluded, "declaredTotalBytes": mf.get("totalBytes"),
       "hashing": mf.get("hashing"), "scope": mf.get("scope"), "generatedAt": mf.get("generatedAt")}
actual = []
for r_,d_,f_ in os.walk(D):
    for fn in f_:
        actual.append(os.path.relpath(os.path.join(r_,fn), D).replace("\\","/"))
res["actualFilesOnDisk"] = len(actual)
passes = []
for i in (1,2):
    problems=[]; listed_bytes=0
    for e in entries:
        rel=e["path"]; p=os.path.join(D,rel)
        if not os.path.isfile(p):
            problems.append({"path":rel,"problem":"missing"}); continue
        listed_bytes += os.path.getsize(p)
        got=sha(p)
        if got != (e.get("sha256") or "").lower(): problems.append({"path":rel,"problem":"sha256"})
    passes.append({"pass": i, "problems": problems[:50], "problemCount": len(problems), "listedBytes": listed_bytes})
res["readPasses"] = passes
res["doubleReadConsistent"] = passes[0]["problemCount"] == passes[1]["problemCount"] and passes[0]["listedBytes"] == passes[1]["listedBytes"]
res["listedBytesMatchClaim"] = passes[0]["listedBytes"] == mf.get("totalBytes")
res["excludedFiles"] = [{"path": p, "exists": os.path.isfile(os.path.join(D,p)),
                         "sha256": sha(os.path.join(D,p)) if os.path.isfile(os.path.join(D,p)) else None,
                         "bytes": os.path.getsize(os.path.join(D,p)) if os.path.isfile(os.path.join(D,p)) else None} for p in excluded]
listed_set = {e["path"] for e in entries}
extra = sorted(set(actual) - listed_set - set(excluded))
res["unlistedExtras"] = extra
res["pass"] = (not passes[0]["problems"] and not passes[1]["problems"] and not extra
               and res["listedBytesMatchClaim"] and res["actualFilesOnDisk"] == len(entries)+len(excluded))
out = os.path.join(ROOT,"logs","30-verify-ds1r4.json")
json.dump(res, open(out,"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k:res[k] for k in ("manifestSha256","fileCountDeclared","listed","actualFilesOnDisk","declaredTotalBytes","hashing","doubleReadConsistent","listedBytesMatchClaim","unlistedExtras","pass")}, ensure_ascii=False, indent=1))
print("excluded:", json.dumps(res["excludedFiles"], ensure_ascii=False)[:800])
print("WROTE", out)
