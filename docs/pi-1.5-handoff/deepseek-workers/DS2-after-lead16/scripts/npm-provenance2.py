
import hashlib, io, json, os, subprocess, tarfile, time, urllib.request

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
TGZ = os.path.join(TEMP, "src/app/assets/engine/lens-assets.tgz")
MAN = os.path.join(TEMP, "src/app/assets/engine/lens-assets-manifest.json")
NPMJSON = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/npm.json"
PIPATCH = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/pi-lens-android.patch"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/NPM-PROVENANCE.json"
DL = os.path.join(TEMP, "npm-official")
os.makedirs(DL, exist_ok=True)
def sha(b): return hashlib.sha256(b).hexdigest()

# load lens bundle in memory from the fixed tgz
t = tarfile.open(TGZ, "r:gz")
members = t.getmembers()
bundle_all = {}
for m in members:
    if m.isfile():
        bundle_all[m.name] = t.extractfile(m).read()
manifest = json.load(open(MAN, encoding="utf-8"))
# re-verify manifest in memory
missing = [rel for rel in manifest["files"] if ("package/" + rel) not in bundle_all]
mism = [rel for rel, want in manifest["files"].items() if ("package/"+rel) in bundle_all and sha(bundle_all["package/"+rel]) != want]
asset_members = {"manifestFiles": len(manifest["files"]), "bundleFiles": len(bundle_all), "missing": len(missing), "mismatch": len(mism),
                 "archiveSha256": sha(open(TGZ,"rb").read()), "manifestSha256": sha(open(MAN,"rb").read())}

nm = json.load(open(NPMJSON, encoding="utf-8"))
res = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "assetMembers": asset_members, "rows": [], "downloadedBytes": 0}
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
    r["bytesMatch"] = len(data) == row["tarballBytes"]; r["shaMatch"] = r["tarballSha256"] == row["tarballSha256"]
    try:
        tt = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
        official = {}
        for m in tt.getmembers():
            if not m.isfile(): continue
            rel = m.name.split("/",1)[1] if "/" in m.name else m.name
            official[rel] = tt.extractfile(m).read()
    except Exception as e:
        r["extractError"] = str(e)[:200]; res["rows"].append(r); continue
    bpath = row["bundlePath"].rstrip("/")
    bundle = {rel[len("package/" + bpath) + 1:]: b for rel, b in bundle_all.items() if rel.startswith("package/" + bpath + "/")}
    only_off = sorted(set(official) - set(bundle)); only_bun = sorted(set(bundle) - set(official))
    diff = sorted([p for p in set(official) & set(bundle) if official[p] != bundle[p]])
    r.update({"fileCountOfficial": len(official), "fileCountBundle": len(bundle),
              "onlyInOfficial": only_off, "onlyInBundle": only_bun, "contentDifferences": diff,
              "plainMatch": not only_off and not only_bun and not diff})
    if name == "pi-lens" and diff == ["dist/index.js"]:
        work = os.path.join(TEMP, "pi-lens-patchwork")
        if os.path.isdir(work): __import__("shutil").rmtree(work)
        os.makedirs(work)
        for rel, b in official.items():
            p = os.path.join(work, rel.replace("/", os.sep)); os.makedirs(os.path.dirname(p), exist_ok=True); open(p,"wb").write(b)
        proc = subprocess.run(["git","-c","core.autocrlf=false","apply","-p2",PIPATCH], cwd=work, capture_output=True, text=True)
        patched = open(os.path.join(work,"dist","index.js"),"rb").read() if os.path.isfile(os.path.join(work,"dist","index.js")) else b""
        r["patchApply"] = {"exit": proc.returncode, "stdout": proc.stdout[-500:], "stderr": proc.stderr[-1000:]}
        r["patchedSha256"] = sha(patched)
        r["patchedMatchesBundle"] = patched == bundle.get("dist/index.js")
        r["patchedShaMatchesRecorded"] = r["patchedSha256"] == (row.get("modifiedFromPublished") or {}).get("bundleIndexSha256")
    if name == "web-tree-sitter":
        r["extraWasmHashes"] = {p: sha(bundle[p]) for p in only_bun if p.endswith(".wasm")}
    res["rows"].append(r)

res["summary"] = {
  "packages": len(res["rows"]),
  "plainMatch": sum(1 for r in res["rows"] if r.get("plainMatch")),
  "piLensPatchedMatch": next((r.get("patchedMatchesBundle") for r in res["rows"] if r.get("name")=="pi-lens"), None),
  "piLensPatchExit": next((r.get("patchApply",{}).get("exit") for r in res["rows"] if r.get("name")=="pi-lens"), None),
  "webTreeSitterExtraWasm": next((r.get("extraWasmHashes") for r in res["rows"] if r.get("name")=="web-tree-sitter"), None),
  "allTarballHashMatch": all(r.get("shaMatch") for r in res["rows"]),
  "allAccounted": all(r.get("plainMatch") or r.get("patchedMatchesBundle") or (r.get("name")=="web-tree-sitter" and not r.get("onlyInOfficial") and not r.get("contentDifferences")) for r in res["rows"]),
  "downloadedBytes": res["downloadedBytes"],
}
json.dump(res, open(OUT,"w",encoding="utf-8"), indent=2)
print(json.dumps({"assetMembers": asset_members, "summary": res["summary"]}, indent=1))
for r in res["rows"]:
    print(r["name"], "| plain:", r.get("plainMatch"), "| onlyOff:", len(r.get("onlyInOfficial") or []), "| onlyBun:", len(r.get("onlyInBundle") or []), "| diff:", len(r.get("contentDifferences") or []), "| patched:", r.get("patchedMatchesBundle"), "| patchExit:", r.get("patchApply",{}).get("exit"))
