
import hashlib, json, os, tarfile, time

TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
REG = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105/cargo-offline-registry.tar"
MAP = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/crate-license-map.json"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/CRATE-LICENSE-BULK.json"

def sha(b): return hashlib.sha256(b).hexdigest()

cmap = json.load(open(MAP, encoding="utf-8"))
rows = cmap["resolved"]
tf = tarfile.open(REG, "r")
byname = {}
for e in tf.getmembers():
    if e.isfile():
        byname[e.name.split("/")[-1]] = e
res = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "resolvedRows": len(rows), "crateArchivesInTar": len(byname), "checked": 0, "ok": 0, "problems": [], "rows": []}
t0 = time.time()
for r in rows:
    key = f'{r["name"]}-{r["version"]}.crate'
    entry = byname.get(key)
    row = {"name": r["name"], "version": r["version"], "license": r.get("license"), "texts": len(r.get("texts") or []), "crate": key}
    if not entry:
        row["status"] = "CRATE_ARCHIVE_MISSING"; res["problems"].append(row); res["rows"].append(row); continue
    f = tf.extractfile(entry)
    raw = f.read()
    row["crateSha256"] = sha(raw)
    if r.get("crateArchiveSha256"):
        row["archiveHashMatchesRecord"] = row["crateSha256"] == r["crateArchiveSha256"]
    try:
        inner = tarfile.open(fileobj=__import__("io").BytesIO(raw), mode="r:gz")
    except Exception as e:
        row["status"] = "CRATE_UNREADABLE"; row["error"] = str(e)[:120]; res["problems"].append(row); res["rows"].append(row); continue
    files = {m.name.split("/", 1)[1]: m for m in inner.getmembers() if m.isfile() and "/" in m.name}
    missing = []; mism = []; oktexts = 0
    for t in (r.get("texts") or []):
        pth = t["path"]
        m = files.get(pth)
        if not m: missing.append(pth); continue
        b = inner.extractfile(m).read()
        if len(b) != t["bytes"] or sha(b) != t["sha256"]:
            mism.append({"path": pth, "bytes": len(b)}); continue
        oktexts += 1
    row["textsChecked"] = oktexts; row["missingTexts"] = missing; row["mismatchedTexts"] = mism
    row["status"] = "OK" if not missing and not mism else "PROBLEM"
    res["checked"] += 1
    if row["status"] == "OK": res["ok"] += 1
    else: res["problems"].append(row)
    res["rows"].append(row)
res["seconds"] = round(time.time()-t0,1)
res["allOk"] = len(res["problems"]) == 0
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({"resolvedRows": res["resolvedRows"], "checked": res["checked"], "ok": res["ok"], "problems": len(res["problems"]), "seconds": res["seconds"], "allOk": res["allOk"],
                  "problemSample": [{"name": p["name"], "version": p["version"], "status": p.get("status"), "missing": p.get("missingTexts"), "mism": p.get("mismatchedTexts")} for p in res["problems"][:10]]}, indent=1)[:5000])
