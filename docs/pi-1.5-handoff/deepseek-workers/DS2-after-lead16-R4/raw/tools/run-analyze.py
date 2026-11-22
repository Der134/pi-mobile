#!/usr/bin/env python
"""P4-3: run the real Dart analyzer after product changes (separate evidence file)."""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(ROOT, "src", "app")
DART = r"F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe"
OUT = os.path.join(ROOT, "checks", "P4-analyze.json")
LOGS = os.path.join(ROOT, "logs")


def main():
    os.makedirs(LOGS, exist_ok=True)
    out_p = os.path.join(LOGS, "P4-dart-analyze.stdout.txt")
    err_p = os.path.join(LOGS, "P4-dart-analyze.stderr.txt")
    started = time.monotonic()
    with open(out_p, "wb") as fo, open(err_p, "wb") as fe:
        cp = subprocess.run([DART, "analyze"], cwd=APP, stdin=subprocess.DEVNULL,
                            stdout=fo, stderr=fe, timeout=1800)
    duration = round(time.monotonic() - started, 3)
    with open(out_p, "r", encoding="utf-8", errors="replace") as f:
        stdout = f.read()
    with open(err_p, "r", encoding="utf-8", errors="replace") as f:
        stderr = f.read()
    result = {
        "argv": [DART, "analyze"], "cwd": APP, "exit": cp.returncode,
        "durationSec": duration,
        "noIssuesFound": "No issues found" in (stdout + stderr),
        "stdoutPath": os.path.relpath(out_p, ROOT),
        "stderrPath": os.path.relpath(err_p, ROOT),
        "stdoutTail": stdout[-2000:], "stderrTail": stderr[-2000:],
    }
    result["ok"] = cp.returncode == 0 and result["noIssuesFound"]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"result": OUT, "exit": cp.returncode,
                      "noIssuesFound": result["noIssuesFound"],
                      "durationSec": duration,
                      "tail": (stdout + stderr)[-1200:], "ok": result["ok"]},
                     ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
