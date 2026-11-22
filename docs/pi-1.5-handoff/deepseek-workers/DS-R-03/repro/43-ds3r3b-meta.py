# -*- coding: utf-8 -*-
import os, json, hashlib
A = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06"
AS = os.path.join(A,"accepted-scripts")
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
ident = json.load(open(os.path.join(A,"SCRIPT-IDENTITIES.json"), encoding="utf-8"))
rest = {k:v for k,v in ident.items() if k not in ("scriptFiles",)}
res = {"scriptIdentitiesMeta": rest}
# f1132e05 reproduction attempts
target = ident["authorTestsTreeSha256"]
R3 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
tdir = os.path.join(R3,"tests")
files = sorted(f for f in os.listdir(tdir) if os.path.isfile(os.path.join(tdir,f)))
plain = {f: sha(os.path.join(tdir,f)) for f in files}
variants = {
 "plain": hashlib.sha256(json.dumps(plain, sort_keys=True).encode()).hexdigest(),
 "tests_prefix": hashlib.sha256(json.dumps({"tests/"+k:v for k,v in plain.items()}, sort_keys=True).encode()).hexdigest(),
 "indent2": hashlib.sha256(json.dumps(plain, sort_keys=True, indent=2).encode()).hexdigest(),
 "compact": hashlib.sha256(json.dumps(plain, sort_keys=True, separators=(",",":")).encode()).hexdigest(),
 "lines": hashlib.sha256("".join("%s  %s\n"%(k,plain[k]) for k in sorted(plain)).encode()).hexdigest(),
}
res["authorTestsTarget"] = target
res["authorTestsVariants"] = {k:v for k,v in variants.items()}
res["authorTestsMatch"] = [k for k,v in variants.items() if v==target]
# old manifest structure
old = json.load(open(os.path.join(AS,"SHA256.json"), encoding="utf-8"))
rows = old["rows"]
res["oldRowsCount"] = len(rows)
res["oldSample"] = rows[:3]
oldmap = {r["path"]: r.get("sha256") for r in rows}
actual = {}
for r_,d_,f_ in os.walk(AS):
    for fn in f_:
        rel = os.path.relpath(os.path.join(r_,fn),AS).replace("\\","/")
        actual[rel]=sha(os.path.join(r_,fn))
missing_rows = sorted(set(actual)-set(oldmap))
extra_rows = sorted(set(oldmap)-set(actual))
mismatch = []
for p,w in oldmap.items():
    if p in actual and actual[p]!=w: mismatch.append({"path":p,"old":w,"disk":actual[p],"identities":ident["scriptFiles"].get(p)})
res["oldVsDisk"] = {"missingRowsForFiles": missing_rows, "rowsWithoutFiles": extra_rows, "mismatchCount": len(mismatch), "mismatch": mismatch,
  "diskEqualsIdentitiesForMismatch": all(m["disk"]==m["identities"] for m in mismatch if m["identities"]),
  "oldEqualsIdentitiesForMismatch": [m["path"] for m in mismatch if m["old"]==m["identities"]]}
# cleanup-temp guards
ct = open(os.path.join(AS,"tools/cleanup-temp.py"), encoding="utf-8").read()
res["cleanupTempGuards"] = {"mentionsTemp": ("pipocket-ds3r1-" in ct), "mentionsTempEnv": ("TEMP" in ct), "file": "tools/cleanup-temp.py"}
json.dump(res, open(os.path.join(ROOT,"logs","43-ds3r3b-metadata.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:5000])
