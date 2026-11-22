
import hashlib, json, os, re

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
C2R4 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105"
NATIVE = os.path.join(TEMP, "src/app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so")
LICDIR = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/NATIVE-CLOSURE.json"

def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

out = json.load(open(OUT, encoding="utf-8"))
meta = {}
for r in json.load(open(os.path.join(LICDIR,"crates.json"), encoding="utf-8"))["rows"]:
    meta[f'{r["name"]}-{r["version"]}'] = r

# compile set from two build logs
comp = {}
for d in ("build-evidence-1","build-evidence-2"):
    p = os.path.join(C2R4, d, "build.stderr")
    txt = open(p, "rb").read().decode("utf-8","replace")
    for line in txt.splitlines():
        m = re.search(r'Compiling ([A-Za-z0-9_.\-]+) v([0-9][0-9A-Za-z.\-+]*)', line)
        if m: comp.setdefault(f"{m.group(1)}-{m.group(2)}", []).append(d)
out["compileLogs"] = {"files": [os.path.join(C2R4, d, "build.stderr") for d in ("build-evidence-1","build-evidence-2")],
                      "sha256": [sha_file(os.path.join(C2R4, d, "build.stderr")) for d in ("build-evidence-1","build-evidence-2")],
                      "uniqueCrates": len(comp)}
out["compileSet"] = sorted(comp)
out["compileSetMatchesMetadata"] = sorted([c for c in comp if c in meta])
out["compileSetNotInMetadata"] = sorted([c for c in comp if c not in meta])

# 15 crates: map package name-version
miss = json.load(open(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/missing-crate-sources.json", encoding="utf-8"))
un15 = {f'{m["package"]["name"]}-{m["package"]["version"]}': m for m in miss}
out["upstream15"] = sorted(un15)
linked = set(out["linkedCrates"])
out["upstream15Linked"] = sorted([t for t in un15 if t in linked])
out["upstream15InCompileSet"] = sorted([t for t in un15 if t in comp])
out["upstream15NotInCompileSet"] = sorted([t for t in un15 if t not in comp])

cmap = json.load(open(os.path.join(LICDIR,"crate-license-map.json"), encoding="utf-8"))
resolved = {f'{r["name"]}-{r["version"]}': r for r in cmap["resolved"]}
unres = {f'{r["name"]}-{r["version"]}': r for r in cmap["unresolved"]}
out["unresolvedMap"] = sorted(unres)
def classify(t):
    if t in resolved and resolved[t].get("texts"): return "resolvedText"
    if t in un15: return "upstream15Text"
    if meta.get(t, {}).get("workspace"): return "workspaceRootLicense"
    return "noText"
for label, s in (("compile", set(comp)), ("linked", linked)):
    cls = {}
    for t in s: cls.setdefault(classify(t), []).append(t)
    out[label + "Class"] = {k: sorted(v) for k,v in cls.items()}
    out[label + "NoText"] = sorted(cls.get("noText", []))

# workspace license mapping evidence
wl = json.load(open(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/workspace-license-mapping.json", encoding="utf-8"))
out["workspaceLicenseMapping"] = wl if isinstance(wl, list) else wl
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({k: (len(out[k]) if isinstance(out[k], list) else out[k]) for k in
                  ("compileSet","compileSetNotInMetadata","linkedCount","upstream15Linked","upstream15InCompileSet",
                   "upstream15NotInCompileSet","compileNoText","linkedNoText","unresolvedMap")}, indent=1)[:6000])
