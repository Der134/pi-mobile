
import hashlib, io, json, os, tarfile, urllib.request

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
SRCTAR = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/ast-grep-0.51.0-source.tar"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/SOURCE-TAR-VS-OFFICIAL.json"
def sha(b): return hashlib.sha256(b).hexdigest()

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent":"pipocket-audit/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read(), r.status, r.geturl()

res = {"at": "2026-11-06", "sourceTar": {"bytes": os.path.getsize(SRCTAR), "sha256": sha(open(SRCTAR,"rb").read())}}
urls = {
  "tag": "https://codeload.github.com/ast-grep/ast-grep/tar.gz/refs/tags/0.51.0",
  "commit": "https://codeload.github.com/ast-grep/ast-grep/tar.gz/48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a",
}
official = {}
for k, u in urls.items():
    try:
        b, status, final = fetch(u)
        official[k] = {"url": u, "finalUrl": final, "status": status, "bytes": len(b), "sha256": sha(b)}
        t = tarfile.open(fileobj=io.BytesIO(b), mode="r:gz")
        tree = {}
        for m in t.getmembers():
            if not m.isfile(): continue
            rel = m.name.split("/", 1)[1] if "/" in m.name else m.name
            data = t.extractfile(m).read()
            tree[rel] = (len(data), sha(data))
        official[k]["files"] = len(tree)
        official[k]["tree"] = tree
    except Exception as e:
        official[k] = {"url": u, "error": str(e)[:300]}
res["official"] = {k: {kk: vv for kk, vv in v.items() if kk != "tree"} for k, v in official.items()}

# source tar tree
t = tarfile.open(SRCTAR, "r")
src = {}
for m in t.getmembers():
    if not m.isfile(): continue
    rel = m.name
    data = t.extractfile(m).read()
    src[rel] = (len(data), sha(data))
res["sourceTar"]["files"] = len(src)

for k in ("tag","commit"):
    if "tree" not in official.get(k, {}): continue
    tree = official[k]["tree"]
    only_src = sorted(set(src) - set(tree))
    only_off = sorted(set(tree) - set(src))
    diff = sorted([p for p in (set(src) & set(tree)) if src[p] != tree[p]])
    res[f"compare_{k}"] = {"onlyInSource": only_src[:20], "onlyInSourceCount": len(only_src),
                           "onlyInOfficial": only_off[:20], "onlyInOfficialCount": len(only_off),
                           "contentDiff": diff[:30], "contentDiffCount": len(diff)}
    # LICENSE diff detail
    lp = "LICENSE"
    if lp in src and lp in tree:
        srcb = t.extractfile([m for m in t.getmembers() if m.name == lp][0]).read()
        offb = official[k].get("licenseBytes")
        res.setdefault("license", {})[k] = {"sourceSha256": src[lp][1], "officialSha256": tree[lp][1],
            "sourceBytes": src[lp][0], "officialBytes": tree[lp][0]}
        # store official license bytes for diff
        mode = "r:gz"
        tt = tarfile.open(fileobj=io.BytesIO(fetch(urls[k])[0]), mode="r:gz")
        mm = [m for m in tt.getmembers() if m.isfile() and m.name.split("/",1)[1] == lp][0]
        res["license"][k]["officialText"] = tt.extractfile(mm).read().decode("utf-8", "replace")

json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({k: res[k] for k in res if k.startswith("compare_") or k in ("sourceTar","license")}, indent=1)[:7000])
