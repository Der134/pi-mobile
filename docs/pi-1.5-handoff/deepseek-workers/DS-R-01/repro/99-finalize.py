# -*- coding: utf-8 -*-
"""Build and verify the DS-R-01 SHA256.json manifest (self-excluding) twice."""
import os, json, hashlib, datetime, sys
ROOT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS-R-01"
MANIFEST = os.path.join(ROOT, "SHA256.json")
def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def gather():
    out = {}
    for r_, d_, f_ in os.walk(ROOT):
        for fn in f_:
            p = os.path.join(r_, fn)
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            if rel == "SHA256.json": continue
            out[rel] = {"bytes": os.path.getsize(p), "sha256": sha_file(p)}
    return dict(sorted(out.items()))
files = gather()
doc = {"algorithm": "sha256",
       "classification": "DS-R-01 review delivery manifest; excludes itself; no self-containment",
       "generatedAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
       "fileCount": len(files), "files": files}
open(MANIFEST, "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False, indent=1))
manifest_sha = sha_file(MANIFEST)
results = []
for attempt in (1, 2):
    listed = json.load(open(MANIFEST, encoding="utf-8"))["files"]
    problems = []
    for rel, info in listed.items():
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p): problems.append({"path": rel, "problem": "missing"}); continue
        if sha_file(p) != info["sha256"]: problems.append({"path": rel, "problem": "sha256"})
        elif os.path.getsize(p) != info["bytes"]: problems.append({"path": rel, "problem": "bytes"})
    actual = set()
    for r_, d_, f_ in os.walk(ROOT):
        for fn in f_:
            rel = os.path.relpath(os.path.join(r_, fn), ROOT).replace("\\", "/")
            if rel != "SHA256.json": actual.add(rel)
    extra = sorted(actual - set(listed))
    results.append({"attempt": attempt, "files": len(listed), "problems": problems, "unlistedExtras": extra,
                    "pass": not problems and not extra})
summary = {"manifestSha256": manifest_sha, "fileCount": len(files), "doubleRead": results,
           "pass": all(r["pass"] for r in results)}
print(json.dumps(summary, ensure_ascii=False, indent=1))
sys.exit(0 if summary["pass"] else 1)
