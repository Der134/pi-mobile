
import hashlib, json, os, re

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
C2R4 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105"
NATIVE = os.path.join(TEMP, "src/app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so")
CRATES_JSON = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/crates.json"
MAP_JSON = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/crate-license-map.json"
LICDIR = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses"
UPLOADED = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/upstream-notices.json"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/NATIVE-CLOSURE.json"

def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

out = {"at": "2026-11-06", "native": {"path": NATIVE, "bytes": os.path.getsize(NATIVE), "sha256": sha_file(NATIVE)}}

# metadata
rows = json.load(open(CRATES_JSON, encoding="utf-8"))["rows"]
meta = {}
for r in rows:
    meta[f'{r["name"]}-{r["version"]}'] = {"name": r["name"], "version": r["version"],
        "license": r.get("license"), "source": r.get("source"), "workspace": r.get("workspace", False),
        "crateSha256": r.get("crateArchiveSha256") or r.get("crateSha256") or r.get("sha256")}
out["metadataCrates"] = len(meta)

# linked set from native binary strings
blob = open(NATIVE, "rb").read()
pat = re.compile(rb'index\.crates\.io-[0-9a-f]{6,32}[\\/]{1,2}([^\\/\x00\r\n"\'<>|*?]+)')
linked = {}
for m in pat.finditer(blob):
    token = m.group(1).decode("latin1")
    linked[token] = linked.get(token, 0) + 1
# also workspace paths (ast-grep source tree) in strings
wspat = re.compile(rb'ast-grep-[a-z\-]*[/\\]src[/\\]')
out["rawRegistryTokens"] = len(linked)
linkedMeta = sorted([t for t in linked if t in meta])
unmatchedTokens = sorted([t for t in linked if t not in meta])
out["linkedCrates"] = linkedMeta
out["linkedCount"] = len(linkedMeta)
out["linkedUnmatchedTokens"] = unmatchedTokens[:20]
out["linkedUnmatchedCount"] = len(unmatchedTokens)

# compile set from build logs
comp = {}
scanned = []
for root, dirs, files in os.walk(C2R4):
    dirs[:] = [d for d in dirs if d not in ("crate-license-texts","crate-license-inventory.json")]
    for fn in files:
        if not (fn.endswith(".stdout") or fn.endswith(".log") or fn.endswith(".txt")): continue
        p = os.path.join(root, fn)
        try:
            if os.path.getsize(p) > 40_000_000: continue
            txt = open(p, "rb").read().decode("utf-8", "replace")
        except Exception: continue
        if "Compiling " not in txt: continue
        scanned.append(os.path.relpath(p, C2R4))
        for line in txt.splitlines():
            m = re.search(r'Compiling ([A-Za-z0-9_.\-]+) v([0-9][0-9A-Za-z.\-+]*)', line)
            if m: comp[f"{m.group(1)}-{m.group(2)}"] = True
out["compileLogs"] = scanned
out["compileSetCount"] = len(comp)
out["compileSetMatchesMetadata"] = sorted([c for c in comp if c in meta])
out["compileSetNotInMetadata"] = sorted([c for c in comp if c not in meta])[:20]

# license mapping
cmap = json.load(open(MAP_JSON, encoding="utf-8"))
resolved = {f'{r["name"]}-{r["version"]}': r for r in cmap["resolved"]}
unresolved = {f'{r["name"]}-{r["version"]}': r for r in cmap["unresolved"]}
un15 = {u["crate"]: u for u in json.load(open(UPLOADED, encoding="utf-8"))}
workspaceRootLic = os.path.join(LICDIR, "crate-licenses", "ast-grep@0.51.0", "ast-grep-LICENSE")
out["workspaceRootLicense"] = {"path": workspaceRootLic, "exists": os.path.isfile(workspaceRootLic),
    "bytes": os.path.getsize(workspaceRootLic) if os.path.isfile(workspaceRootLic) else None,
    "sha256": sha_file(workspaceRootLic) if os.path.isfile(workspaceRootLic) else None}

cls = {"resolvedText": [], "upstream15": [], "workspaceRoot": [], "unresolvedOther": []}
for t in linkedMeta:
    if t in resolved and resolved[t].get("texts"):
        cls["resolvedText"].append(t)
    elif t in un15:
        cls["upstream15"].append(t)
    elif meta[t]["workspace"]:
        cls["workspaceRoot"].append(t)
    else:
        cls["unresolvedOther"].append(t)
out["linkedLicenseClass"] = cls
out["linkedWithoutLicenseEvidence"] = cls["unresolvedOther"]

# which of 15 are linked
out["upstream15Linked"] = sorted([t for t in un15 if t in linked])
out["upstream15NotLinked"] = sorted([t for t in un15 if t not in linked])
out["upstream15InCompileSet"] = sorted([t for t in un15 if t in comp])

# platform excluded from NOTICE
out["platformExcluded"] = ["r-efi-6.0.0", "winapi-i686-pc-windows-gnu-0.4.0", "winapi-x86_64-pc-windows-gnu-0.4.0"]
out["platformExcludedInLinked"] = [t for t in out["platformExcluded"] if t in linked]
out["platformExcludedInCompile"] = [t for t in out["platformExcluded"] if t in comp]

json.dump(out, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({k: out[k] for k in ("metadataCrates","linkedCount","rawRegistryTokens","linkedUnmatchedCount","compileSetCount","linkedWithoutLicenseEvidence","upstream15Linked","upstream15NotLinked","upstream15InCompileSet","platformExcludedInLinked","platformExcludedInCompile","workspaceRootLicense")}, indent=1)[:5000])
print("scanned logs:", len(scanned))
