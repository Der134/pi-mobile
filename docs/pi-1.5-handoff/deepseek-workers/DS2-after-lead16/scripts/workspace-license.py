
import hashlib, json, os, tarfile, urllib.request

C2R4 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105"
SRCTAR = os.path.join(C2R4, "ast-grep-0.51.0-source.tar")
WMAP = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/workspace-license-mapping.json"
WROOT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/workspace-license-root.json"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/WORKSPACE-LICENSE.json"

def sha(b): return hashlib.sha256(b).hexdigest()
t = tarfile.open(SRCTAR, "r")
names = t.getnames()
root = [n for n in names if n.count("/") == 0 and n.endswith("LICENSE")]
res = {"sourceTar": SRCTAR, "bytes": os.path.getsize(SRCTAR), "sha256": sha(open(SRCTAR,"rb").read()), "rootLicenseMembers": root}
if root:
    b = t.extractfile(root[0]).read()
    res["rootLicense"] = {"member": root[0], "bytes": len(b), "sha256": sha(b)}
# workspace crate Cargo.toml licenses
members = [n for n in names if n.startswith("crates/") and n.count("/") == 2 and n.endswith("/Cargo.toml")]
res["workspaceCrates"] = []
for m in sorted(members):
    txt = t.extractfile(m).read().decode("utf-8", "replace")
    lic = [l.strip() for l in txt.splitlines() if l.strip().startswith("license")]
    pkg = m.split("/")[1]
    res["workspaceCrates"].append({"crate": pkg, "member": m, "licenseLines": lic})
# compare with mapping json
wm = json.load(open(WMAP, encoding="utf-8"))
res["mappingCount"] = len(wm)
res["mapping"] = wm
# official root LICENSE at pinned commit
u = "https://raw.githubusercontent.com/ast-grep/ast-grep/48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a/LICENSE"
try:
    req = urllib.request.Request(u, headers={"User-Agent":"pipocket-audit"})
    b = urllib.request.urlopen(req, timeout=45).read()
    res["officialRootLicense"] = {"url": u, "status": 200, "bytes": len(b), "sha256": sha(b),
        "equalsSourceTar": sha(b) == res.get("rootLicense",{}).get("sha256"),
        "equalsNoticeText": sha(b) == "9929990d721f73985503498a0182a0214df5a7fe47723eb9ba355579d609fe05"}
except Exception as e:
    res["officialRootLicense"] = {"url": u, "error": str(e)[:300]}
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({k: res[k] for k in ("rootLicense","officialRootLicense","mappingCount")}, indent=1))
print("workspace crates:", [(w["crate"], w["licenseLines"]) for w in res["workspaceCrates"]])
