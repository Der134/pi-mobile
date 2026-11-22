"""Verify the freshly extracted source against the fixed 600-member manifest.

Reads the extraction root from WORK-ROOT.json.sourceCheckRoot.  Writes
checks/SOURCE-VERIFICATION.json.  Run this BEFORE cleanup and finalize.
"""
import hashlib, json, os
from pathlib import Path

PROJ = Path(r"F:/workspace/pi-mobile")
HANDOFF = PROJ / "docs/pi-1.5-handoff"
DELIV = HANDOFF / "deepseek-workers/DS3-R1"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    info = json.loads((DELIV / "WORK-ROOT.json").read_text(encoding="utf-8"))
    root = Path(info["sourceCheckRoot"])
    src = root / "src"
    if not src.is_dir():
        raise SystemExit("source extraction root not present: %s" % src)
    manifest = json.loads((HANDOFF / "C3-R4/final-v2-checks/source-before.json").read_text(encoding="utf-8"))
    missing, mismatch = [], []
    for m in manifest:
        p = src / m["path"]
        if not p.is_file():
            missing.append(m["path"])
            continue
        if p.stat().st_size != m["bytes"] or sha(p) != m["sha256"]:
            mismatch.append(m["path"])
    out = {
        "classification": "FACT: extracted working copy compared to the fixed 600-member source manifest",
        "sourceZip": "docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip",
        "sourceZipSha256": sha(HANDOFF / "C3-R4/final-v2/candidate-source.zip"),
        "manifest": "docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json",
        "extractionRoot": str(root),
        "members": len(manifest), "missing": missing, "mismatch": mismatch,
        "allMatch": not missing and not mismatch,
        "note": "tree used read-only for pub/analyze/runtime/logic; the extraction root is deleted before finalize",
    }
    (DELIV / "checks" / "SOURCE-VERIFICATION.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"allMatch": out["allMatch"], "members": len(manifest),
                      "missing": len(missing), "mismatch": len(mismatch)}))
    return 0 if out["allMatch"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
