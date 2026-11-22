
import hashlib, io, json, os, tarfile, urllib.request

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
SRCTAR = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/ast-grep-0.51.0-source.tar"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/SOURCE-TAR-VS-OFFICIAL.json"
def sha(b): return hashlib.sha256(b).hexdigest()

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent":"pipocket-audit/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()

res = json.load(open(OUT, encoding="utf-8"))
official_bytes = {}
for k, u in {"tag":"https://codeload.github.com/ast-grep/ast-grep/tar.gz/refs/tags/0.51.0",
             "commit":"https://codeload.github.com/ast-grep/ast-grep/tar.gz/48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a"}.items():
    b = fetch(u)
    official_bytes[k] = b
    t = tarfile.open(fileobj=io.BytesIO(b), mode="r:gz")
    tree = {}
    for m in t.getmembers():
        if not m.isfile(): continue
        rel = m.name.split("/",1)[1] if "/" in m.name else m.name
        tree[rel] = t.extractfile(m).read()
    st = tarfile.open(SRCTAR, "r")
    src = {m.name: st.extractfile(m).read() for m in st.getmembers() if m.isfile()}
    diffs = []; crlf = []
    for p in sorted(set(src) | set(tree)):
        a = src.get(p); b2 = tree.get(p)
        if a is None or b2 is None: diffs.append(p); continue
        an = a.replace(b"\r\n", b"\n")
        bn = b2.replace(b"\r\n", b"\n")
        if an != bn: diffs.append(p)
        if a != an: crlf.append(p)
    res[f"normalized_{k}"] = {"filesSource": len(src), "filesOfficial": len(tree),
        "diffAfterCRLFNormalize": diffs[:40], "diffCount": len(diffs),
        "sourceFilesWithCRLF": len(crlf),
        "officialTarSha256": res["official"][k]["sha256"]}
res["sourceTar"]["crlfNormalizedContentMatchesOfficialTag"] = (res["normalized_tag"]["diffCount"] == 0)
# cargo lock + version fields
st = tarfile.open(SRCTAR, "r")
src = {m.name: st.extractfile(m).read() for m in st.getmembers() if m.isfile()}
res["rootCargoToml"] = src.get("Cargo.toml", b"").decode("utf-8","replace")[:1500]
res["lockNormalizedSha256"] = sha(src.get("Cargo.lock", b"").replace(b"\r\n", b"\n"))
off = tarfile.open(fileobj=io.BytesIO(official_bytes["tag"]), mode="r:gz")
offl = {}
for m in off.getmembers():
    if m.isfile(): offl[m.name.split("/",1)[1]] = off.extractfile(m).read()
res["officialLockNormalizedSha256"] = sha(offl.get("Cargo.lock", b"").replace(b"\r\n", b"\n"))
res["lockNormalizedEqual"] = res["lockNormalizedSha256"] == res["officialLockNormalizedSha256"]
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({k: res.get(k) for k in ("normalized_tag","normalized_commit","lockNormalizedEqual")}, indent=1)[:4000])
print("rootCargoToml head:", res["rootCargoToml"][:400])
