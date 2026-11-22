"""Post-manifest double read: read SHA256.json twice and hash every listed file twice.

Nothing is written; the result is printed (and optionally echoed to stdout as JSON).
Exit 0 only when both reads agree, every listed file matches, and the manifest
excludes only itself.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_manifest(delivery: Path):
    return json.loads((delivery / "SHA256.json").read_text(encoding="utf8"))


def main(delivery_path):
    delivery = Path(delivery_path).resolve()
    first = read_manifest(delivery)
    time.sleep(0.2)
    second = read_manifest(delivery)
    rows1 = first.get("rows") or []
    rows2 = second.get("rows") or []
    manifest_sha = sha(delivery / "SHA256.json")
    problems = []
    if rows1 != rows2:
        problems.append("SHA256.json changed between the two reads")
    if first.get("count") != len(rows1):
        problems.append("declared count %r != row count %d" % (first.get("count"), len(rows1)))
    listed = {}
    for row in rows1:
        rel = row["path"]
        if rel == "SHA256.json":
            problems.append("manifest includes itself")
            continue
        listed[rel] = row
    hashes_first = {}
    for rel, row in sorted(listed.items()):
        path = delivery / rel
        if not path.is_file():
            problems.append("missing file: %s" % rel)
            continue
        digest = sha(path)
        hashes_first[rel] = digest
        if digest != row["sha256"]:
            problems.append("hash mismatch: %s" % rel)
        if path.stat().st_size != row["bytes"]:
            problems.append("size mismatch: %s" % rel)
    hashes_second = {}
    for rel in sorted(listed):
        path = delivery / rel
        if path.is_file():
            hashes_second[rel] = sha(path)
    if hashes_first != hashes_second:
        problems.append("second read disagreed for at least one file")
    unlisted = []
    for path in delivery.rglob("*"):
        if path.is_file():
            rel = path.relative_to(delivery).as_posix()
            if rel != "SHA256.json" and rel not in listed:
                unlisted.append(rel)
    if unlisted:
        problems.append("unlisted files: %r" % unlisted[:10])
    result = {"scope": "FACT: post-manifest double read of the delivered tree",
              "manifestSha256": manifest_sha, "count": len(rows1),
              "filesHashedTwice": len(hashes_second),
              "doubleReadAgrees": rows1 == rows2 and hashes_first == hashes_second,
              "unlistedCount": len(unlisted),
              "problems": problems,
              "pass": not problems}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
