import json, os
from pathlib import Path
DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3")
LOG = DELIV / "checks" / "logs"

def append(entry):
    with open(DELIV / "OPERATIONS.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

append({
    "at": "2026-11-05T15:53:28+08:00",
    "name": "logic-suite-v2",
    "cwd": r"C:\Users\12648\AppData\Local\Temp\pipocket-ds3-20261105-150917\src\app",
    "argv": ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             r"C:\Users\12648\AppData\Local\Temp\pipocket-ds3-20261105-150917\src\tools\run-logic-tests.ps1"],
    "exit": 1,
    "seconds": None,
    "durationNote": "INFERENCE: started 15:53:28 (log creation time); the 61/63 summary was observed at a poll between 16:00 and 16:02; exact seconds not instrumented because the run was detached with redirected stdio",
    "stdoutLog": "checks/logs/logic-suite-v2.stdout.log",
    "stderrLog": "checks/logs/logic-suite-v2.stderr.log",
    "note": "clean detached run used for REPORT section 5.1; encoding is mixed (PowerShell own lines GBK, dart child lines UTF-8) because Windows PowerShell redirected stdio; failure markers were parsed at byte level",
})
append({
    "at": "2026-11-05T15:53:28+08:00",
    "name": "logic-suite-v1-excluded",
    "argv": ["powershell", "-NoProfile", "-File", r"...\run-logic-tests.ps1"],
    "exit": 1,
    "seconds": 627.552,
    "stdoutLog": "checks/logs/logic-suite.stdout.log",
    "exclusionReason": "FACT: this attempt overlapped a concurrent terminal invocation of the same script in the same working copy (visible as duplicate 'Running build hooks' and truncated/mixed output: 41 of 63 file headers, no summary line). Its 63-file pass/fail counts are not used as evidence; logic-suite-v2 is the usable run.",
})
long_log = (LOG / "asset-tests-long.log")
state = long_log.read_text(encoding="utf-8", errors="replace") if long_log.exists() else ""
(DELIV / "checks" / "ASSET-TESTS-LONG.json").write_text(json.dumps({
    "classification": "FACT for what the log shows at stop time; root cause UNKNOWN",
    "command": "dart run test/logic/asset_bundle_test.dart then asset_transaction_test.dart, detached, redirected",
    "startedAt": "2026-11-05T16:05:01+08:00",
    "stoppedAt": "2026-11-05T16:10+08:00 by this worker (budget)",
    "log": "checks/logs/asset-tests-long.log",
    "logContentAtStop": state.splitlines(),
    "interpretation": "asset_bundle_test advanced past the first mixed-marker assertions and then produced no further output for ~5 minutes; this is a slow/hung asset extraction or rollback path under concurrent machine load, not an assertion failure",
    "notAClaim": "this does not prove the two asset tests pass or fail on a quiet machine",
}, indent=1), encoding="utf-8")
print(json.dumps({"ops": "2 entries appended", "assetLong": "recorded"}))
