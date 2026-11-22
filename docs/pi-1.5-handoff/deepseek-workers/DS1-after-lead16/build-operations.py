#!/usr/bin/env python3
"""Build OPERATIONS.jsonl (one line per real operation) from the recorded command artifacts."""
import json, os, sys, glob

RAW = sys.argv[1]; SRC = sys.argv[2]; DEST = sys.argv[3]
rows = []
for p in sorted(glob.glob(os.path.join(RAW, "*COMMAND.json"))):
    c = json.load(open(p, encoding="utf-8"))
    base = os.path.basename(p).replace("-COMMAND.json", "")
    rows.append({
        "op": base,
        "argv": c.get("argv"),
        "cwd": c.get("cwd"),
        "startedAt": c.get("startedAt"),
        "seconds": round(c.get("seconds", 0), 3),
        "exit": c.get("exit"),
        "envSubset": c.get("env") or {},
        "roots": c.get("roots") or {"temp": c.get("env", {}).get("DS1R2_ROOT")},
        "stdoutLog": os.path.join(RAW, base + ".stdout.jsonl") if os.path.exists(
            os.path.join(RAW, base + ".stdout.jsonl")) else None,
        "stderrLog": os.path.join(RAW, base + ".stderr") if os.path.exists(
            os.path.join(RAW, base + ".stderr")) else None,
        "observerLog": os.path.join(RAW, base + "-OBSERVE.jsonl") if os.path.exists(
            os.path.join(RAW, base + "-OBSERVE.jsonl")) else None,
        "resultLog": os.path.join(RAW, base + "-RESULT.json") if os.path.exists(
            os.path.join(RAW, base + "-RESULT.json")) else None,
    })
# the non-python operations that still matter (hashes, extraction)
extra = [
    {"op": "source-verify-and-extract", "argv": ["python", "-X", "utf8", "verify_extract.py",
      "C:/Users/12648/AppData/Local/Temp/pipocket-ds1-after-lead16-20261106-023458",
      "checks/source-extraction.json"], "cwd": SRC, "exit": 0,
      "stdoutLog": os.path.join(SRC, "checks/source-extraction.json"),
      "note": "sha256 + size + zipfile.testzip + member-safety scan, then extract"},
    {"op": "fixtures-prep", "argv": ["python", "-X", "utf8", "prep-fixtures.py"],
     "cwd": SRC, "exit": 0, "stdoutLog": os.path.join(SRC, "checks/fixtures-prep.json")},
    {"op": "host-34-recount", "argv": ["python", "-X", "utf8", "build-host-34.py"],
     "cwd": SRC, "exit": 0, "stdoutLog": os.path.join(SRC, "checks/HOST-34-CASES.json")},
    {"op": "budget-analysis", "argv": ["python", "-X", "utf8", "summarize-budget.py"],
     "cwd": SRC, "exit": 0, "stdoutLog": os.path.join(SRC, "checks/BUDGET-ANALYSIS.json")},
    {"op": "rfc-patch-generation", "argv": ["python", "-X", "utf8", "gen-rfc.py"],
     "cwd": SRC, "exit": 0, "stdoutLog": os.path.join(SRC, "patches/RFC-PATCHES.json")},
]
rows.extend(extra)
with open(DEST, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(json.dumps({"operations": len(rows), "dest": DEST}, ensure_ascii=False))
