# -*- coding: utf-8 -*-
import os, json, hashlib, re
A = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06"
AS = os.path.join(A, "accepted-scripts")
R3 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3"
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
ident = json.load(open(os.path.join(A, "SCRIPT-IDENTITIES.json"), encoding="utf-8"))
script_files = ident["scriptFiles"]
res = {"scriptCountDeclared": ident.get("scriptCount"), "scriptFiles": len(script_files), "scriptTreeSha256Declared": ident.get("scriptTreeSha256"), "authorTestsTreeSha256Declared": ident.get("authorTestsTreeSha256")}
# actual files under accepted-scripts
actual = []
for r_,d_,f_ in os.walk(AS):
    for fn in f_:
        actual.append(os.path.relpath(os.path.join(r_,fn), AS).replace("\\","/"))
res["actualAcceptedScriptsFiles"] = len(actual)
missing = [p for p in script_files if p not in actual]
extra = [p for p in actual if p not in script_files]
mism = [p for p in script_files if p in actual and sha(os.path.join(AS,p)) != script_files[p]]
res["identityCheck"] = {"missing": missing, "extra": extra, "mismatch": mism, "pass": not missing and not extra and not mism}
# tree digest python json.dumps sort_keys (run_all method)
hashes = {p: sha(os.path.join(AS,p)) for p in sorted(actual)}
res["treeDigestRunAllMethod"] = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
# author tests tree digest: R3 delivery tests/ 13 files
tests = {}
tdir = os.path.join(R3,"tests")
for fn in sorted(os.listdir(tdir)):
    p = os.path.join(tdir,fn)
    if os.path.isfile(p): tests[fn] = sha(p)
res["authorTestsTreeDigestRunAllMethod"] = hashlib.sha256(json.dumps(tests, sort_keys=True).encode()).hexdigest()
res["authorTestsFiles"] = len(tests)
# stale SHA256.json
old = json.load(open(os.path.join(AS,"SHA256.json"), encoding="utf-8"))
res["oldManifestKeys"] = list(old.keys())
rows = old.get("files") or old.get("rows")
if isinstance(rows, dict): oldmap = {k: (v if isinstance(v,str) else v.get("sha256")) for k,v in rows.items()}
else: oldmap = {r["path"]: r.get("sha256") for r in rows}
res["oldManifestRows"] = len(oldmap)
# normalize paths (old manifest paths may be relative to accepted-scripts or include prefix)
diff = []
for p,v in script_files.items():
    oldv = oldmap.get(p)
    if oldv is None: oldv = oldmap.get("accepted-scripts/"+p)
    if oldv != v:
        diff.append({"path": p, "scriptIdentities": v, "oldManifest": oldv, "disk": hashes.get(p)})
res["staleManifestDiff"] = {"count": len(diff), "items": diff}
# fixtures
res["fixtureHash"] = {"declared": ident.get("fixtureSha256"), "accepted_fixtures": sha(os.path.join(A,"accepted-fixtures/faux-server-r2.mjs")),
                      "script_tree_copy": hashes.get("fixtures/faux-server-r2.mjs")}
# static audit scans
def grep_tree(base, pattern, only_ext=None):
    out=[]
    for r_,d_,f_ in os.walk(base):
        for fn in f_:
            p=os.path.join(r_,fn)
            if only_ext and not fn.endswith(only_ext): continue
            try: t=open(p,encoding="utf-8",errors="ignore").read()
            except OSError: continue
            for i,line in enumerate(t.splitlines(),1):
                if re.search(pattern,line): out.append({"file":os.path.relpath(p,base).replace("\\","/"),"line":i,"text":line.strip()[:160]})
    return out
res["static"] = {
 "hardcodedFrefix": len(grep_tree(AS, r"F:/workspace/|F:\\workspace")),
 "cUsersTemp": len(grep_tree(AS, r"C:\\Users|%TEMP%")),
 "keyevent4": grep_tree(AS, r"keyevent\s+4"),
 "rmtree": grep_tree(AS, r"rmtree|Remove-Item\s+-Recurse|shutil\.rmtree"),
 "uninstall": grep_tree(AS, r"pm uninstall|uninstall\s"),
 "removeAll": grep_tree(AS, r"remove-all|--remove-all"),
 "phoneSerial": len(grep_tree(AS, r"3B1647011PA00000")),
 "network": grep_tree(AS, r"https?://|requests\.|urllib|fetch\(")[:6],
}
json.dump(res, open(os.path.join(ROOT,"logs","42-ds3r3b-check.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:7000])
