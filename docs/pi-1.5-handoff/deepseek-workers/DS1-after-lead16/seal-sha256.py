#!/usr/bin/env python3
"""Write SHA256.json for this delivery (excluding itself) and double-read every file."""
import hashlib, json, os, sys

OUT = sys.argv[1]
dest = os.path.join(OUT, "SHA256.json")
rows = []
for base, _d, files in os.walk(OUT):
    for f in sorted(files):
        p = os.path.join(base, f)
        rel = os.path.relpath(p, OUT).replace(os.sep, "/")
        if rel in ("SHA256.json", "checks/SHA256-VERIFY.json"):
            continue   # self-excluded: the verify file is written from this listing
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        rows.append({"path": rel, "bytes": os.path.getsize(p), "sha256": h.hexdigest()})
rows.sort(key=lambda r: r["path"])
data = {"root": OUT, "files": len(rows), "bytes": sum(r["bytes"] for r in rows),
        "aggregate": hashlib.sha256("".join(r["sha256"] for r in rows).encode()).hexdigest(),
        "algorithm": "sha256 over file bytes; aggregate = sha256 of the concatenated per-file hex digests in path order",
        "entries": rows}
json.dump(data, open(dest, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# double read: recompute from disk and compare against what was just written
again = json.load(open(dest, encoding="utf-8"))
bad = []
for e in again["entries"]:
    p = os.path.join(OUT, e["path"])
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != e["sha256"] or os.path.getsize(p) != e["bytes"]:
        bad.append(e["path"])
verify = {"files": again["files"], "mismatches": bad, "ok": not bad,
          "selfSha256": hashlib.sha256(open(dest, "rb").read()).hexdigest()}
json.dump(verify, open(os.path.join(OUT, "checks", "SHA256-VERIFY.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)
print(json.dumps({"files": again["files"], "bytes": again["bytes"],
                  "aggregate": again["aggregate"], "mismatches": bad}, ensure_ascii=False))
sys.exit(0 if not bad else 1)
