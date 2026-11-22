#!/usr/bin/env python
"""Delete the DS5 unique task root using a native Windows recursive delete after strict path
assertions, then write CLEANUP.json into the delivery directory and append an operation record.

Runs AFTER the durable delivery archive exists. Refuses if the path is not the exact unique root.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS5-after-lead16")
TASKROOT = Path(r"D:\PiAndroidTemp\workspaces\DS5-2c1ac9e16e347716")
EXPECTED_PARENT = Path(r"D:\PiAndroidTemp\workspaces")

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat()

def count_tree(root):
    files = dirs = total = 0
    for p in root.rglob("*"):
        if p.is_file():
            files += 1
            total += p.stat().st_size
        elif p.is_dir():
            dirs += 1
    return files, dirs, total

def main():
    assert TASKROOT.is_dir(), TASKROOT
    assert TASKROOT.parent == EXPECTED_PARENT, TASKROOT.parent
    assert TASKROOT.name.startswith("DS5-"), TASKROOT.name
    assert DELIVERY.is_dir(), DELIVERY
    files, dirs, total = count_tree(TASKROOT)
    pre = {"path": str(TASKROOT), "files": files, "dirs": dirs, "bytes": total,
           "pathAssertions": {"parentIsWorkspaceRoot": True, "namePrefixDS5": True}}
    t0 = time.time()
    # native Windows recursive delete (cmd rd) - no shell globbing on the path
    proc = subprocess.run(["cmd.exe", "/d", "/s", "/c", "rd", "/s", "/q", str(TASKROOT)], capture_output=True, text=True)
    absent = not TASKROOT.exists()
    record = {
        "classification": "FACT",
        "generatedAt": now_iso(),
        "method": "cmd.exe /d /s /c rd /s /q <unique task root>",
        "argv": ["cmd.exe", "/d", "/s", "/c", "rd", "/s", "/q", str(TASKROOT)],
        "pre": pre,
        "exit": proc.returncode,
        "durationSeconds": round(time.time() - t0, 3),
        "stdout": proc.stdout[-2000:],
        "stderr": proc.stderr[-2000:],
        "postAbsent": absent,
        "reReads": {"pathExists": TASKROOT.exists(), "parentExists": EXPECTED_PARENT.is_dir()},
        "doctrine": "AGENTS 5.8: only own unique task root; no prefix-wide deletion; shared temp untouched; no bypass of refused deletions (none refused here)",
        "verdict": "PASS" if absent else "FAIL",
    }
    (DELIVERY / "CLEANUP.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(DELIVERY / "OPERATIONS.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"name": "cleanup-task-root", "argv": record["argv"], "cwd": os.getcwd(),
                             "startedAt": now_iso(), "finishedAt": now_iso(),
                             "exit": proc.returncode, "stdoutLog": "CLEANUP.json", "stderrLog": "CLEANUP.json",
                             "temp": {k: os.environ.get(k) for k in ("TEMP", "TMP", "TMPDIR")}},
                            ensure_ascii=False) + "\n")
    print(json.dumps({"verdict": record["verdict"], "pre": pre, "exit": proc.returncode,
                      "postAbsent": absent, "durationSeconds": record["durationSeconds"]}, ensure_ascii=False, indent=2))
    return 0 if absent else 1

if __name__ == "__main__":
    raise SystemExit(main())
