#!/usr/bin/env python
"""DS2 R4 operation runner.

Runs ONE program with an argv list (no shell interpretation), records the
invocation into OPERATIONS.jsonl and stores raw stdout/stderr under logs/.

Invoke through the DS2 entry so the child inherits the D-drive temp env:

    Run-DS2.cmd python -X utf8 -B <task-root>\\run-op.py --spec <spec.json>

Spec JSON:
{
  "step": "P0",
  "label": "final16-verify",
  "cwd": "D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9",
  "timeout_sec": 600,
  "argv": ["python", "-X", "utf8", "-B", "verify-final16.py"]
}
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.join(ROOT, "OPERATIONS.jsonl")
LOGS = os.path.join(ROOT, "logs")


def slug(text):
    keep = []
    for ch in text:
        keep.append(ch if (ch.isalnum() or ch in "-_") else "-")
    out = "".join(keep).strip("-") or "op"
    while "--" in out:
        out = out.replace("--", "-")
    return out[:60]


def next_seq():
    try:
        with open(OPS, "r", encoding="utf-8") as f:
            return sum(1 for line in f if line.strip()) + 1
    except FileNotFoundError:
        return 1


def clip(text, limit=6000):
    if len(text) <= limit:
        return text
    half = limit // 2
    return text[:half] + "\n...[clipped %d chars]...\n" % (len(text) - limit) + text[-half:]


def main():
    args = sys.argv[1:]
    spec_path = None
    for i, a in enumerate(args):
        if a == "--spec" and i + 1 < len(args):
            spec_path = args[i + 1]
    if not spec_path:
        sys.exit("usage: run-op.py --spec <json>")
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)
    step = str(spec.get("step", "P0"))
    label = str(spec.get("label", ""))
    argv = spec["argv"]
    if not isinstance(argv, list) or not argv:
        sys.exit("spec.argv must be a non-empty list")
    cwd = spec.get("cwd") or ROOT
    timeout = spec.get("timeout_sec")
    os.makedirs(LOGS, exist_ok=True)
    seq = next_seq()
    name = "%04d-%s-%s" % (seq, slug(step + "-" + label), slug(os.path.basename(str(argv[0]))))
    out_p = os.path.join(LOGS, name + ".stdout.txt")
    err_p = os.path.join(LOGS, name + ".stderr.txt")
    env = os.environ.copy()
    for key, value in (spec.get("env") or {}).items():
        env[str(key)] = str(value)
    started = datetime.now().astimezone()
    t0 = time.monotonic()
    status = "ok"
    rc = 0
    with open(out_p, "wb") as fo, open(err_p, "wb") as fe:
        try:
            cp = subprocess.run(
                argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe,
                timeout=timeout, env=env,
            )
            rc = cp.returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
            rc = "TIMEOUT"
        except FileNotFoundError as exc:
            status = "not-found"
            rc = "NOT-FOUND"
            fe.write(("FileNotFoundError: %s\n" % exc).encode("utf-8", "replace"))
    duration = time.monotonic() - t0
    finished = datetime.now().astimezone()
    env_snapshot = {
        k: env.get(k)
        for k in ("TEMP", "TMP", "TMPDIR", "PI_ANDROID_TEMP_ROOT", "PI_ANDROID_WORKSPACE_ROOT")
    }
    record = {
        "ts_start": started.isoformat(),
        "ts_end": finished.isoformat(),
        "step": step,
        "label": label,
        "argv": argv,
        "cwd": cwd,
        "env": env_snapshot,
        "exit_code": rc,
        "status": status,
        "duration_sec": round(duration, 3),
        "stdout_path": os.path.relpath(out_p, ROOT),
        "stderr_path": os.path.relpath(err_p, ROOT),
        "spec": os.path.basename(spec_path),
        "host": os.environ.get("COMPUTERNAME"),
        "user": os.environ.get("USERNAME"),
    }
    with open(OPS, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def read(p):
        try:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except OSError:
            return ""

    stdout = read(out_p)
    stderr = read(err_p)
    print("OP seq=%d step=%s label=%s exit=%s status=%s duration=%.2fs"
          % (seq, step, label, rc, status, duration))
    print("STDOUT[%s]" % os.path.relpath(out_p, ROOT))
    print(clip(stdout))
    print("STDERR[%s]" % os.path.relpath(err_p, ROOT))
    print(clip(stderr))
    if isinstance(rc, int):
        sys.exit(rc)
    sys.exit(1 if status == "not-found" else 2)


if __name__ == "__main__":
    main()
