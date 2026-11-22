"""Verify the delivery SHA256.json manifest (non-self-including).

Run from anywhere:  python -B tests/verify_hashes.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
manifest = json.loads((ROOT / "SHA256.json").read_text(encoding="utf8"))


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


problems = []
for rel, info in manifest.items():
    path = ROOT / rel
    if not path.is_file():
        problems.append({"path": rel, "problem": "missing"})
    elif sha_file(path) != info["sha256"]:
        problems.append({"path": rel, "problem": "sha256 mismatch"})
result = {"files": len(manifest), "selfIncluded": "SHA256.json" in manifest,
          "problems": problems, "pass": not problems and "SHA256.json" not in manifest}
print(json.dumps(result, indent=1))
sys.exit(0 if result["pass"] else 1)
