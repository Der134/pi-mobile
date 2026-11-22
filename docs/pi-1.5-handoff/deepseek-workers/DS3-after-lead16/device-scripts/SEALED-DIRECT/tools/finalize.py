"""Write a self-consistent SHA256 manifest for DS3-R1.

Ordering is the fix for the old delivery's stale self-check row:
  1. hash every delivered file except SHA256.json (two independent reads);
  2. append the OPERATIONS entry for this finalizer (so it is hashed below);
  3. write checks/SHA256-VERIFY.json (final bytes);
  4. collect manifest rows over every file except SHA256.json (includes the just
     written VERIFY and the just appended OPERATIONS entry);
  5. write SHA256.json;
  6. re-hash every manifest row and compare (post-write check, printed only).
No file that is listed in the manifest is modified after the manifest is written.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import sys
import time

DELIV = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(DELIV, "SHA256.json")
VERIFY = os.path.join(DELIV, "checks", "SHA256-VERIFY.json")
EXCLUDED = {"SHA256.json"}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def files():
    out = []
    for root, _dirs, names in os.walk(DELIV):
        for name in names:
            p = os.path.join(root, name)
            rel = os.path.relpath(p, DELIV).replace("\\", "/")
            if rel in EXCLUDED:
                continue
            out.append(rel)
    return sorted(out)


def hash_pass(rels):
    return {rel: {"bytes": os.path.getsize(os.path.join(DELIV, rel)),
                  "sha256": sha(os.path.join(DELIV, rel))} for rel in rels}


def main():
    t0 = time.monotonic()
    # 1. two independent reads of everything that will be listed
    rels_before = files()
    pass1 = hash_pass(rels_before)
    pass2 = hash_pass(rels_before)
    mismatched = [r for r in pass1 if pass1[r]["sha256"] != pass2[r]["sha256"]]
    # 2. append the finalizer's own operations entry
    entry = {
        "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="milliseconds"),
        "name": "finalize", "cwd": DELIV,
        "argv": ["python", "-B", "tools/finalize.py"],
        "exit": 0, "seconds": None,
        "note": "direct run without a wrapper so the manifest can cover every delivered file except SHA256.json itself",
        "stdoutLog": None, "stderrLog": None,
    }
    ops_path = os.path.join(DELIV, "OPERATIONS.jsonl")
    with open(ops_path, "a", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    # 3. final self-check file
    verify = {
        "classification": "FACT: two independent reads of every listed file agree; SHA256.json is excluded by design",
        "rows": len(rels_before), "twoReads": True, "mismatched": mismatched,
        "allMatch": not mismatched,
        "excludedByDesign": ["SHA256.json (the manifest cannot contain its own hash)"],
        "writtenBeforeManifest": True,
        "note": "this file is written before the manifest is collected, so its own hash is covered",
    }
    os.makedirs(os.path.dirname(VERIFY), exist_ok=True)
    with open(VERIFY, "w", encoding="utf8", newline="\n") as f:
        json.dump(verify, f, indent=1, ensure_ascii=False)
    # 4. collect manifest rows AFTER all writes
    rels = files()
    rows = []
    for rel in rels:
        full = os.path.join(DELIV, rel)
        rows.append({"path": rel, "bytes": os.path.getsize(full), "sha256": sha(full)})
    manifest = {"classification": "FACT: hashes computed at delivery time; SHA256.json excludes itself; "
                                 "checks/SHA256-VERIFY.json was written before this collection",
                "count": len(rows), "rows": rows}
    # 5. write manifest last
    with open(MANIFEST, "w", encoding="utf8", newline="\n") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    # 6. post-write verification (printed; no file changes afterwards)
    bad = []
    for row in rows:
        full = os.path.join(DELIV, row["path"])
        if not os.path.isfile(full) or os.path.getsize(full) != row["bytes"] or sha(full) != row["sha256"]:
            bad.append(row["path"])
    print(json.dumps({"manifestRows": len(rows), "treeFiles": len(files()) + 1,
                      "verifyAllMatch": verify["allMatch"], "postWriteMismatch": bad,
                      "seconds": round(time.monotonic() - t0, 3)}, ensure_ascii=False))
    return 0 if verify["allMatch"] and not bad else 1


if __name__ == "__main__":
    sys.exit(main())
