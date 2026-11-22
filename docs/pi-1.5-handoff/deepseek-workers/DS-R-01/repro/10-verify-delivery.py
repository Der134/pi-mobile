# -*- coding: utf-8 -*-
"""Generic delivery verifier (prep). Usage:
python 10-verify-delivery.py --dir <delivery> [--manifest SHA256.json] [--twice]
Prints JSON summary; writes logs/verify-<slug>.json with per-file hashes."""
import os, sys, json, hashlib, argparse, datetime

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def parse_manifest(path):
    raw = open(path, "rb").read()
    m = json.loads(raw)
    files = m.get("files")
    listed = {}
    if isinstance(files, dict):
        for k, v in files.items():
            if isinstance(v, str): listed[k.replace("\\", "/")] = v.lower()
            elif isinstance(v, dict):
                listed[k.replace("\\", "/")] = (v.get("sha256") or v.get("hash") or v.get("actual") or "").lower()
    elif isinstance(files, list):
        for it in files:
            if isinstance(it, dict) and (it.get("path") or it.get("file")):
                listed[(it.get("path") or it.get("file")).replace("\\", "/")] = (it.get("sha256") or it.get("hash") or it.get("actual") or "").lower()
    return raw, m, listed

def all_files(root):
    out = []
    for r, d, f in os.walk(root):
        for fn in f:
            out.append(os.path.relpath(os.path.join(r, fn), root).replace("\\", "/"))
    return sorted(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--twice", action="store_true")
    ap.add_argument("--outlog", default=None)
    a = ap.parse_args()
    pkg = a.dir.rstrip("/\\")
    res = {"package": pkg, "now": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}
    mp = None
    for cand in ([a.manifest] if a.manifest else ["SHA256.json", "MANIFEST.json", "SHA256.MANIFEST.json"]):
        if cand and os.path.exists(os.path.join(pkg, cand)):
            mp = os.path.join(pkg, cand); break
    if not mp:
        res["error"] = "no manifest found"; print(json.dumps(res, ensure_ascii=False, indent=1)); return
    raw, m, listed = parse_manifest(mp)
    res["manifest"] = os.path.relpath(mp, pkg).replace("\\", "/")
    res["manifestSha256"] = hashlib.sha256(raw).hexdigest()
    res["declaredFileCount"] = m.get("fileCount") if isinstance(m, dict) else None
    res["listed"] = len(listed)
    passes = 2 if a.twice else 1
    mism = {}; rows = None
    for i in range(passes):
        rows = {}
        mism = {}
        for rel, want in sorted(listed.items()):
            p = os.path.join(pkg, rel)
            if not os.path.exists(p):
                mism[rel] = "MISSING"; continue
            got = sha256(p)
            rows[rel] = got
            if want and got != want: mism[rel] = {"want": want, "got": got}
    res["readPasses"] = passes
    res["hashed"] = len(rows)
    res["mismatch"] = mism
    actual = all_files(pkg)
    extra = [x for x in actual if x not in set(listed) and x != res["manifest"]]
    res["actualFiles"] = len(actual)
    res["extraFiles"] = sorted(extra)
    res["missingCount"] = sum(1 for v in mism.values() if v == "MISSING")
    res["mismatchCount"] = len(mism) - res["missingCount"]
    slug = os.path.basename(pkg).replace(" ", "_")
    dest = a.outlog or os.path.join(r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8", "logs", "verify-" + slug + ".json")
    json.dump({"summary": {k: res[k] for k in res if k not in ("rows",)}, "rows": rows}, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    res["log"] = dest
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
