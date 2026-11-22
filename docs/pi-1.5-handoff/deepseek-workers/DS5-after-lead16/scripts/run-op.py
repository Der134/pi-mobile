#!/usr/bin/env python
"""Run one operation under the DS5 D-drive scope, capturing argv/cwd/times/exit/logs.

Usage: python -X utf8 -B run-op.py <name> -- <program> [args...]
Appends one JSON line to OPERATIONS.jsonl (dataset root = parent of tools/).
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKROOT = HERE.parent
LOGDIR = TASKROOT / "evidence" / "logs"
LOGDIR.mkdir(parents=True, exist_ok=True)

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()

def main():
    if len(sys.argv) < 4 or sys.argv[2] != "--":
        print("Usage: run-op.py <name> -- <program> [args...]", file=sys.stderr)
        return 2
    name = sys.argv[1]
    argv = sys.argv[3:]
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    safe = "".join(c if (c.isalnum() or c in "-_") else "_" for c in name)[:80]
    out_log = LOGDIR / f"{stamp}-{safe}.stdout.txt"
    err_log = LOGDIR / f"{stamp}-{safe}.stderr.txt"
    started = now_iso()
    t0 = time.time()
    with open(out_log, "wb") as fo, open(err_log, "wb") as fe:
        try:
            proc = subprocess.run(argv, stdout=fo, stderr=fe)
            code = proc.returncode
        except FileNotFoundError as exc:
            fe.write(("FileNotFoundError: %s\n" % exc).encode())
            code = 127
        except Exception as exc:  # noqa: BLE001 - record exact failure
            fe.write(("Exception: %r\n" % exc).encode())
            code = 126
    ended = now_iso()
    record = {
        "name": name,
        "wrapperArgv": [sys.executable, "-X", "utf8", "-B", sys.argv[0], name, "--", *argv],
        "argv": argv,
        "cwd": os.getcwd(),
        "startedAt": started,
        "finishedAt": ended,
        "durationSeconds": round(time.time() - t0, 3),
        "exit": code,
        "stdoutLog": str(out_log),
        "stderrLog": str(err_log),
        "temp": {k: os.environ.get(k) for k in ("TEMP", "TMP", "TMPDIR")},
        "pythonExecutable": sys.executable,
        "pythonVersion": sys.version,
    }
    with open(TASKROOT / "OPERATIONS.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps({"name": name, "exit": code, "durationSeconds": record["durationSeconds"],
                      "stdoutLog": str(out_log), "stderrLog": str(err_log)}, ensure_ascii=False))
    if code != 0:
        try:
            tail = out_log.read_text(encoding="utf-8", errors="replace").splitlines()[-40:]
            err = err_log.read_text(encoding="utf-8", errors="replace").splitlines()[-40:]
        except Exception:
            tail, err = [], []
        print("--- stdout tail ---")
        print("\n".join(tail))
        print("--- stderr tail ---")
        print("\n".join(err))
    return code

if __name__ == "__main__":
    sys.exit(main())
