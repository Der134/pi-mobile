"""Verify the isolated R1b tree equals the delivered R1b post-image (51 files)."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(r"D:/PiAndroidTemp/workspaces/DS3-r2-20261106-1055")
R1B = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R1b")
OUT = ROOT / "checks" / "rebuild-r1b.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    manifest = json.loads((R1B / "checks" / "post-image.json").read_text(encoding="utf8"))
    files = manifest["files"]
    tree = {p.relative_to(ROOT / "r1b").as_posix(): sha(p)
            for p in sorted((ROOT / "r1b").rglob("*")) if p.is_file()}
    mismatches = [rel for rel in files if tree.get(rel) != files[rel]["sha256"]]
    extras = sorted(set(tree) - set(files))
    missing = sorted(set(files) - set(tree))
    tree_sha = hashlib.sha256(json.dumps(tree, sort_keys=True).encode()).hexdigest()
    report = {"classification": "FACT: isolated R1b tree rebuilt from the delivered patches and "
                              "hash-compared to R1b checks/post-image.json",
              "rebuiltFiles": len(tree), "expectedFiles": len(files),
              "mismatches": mismatches, "extras": extras, "missing": missing,
              "treeSha256": tree_sha,
              "pass": not mismatches and not extras and not missing}
    OUT.write_text(json.dumps(report, indent=1), encoding="utf8")
    print(json.dumps({"pass": report["pass"], "files": len(tree),
                      "treeSha256": tree_sha}))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
