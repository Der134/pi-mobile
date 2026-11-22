"""Finalize the DS3-R2 delivery manifest.

Order matters (learned from the DS3-R1 self-check ordering defect):
  1. read every file twice and compare (in-memory double read);
  2. write checks/DELIVERY-VERIFY.json with that in-memory result;
  3. re-collect rows (now including DELIVERY-VERIFY) and write SHA256.json last;
  4. re-read SHA256.json and verify the tree, printing the result (no more writes).
SHA256.json is the only file excluded from its own manifest.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(delivery: Path):
    rows = []
    for path in sorted(delivery.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(delivery).as_posix()
        if rel == "SHA256.json":
            continue
        rows.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha(path)})
    return rows


def main(delivery_arg):
    delivery = Path(delivery_arg).resolve()
    first = collect(delivery)
    second = collect(delivery)
    double_ok = first == second
    verify = {
        "scope": "FACT: in-memory double read of the delivery tree before the manifest is written",
        "rows": len(first),
        "doubleReadAgrees": double_ok,
        "allMatch": double_ok,
        "excludes": ["SHA256.json"],
        "generatedBy": "tools/finalize-delivery.py",
    }
    (delivery / "checks" / "DELIVERY-VERIFY.json").write_text(
        json.dumps(verify, ensure_ascii=False, indent=1), encoding="utf8")
    rows = collect(delivery)
    manifest = {
        "classification": "FACT: hashes computed at delivery time; SHA256.json excludes itself; "
                          "checks/DELIVERY-VERIFY.json records the pre-manifest double read",
        "count": len(rows),
        "rows": rows,
    }
    (delivery / "SHA256.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf8")
    # post-write verification (no writes after this point)
    reread = json.loads((delivery / "SHA256.json").read_text(encoding="utf8"))
    problems = []
    if reread.get("count") != len(reread.get("rows") or []):
        problems.append("count mismatch")
    for row in reread.get("rows") or []:
        path = delivery / row["path"]
        if not path.is_file():
            problems.append("missing: " + row["path"])
            continue
        if sha(path) != row["sha256"]:
            problems.append("hash mismatch: " + row["path"])
        if path.stat().st_size != row["bytes"]:
            problems.append("size mismatch: " + row["path"])
    print(json.dumps({"manifestCount": len(rows), "postWritePass": not problems,
                      "problems": problems, "manifestSha256": sha(delivery / "SHA256.json")},
                     ensure_ascii=False))
    return 0 if not problems and double_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
