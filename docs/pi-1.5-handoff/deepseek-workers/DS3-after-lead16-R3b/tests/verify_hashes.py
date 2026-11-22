"""Verify the delivery SHA256.json manifest (self-excluding, with one seal record).

Manifest format: {"algorithm": "sha256", "files": {rel: {bytes, sha256}}}.
SHA256.json itself and checks/SEAL-VERIFY-FINAL.json (the post-copy seal record) are not
members of the manifest; every other delivered file must be listed and match.

Run from anywhere:  python -B tests/verify_hashes.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDED = {"SHA256.json", "checks/SEAL-VERIFY-FINAL.json"}


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


doc = json.loads((ROOT / "SHA256.json").read_text(encoding="utf8"))
files = doc["files"] if isinstance(doc, dict) and "files" in doc else doc
problems = []
for rel, info in files.items():
    path = ROOT / rel
    if not path.is_file():
        problems.append({"path": rel, "problem": "missing"})
    elif sha_file(path) != info["sha256"]:
        problems.append({"path": rel, "problem": "sha256 mismatch"})
actual = {path.relative_to(ROOT).as_posix() for path in ROOT.rglob("*")
          if path.is_file() and "__pycache__" not in path.as_posix()}
extras = sorted(actual - set(files) - EXCLUDED)
result = {"files": len(files), "selfIncluded": "SHA256.json" in files,
          "excluded": sorted(EXCLUDED), "unlistedExtras": extras,
          "problems": problems,
          "pass": not problems and "SHA256.json" not in files and not extras}
print(json.dumps(result, indent=1))
sys.exit(0 if result["pass"] else 1)
