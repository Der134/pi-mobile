#!/usr/bin/env python3
"""Hash every file under <repo>/app/{lib,test,assets} plus pubspec/analysis files.
Used to prove the ORIGINAL candidate sources were never modified by this worker."""
import hashlib, json, os, sys
repo = os.path.normpath(sys.argv[1]); dest = sys.argv[2]
rows = []
for sub in [os.path.join("app", "lib"), os.path.join("app", "test"), os.path.join("app", "assets"),
            "app/pubspec.yaml", "app/pubspec.lock", "app/analysis_options.yaml"]:
    p = os.path.join(repo, sub)
    if os.path.isfile(p):
        paths = [p]
    else:
        paths = [os.path.join(b, f) for b, _d, fs in os.walk(p) for f in fs]
    for f in sorted(paths):
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        rows.append({"path": os.path.relpath(f, repo).replace("\\", "/"),
                     "bytes": os.path.getsize(f), "sha256": h.hexdigest()})
json.dump(rows, open(dest, "w", encoding="utf-8"), indent=1)
print(json.dumps({"files": len(rows), "bytes": sum(r["bytes"] for r in rows),
                  "aggregateSha256": hashlib.sha256("".join(r["sha256"] for r in rows).encode()).hexdigest()}))
