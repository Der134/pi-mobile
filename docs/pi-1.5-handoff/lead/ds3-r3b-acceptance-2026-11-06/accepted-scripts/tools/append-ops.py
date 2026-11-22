import json, os
from pathlib import Path
DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1")
entries = [
 {"at": "2026-11-05T19:24:46+08:00", "name": "leader-probe-replay", "cwd": r"C:\Users\12648\AppData\Local\Temp\pipocket-ds3r1-leader-probe-t4hc4y7b",
  "argv": ["python", "-B", "leader_probes_replay.py"], "exit": 0, "seconds": None,
  "note": "exact old scripts replayed with the leader's no-device probe; outputs in checks/LEADER-PROBES-REPLAY.json; zero device actions",
  "stdoutLog": None, "stderrLog": None},
 {"at": "2026-11-05T19:39:00+08:00", "name": "old-delivery-verification", "cwd": str(DELIV),
  "argv": ["python", "-B", "tools/verify-old-delivery.py"], "exit": 0, "seconds": None,
  "note": "read-only re-hash of the old delivery; only known stale self-check row; outputs checks/OLD-DELIVERY-VERIFICATION.json + EXPLAIN-SHA256-VERIFY-MISMATCH.json",
  "stdoutLog": None, "stderrLog": None},
 {"at": "2026-11-05T19:40:40+08:00", "name": "fixture-copy", "cwd": str(DELIV),
  "argv": ["python", "-B", "tools/copy-fixtures.py"], "exit": 0, "seconds": None,
  "note": "byte copies of archived real AndroidCLI dumps; manifest in fixtures/FIXTURES.json",
  "stdoutLog": None, "stderrLog": None},
 {"at": "2026-11-05T19:55:22+08:00", "name": "cleanup-temp", "cwd": str(DELIV),
  "argv": ["python", "-B", "tools/cleanup-temp.py", "<three own roots>"], "exit": 0, "seconds": None,
  "note": "three own TEMP roots verified under %TEMP% and deleted; reread absence in CLEANUP.json",
  "stdoutLog": None, "stderrLog": None},
 {"at": "2026-11-05T19:42:21+08:00", "name": "logic-suite-detached", "cwd": r"C:\Users\12648\AppData\Local\Temp\pipocket-ds3r1-src-20261105-194056\src\app",
  "argv": ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", r"<src>\tools\run-logic-tests.ps1"],
  "exit": 0, "seconds": None,
  "note": "detached with redirected stdio; exit 0 inferred from the runner script's own summary branch (63/63 全部通过); duration ~700 s; log checks/logs/logic.stdout.log",
  "stdoutLog": "checks/logs/logic.stdout.log", "stderrLog": "checks/logs/logic.stderr.log"},
]
with open(DELIV / "OPERATIONS.jsonl", "a", encoding="utf-8", newline="\n") as f:
    for e in entries:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
print(json.dumps({"appended": len(entries), "opsTotal": sum(1 for _ in open(DELIV / "OPERATIONS.jsonl", encoding="utf-8"))}))
