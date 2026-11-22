import hashlib, json, os, sys, zipfile, time, datetime

PROJ = r"F:/workspace/pi-mobile"
Z = os.path.join(PROJ, "docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip")
DELIV = os.path.join(PROJ, "docs/pi-1.5-handoff/deepseek-workers/DS3")
WORK = sys.argv[1]
DEST = os.path.join(WORK, "src")
MANIFEST = os.path.join(PROJ, "docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json")

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def main():
    t0 = time.time()
    with zipfile.ZipFile(Z) as z:
        bad = z.testzip()
        if bad is not None:
            print(json.dumps({"ok": False, "reason": "zip-testzip-failed", "entry": bad})); return 1
        infos = z.infolist()
        for i in infos:
            n = i.filename
            if n.startswith("/") or n.startswith("\\") or ".." in n.split("/") or ":" in n.split("/")[0]:
                print(json.dumps({"ok": False, "reason": "unsafe-path", "entry": n})); return 1
        os.makedirs(DEST, exist_ok=True)
        z.extractall(DEST)
    extractionSeconds = round(time.time() - t0, 3)
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    members = []
    missing, mismatch = [], []
    for m in manifest:
        p = os.path.join(DEST, m["path"].replace("/", os.sep))
        if not os.path.isfile(p):
            missing.append(m["path"]); continue
        st = os.stat(p)
        h = sha256(p)
        rec = {"path": m["path"], "bytes": st.st_size, "sha256": h,
               "expectedBytes": m["bytes"], "expectedSha256": m["sha256"],
               "match": (h == m["sha256"] and st.st_size == m["bytes"])}
        members.append(rec)
        if not rec["match"]:
            mismatch.append(m["path"])
    allFiles = []
    for root, dirs, files in os.walk(DEST):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, DEST).replace(os.sep, "/")
            allFiles.append((rel, os.path.getsize(p)))
    extra = sorted(set(r for r, _ in allFiles) - set(m["path"] for m in manifest))
    result = {
        "ok": not missing and not mismatch,
        "zipSha256Input": "9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c",
        "extractedFiles": len(allFiles),
        "manifestEntries": len(manifest),
        "missing": missing,
        "mismatch": mismatch,
        "extraFiles": extra[:50],
        "extraCount": len(extra),
        "extractionSeconds": extractionSeconds,
        "dest": DEST,
    }
    os.makedirs(os.path.join(DELIV, "checks"), exist_ok=True)
    with open(os.path.join(DELIV, "checks", "SOURCE-MEMBERS.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"members": members, "manifest": MANIFEST, "dest": DEST}, f, indent=1)
    with open(os.path.join(DELIV, "checks", "EXTRACTION.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result[k] for k in result if k != "missing" or True}, ensure_ascii=False))
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
