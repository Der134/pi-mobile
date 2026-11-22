
import hashlib, io, json, os, subprocess, tarfile, time, urllib.request

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
LENS = os.path.join(TEMP, "lens", "package")
NPMJSON = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/npm.json"
PIPATCH = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/pi-lens-android.patch"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/NPM-PROVENANCE.json"
DL = os.path.join(TEMP, "npm-official")
os.makedirs(DL, exist_ok=True)
def sha(b): return hashlib.sha256(b).hexdigest()

nm = json.load(open(NPMJSON, encoding="utf-8"))
res = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "rows": [], "downloadedBytes": 0}
for row in nm["rows"]:
    name, ver = row["name"], row["version"]
    safe = (name + "-" + ver).replace("@","at").replace("/","_")
    tgz = os.path.join(DL, safe + ".tgz")
    r = {"name": name, "version": ver, "url": row["publishedTarball"], "bundlePath": row["bundlePath"]}
    if not os.path.isfile(tgz):
        try:
            req = urllib.request.Request(row["publishedTarball"], headers={"User-Agent":"pipocket-audit/1.0"})
            with urllib.request.urlopen(req, timeout=120) as f: data = f.read()
            open(tgz, "wb").write(data)
        except Exception as e:
            r["downloadError"] = str(e)[:200]; res["rows"].append(r); continue
    data = open(tgz, "rb").read()
    res["downloadedBytes"] += len(data)
    r["tarballBytes"] = len(data); r["tarballSha256"] = sha(data)
    r["bytesMatch"] = len(data) == row["tarballBytes"]
    r["shaMatch"] = r["tarballSha256"] == row["tarballSha256"]
    try:
        t = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
        official = {}
        for m in t.getmembers():
            if not m.isfile(): continue
            rel = m.name.split("/",1)[1] if "/" in m.name else m.name
            official[rel] = t.extractfile(m).read()
    except Exception as e:
        r["extractError"] = str(e)[:200]; res["rows"].append(r); continue
    bundleroot = os.path.join(LENS, row["bundlePath"].rstrip("/").replace("/", os.sep))
    bundle = {}
    for root, dirs, files in os.walk(bundleroot):
        for fn in files:
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, bundleroot).replace("\\", "/")
            bundle[rel] = open(p, "rb").read()
    only_off = sorted(set(official) - set(bundle))
    only_bun = sorted(set(bundle) - set(official))
    diff = sorted([p for p in set(official) & set(bundle) if official[p] != bundle[p]])
    r["fileCountOfficial"] = len(official); r["fileCountBundle"] = len(bundle)
    r["onlyInOfficial"] = only_off; r["onlyInBundle"] = only_bun; r["contentDifferences"] = diff
    r["plainMatch"] = not only_off and not only_bun and not diff
    # pi-lens special: apply combined android patch to official dist/index.js
    if name == "pi-lens" and diff == ["dist/index.js"]:
        work = os.path.join(TEMP, "pi-lens-patchwork")
        if os.path.isdir(work): __import__("shutil").rmtree(work)
        os.makedirs(work)
        for rel, b in official.items():
            p = os.path.join(work, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(b)
        proc = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "-p2", PIPATCH], cwd=work, capture_output=True, text=True)
        patched = open(os.path.join(work, "dist", "index.js"), "rb").read() if os.path.isfile(os.path.join(work,"dist","index.js")) else b""
        r["patchApply"] = {"exit": proc.returncode, "stdout": proc.stdout[-800:], "stderr": proc.stderr[-1200:]}
        r["patchedSha256"] = sha(patched)
        r["patchedMatchesBundle"] = patched == bundle.get("dist/index.js")
        r["patchedShaMatchesRecorded"] = r["patchedSha256"] == (row.get("modifiedFromPublished") or {}).get("bundleIndexSha256")
        r["documentedMismatchedOnly"] = diff == ["dist/index.js"]
    elif name == "web-tree-sitter":
        r["extraWasmHashes"] = {p: sha(bundle[p]) for p in only_bun if p.endswith(".wasm")}
    res["rows"].append(r)

ok_plain = [r for r in res["rows"] if r.get("plainMatch")]
special_ok = [r for r in res["rows"] if r.get("patchedMatchesBundle") or (r.get("name")=="web-tree-sitter" and len(r.get("onlyInOfficial",[]))==0)]
res["summary"] = {
  "packages": len(res["rows"]),
  "plainMatch": len(ok_plain),
  "piLensPatchedMatch": any(r.get("patchedMatchesBundle") for r in res["rows"]),
  "webTreeSitterExtraWasm": [r.get("extraWasmHashes") for r in res["rows"] if r.get("name")=="web-tree-sitter"],
  "allTarballHashMatch": all(r.get("shaMatch") for r in res["rows"]),
  "allAccounted": all(r.get("plainMatch") or r.get("patchedMatchesBundle") or r.get("name")=="web-tree-sitter" for r in res["rows"]),
}
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps(res["summary"], indent=1))
for r in res["rows"]:
    if not (r.get("plainMatch") or r.get("patchedMatchesBundle")):
        print("SPECIAL:", r["name"], "onlyOff=", r.get("onlyInOfficial"), "onlyBundle=", r.get("onlyInBundle"), "diff=", r.get("contentDifferences"), "patch=", r.get("patchApply"))
