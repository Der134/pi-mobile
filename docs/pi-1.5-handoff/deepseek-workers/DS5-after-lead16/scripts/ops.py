"""Shared operation recorder for DS5 task scripts.

Every nested subprocess is logged with full argv/cwd/times/exit and raw stdout/stderr files,
and appended to <taskroot>/OPERATIONS.jsonl so the delivery is auditable.
"""
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

TASKROOT = Path(__file__).resolve().parent.parent
LOGDIR = TASKROOT / "evidence" / "logs"

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()

def run_op(name, argv, cwd=None, extra=None, timeout=None):
    LOGDIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    safe = "".join(c if (c.isalnum() or c in "-_") else "_" for c in name)[:80]
    out_log = LOGDIR / f"{stamp}-{safe}.stdout.txt"
    err_log = LOGDIR / f"{stamp}-{safe}.stderr.txt"
    started = now_iso()
    t0 = time.time()
    with open(out_log, "wb") as fo, open(err_log, "wb") as fe:
        try:
            proc = subprocess.run(argv, cwd=cwd, stdout=fo, stderr=fe, timeout=timeout)
            code = proc.returncode
        except FileNotFoundError as exc:
            fe.write(("FileNotFoundError: %s\n" % exc).encode())
            code = 127
        except subprocess.TimeoutExpired as exc:
            fe.write(("TimeoutExpired: %r\n" % exc).encode())
            code = 124
        except Exception as exc:  # noqa: BLE001
            fe.write(("Exception: %r\n" % exc).encode())
            code = 126
    ended = now_iso()
    record = {
        "name": name,
        "argv": argv,
        "cwd": cwd or os.getcwd(),
        "startedAt": started,
        "finishedAt": ended,
        "durationSeconds": round(time.time() - t0, 3),
        "exit": code,
        "stdoutLog": str(out_log),
        "stderrLog": str(err_log),
        "temp": {k: os.environ.get(k) for k in ("TEMP", "TMP", "TMPDIR")},
        "pythonExecutable": __import__("sys").executable,
        **(extra or {}),
    }
    with open(TASKROOT / "OPERATIONS.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record

def read_tail(path, lines=40):
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
        return "\n".join(text[-lines:])
    except Exception:
        return ""
