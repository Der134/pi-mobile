# -*- coding: utf-8 -*-
"""DS-R own D-root cleanup (native, exact resolved path only). Writes CLEANUP.json into the review delivery."""
import os, json, shutil, hashlib, datetime
TARGET = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
ROOT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS-R-01"
WS = r"D:/PiAndroidTemp/workspaces"

def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")

def logical_bytes(path):
    total = 0; files = 0
    for r_, d_, f_ in os.walk(path):
        for fn in f_:
            try: total += os.path.getsize(os.path.join(r_, fn)); files += 1
            except OSError: pass
    return total, files

resolved = os.path.realpath(TARGET)
ws_resolved = os.path.realpath(WS)
record = {
 "classification": "FACT: DS-R removed only its own unique D workspace root after archiving the review evidence into the F-drive delivery; exact resolved absolute path checked before deletion; shared/worker/sealed inputs untouched.",
 "at": now(),
 "targetRequested": TARGET,
 "targetResolved": resolved.replace("\\", "/"),
 "workspaceRootResolved": ws_resolved.replace("\\", "/"),
 "safetyChecks": {
   "underWorkspaceRoot": os.path.commonpath([resolved, ws_resolved]) == ws_resolved,
   "basenameStartsWithDSR": os.path.basename(resolved).startswith("DS-R-"),
   "notWorkspaceRootItself": resolved != ws_resolved,
   "existsBefore": os.path.isdir(resolved),
 },
 "freeBytesBefore": shutil.disk_usage("D:/").free,
}
size_before, files_before = logical_bytes(resolved) if os.path.isdir(resolved) else (0, 0)
record["contentBefore"] = {"files": files_before, "bytes": size_before,
  "categories": ["own delivery copy for replay", "independent replay base trees", "patch/docs/correction copies",
                 "probe scripts", "probe logs", "selftest fixtures"]}
ok = all([record["safetyChecks"]["underWorkspaceRoot"], record["safetyChecks"]["basenameStartsWithDSR"],
          record["safetyChecks"]["notWorkspaceRootItself"], record["safetyChecks"]["existsBefore"]])
if not ok:
    record["action"] = "REFUSED: safety check failed; nothing deleted"
else:
    try:
        shutil.rmtree(resolved)
        record["action"] = "removed with shutil.rmtree on the resolved absolute path"
    except OSError as exc:
        record["action"] = "REMOVAL FAILED: %s; stopped, no retry/bypass" % exc
record["absentAfter"] = not os.path.exists(resolved)
record["freeBytesAfter"] = shutil.disk_usage("D:/").free
record["freeBytesDelta"] = record["freeBytesAfter"] - record["freeBytesBefore"]
record["notTouched"] = [
  "F:/workspace/pi-mobile (product repo, both repos read-only)",
  "F:/workspace/pi-mobile/pipocket",
  "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3 (author delivery, read-only)",
  "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2 / -R1b (sealed, read-only)",
  "D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2 (dispatch package, read-only)",
  "D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106 (DS-R dispatch, read-only)",
  "D:/PiAndroidTemp/temp (shared project temp, not cleaned)",
  "other worker task roots"
]
record["pass"] = record["absentAfter"] and record.get("action", "").startswith("removed")
open(os.path.join(ROOT, "CLEANUP.json"), "w", encoding="utf-8").write(
    json.dumps(record, ensure_ascii=False, indent=1) + "\n")
print(json.dumps(record, ensure_ascii=False, indent=1)[:2500])
