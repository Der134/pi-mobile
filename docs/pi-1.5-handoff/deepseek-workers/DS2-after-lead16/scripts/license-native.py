
import hashlib, json, os, re, subprocess, tarfile, time, urllib.request

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
REG = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/cargo-offline-registry.tar"
MISS = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/missing-crate-sources.json"
UN = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/upstream-notices.json"
BASE = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review"
NATIVE = os.path.join(TEMP, "src/app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so")
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/LICENSE-NATIVE-CLOSURE.json"

def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

res = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "steps": {}}

# 1. list registry tar, locate the 15 .crate files
miss = json.load(open(MISS, encoding="utf-8"))
un = {u["crate"]: u for u in json.load(open(UN, encoding="utf-8"))}
names = [m["crate"] for m in miss]
tf = tarfile.open(REG, "r")
entries = {e.name.split("/")[-1]: e for e in tf.getmembers() if e.isfile()}
res["registryTar"] = {"bytes": os.path.getsize(REG), "sha256": sha_file(REG), "files": len(tf.getmembers())}
found = {n: entries.get(n) for n in names}
res["registryTar"]["foundCount"] = sum(1 for v in found.values() if v)
res["registryTar"]["missing"] = [n for n,v in found.items() if not v]

# extract the 15 crates
crate_dir = os.path.join(TEMP, "crates15")
os.makedirs(crate_dir, exist_ok=True)
for n, e in found.items():
    if not e: continue
    f = tf.extractfile(e)
    with open(os.path.join(crate_dir, n), "wb") as out:
        out.write(f.read())
tf.close()

# 2. per-crate verification
def tar_sha_from_crate(crate_path):
    h = hashlib.sha256()
    with open(crate_path,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()

def crate_members(crate_path):
    t = tarfile.open(crate_path, "r:gz")
    return t, t.getmembers()

lic_pat = re.compile(r"(?i)^(license|licence|copying|copyright|notice|unlicense)(\.|$)")
rows = []
for m in miss:
    name = m["crate"]; pkg = m["package"]; ver = pkg["version"]; p = os.path.join(crate_dir, name)
    row = {"crate": name, "name": pkg.get("name"), "version": ver, "declaredLicense": pkg.get("license")}
    if not os.path.isfile(p):
        row["status"] = "MISSING_ARCHIVE"; rows.append(row); continue
    row["crateArchiveSha256"] = tar_sha_from_crate(p)
    row["crateArchiveSha256Matches"] = row["crateArchiveSha256"] == m["sha256"]
    t, members = crate_members(p)
    names_ = [x.name for x in members if x.isfile()]
    licfiles = [x for x in names_ if lic_pat.match(x.split("/")[-1])]
    row["licenseLikeFiles"] = licfiles
    row["noCommonLicenseFile"] = len(licfiles) == 0
    vcs = None; ctoml = None
    for x in members:
        base = x.name.split("/")[-1]
        if base == ".cargo_vcs_info.json" and x.isfile():
            vcs = json.loads(t.extractfile(x).read().decode("utf-8"))
        if base == "Cargo.toml" and x.isfile() and ctoml is None:
            ctoml = t.extractfile(x).read().decode("utf-8", "replace")
    row["vcsCommit"] = (vcs or {}).get("git", {}).get("sha1")
    row["vcsPathInVcs"] = (vcs or {}).get("path_in_vcs")
    row["expectedCommit"] = un[name]["commit"]
    row["commitMatches"] = row["vcsCommit"] == row["expectedCommit"]
    lm = re.search(r'(?m)^license\s*=\s*"([^"]+)"', ctoml or "")
    row["cargoTomlLicense"] = lm.group(1) if lm else None
    row["licenseExpressionMatches"] = (row["cargoTomlLicense"] or "").replace(" ", "") == (pkg.get("license") or "").replace(" ", "")
    row["upstreamText"] = {"saved": un[name]["saved"], "bytes": un[name]["bytes"], "sha256": un[name]["sha256"], "url": un[name]["url"]}
    lp = os.path.join(BASE, un[name]["saved"])
    row["savedTextPresent"] = os.path.isfile(lp)
    if row["savedTextPresent"]:
        row["savedTextSha256"] = sha_file(lp)
        row["savedTextMatches"] = row["savedTextSha256"] == un[name]["sha256"]
    rows.append(row)
res["crates15"] = rows

json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({"registryTar": res["registryTar"], "crateCount": len(rows),
                  "allArchiveHashMatch": all(r.get("crateArchiveSha256Matches") for r in rows),
                  "allNoCommonLicenseFile": all(r.get("noCommonLicenseFile") for r in rows),
                  "allCommitMatch": all(r.get("commitMatches") for r in rows),
                  "allLicenseExprMatch": all(r.get("licenseExpressionMatches") for r in rows),
                  "allSavedTextMatch": all(r.get("savedTextMatches") for r in rows)}, indent=1))
