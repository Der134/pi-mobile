
import hashlib, json, os, tarfile, urllib.request

C2R4 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105"
SRCTAR = os.path.join(C2R4, "ast-grep-0.51.0-source.tar")
LOCK = os.path.join(C2R4, "Cargo.lock")
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/NATIVE-PROVENANCE.json"

def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

res = {"at": "2026-11-06T03:00:00+08:00"}
res["sourceTar"] = {"path": SRCTAR, "bytes": os.path.getsize(SRCTAR), "sha256": sha_file(SRCTAR)}
res["cargoLock"] = {"path": LOCK, "bytes": os.path.getsize(LOCK), "sha256": sha_file(LOCK)}
t = tarfile.open(SRCTAR, "r")
names = t.getnames()
res["sourceTar"]["members"] = len(names)
res["sourceTar"]["topLevel"] = sorted({n.split("/")[0] for n in names})[:20]
res["sourceTar"]["hasWorkspaceCargoToml"] = any(n.endswith("/Cargo.toml") and n.count("/") == 1 for n in names)
# find Cargo.toml with version 0.51.0 at root
rootc = [n for n in names if n.count("/") == 1 and n.endswith("/Cargo.toml")]
if rootc:
    txt = t.extractfile(rootc[0]).read().decode("utf-8", "replace")
    res["sourceTar"]["rootCargoToml"] = rootc[0]
    res["sourceTar"]["rootCargoTomlHead"] = txt[:600]
    res["sourceTar"]["versionLine"] = [l for l in txt.splitlines() if l.strip().startswith("version") or "version" in l and "workspace" in l][:5]
# read build inputs
bi = json.load(open(os.path.join(C2R4, "build-evidence-1", "build-inputs.json"), encoding="utf-8"))
res["buildInputs1"] = bi
bi2 = json.load(open(os.path.join(C2R4, "build-evidence-2", "build-inputs.json"), encoding="utf-8"))
res["buildInputs2"] = bi2
# github tag -> commit (official api.github.com)
try:
    req = urllib.request.Request("https://api.github.com/repos/ast-grep/ast-grep/git/ref/tags/0.51.0", headers={"User-Agent":"pipocket-audit","Accept":"application/vnd.github+json"})
    j = json.load(urllib.request.urlopen(req, timeout=45))
    res["githubTag"] = {"url": "https://api.github.com/repos/ast-grep/ast-grep/git/ref/tags/0.51.0", "sha": j.get("object",{}).get("sha"), "type": j.get("object",{}).get("type")}
except Exception as e:
    res["githubTag"] = {"error": str(e)[:300]}
json.dump(res, open(OUT,"w",encoding="utf-8"), indent=2)
print(json.dumps({k:res[k] for k in ("sourceTar","cargoLock","buildInputs1","buildInputs2","githubTag")}, indent=1)[:5000])
