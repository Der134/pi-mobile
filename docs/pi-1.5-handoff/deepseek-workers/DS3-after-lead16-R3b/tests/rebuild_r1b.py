"""Verify a local R1b tree against the sealed R1b post-image (read-only).

The R1b tree is rebuilt only by tests/run_all_r3.py inside its owned replay root; this
script never writes outside the delivery's own checks/ directory and never touches the
old DS3-R2 task root.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TREE = ROOT / "r1b"
R1B = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R1b")


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if not TREE.is_dir():
        raise SystemExit("no local r1b tree at %s; run tests/run_all_r3.py to rebuild it"
                         % TREE)
    manifest = json.loads((R1B / "checks" / "post-image.json").read_text(encoding="utf-8"))
    expected = {rel: info["sha256"] for rel, info in manifest["files"].items()}
    actual = {path.relative_to(TREE).as_posix(): sha(path)
              for path in sorted(TREE.rglob("*"))
              if path.is_file() and "__pycache__" not in path.as_posix()}
    report = {
        "classification": "FACT: local R1b tree hash-compared with the sealed R1b "
                          "post-image; red-side fixture only",
        "tree": str(TREE), "expectedFiles": len(expected), "actualFiles": len(actual),
        "missing": sorted(set(expected) - set(actual)),
        "extra": sorted(set(actual) - set(expected)),
        "changed": sorted(rel for rel in set(expected) & set(actual)
                          if expected[rel] != actual[rel]),
    }
    report["pass"] = not (report["missing"] or report["extra"] or report["changed"])
    checks = ROOT / "checks"
    checks.mkdir(exist_ok=True)
    (checks / "rebuild-r1b.json").write_text(json.dumps(report, indent=1),
                                             encoding="utf-8")
    print(json.dumps({"pass": report["pass"], "files": len(actual)}))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
