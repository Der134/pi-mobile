# -*- coding: utf-8 -*-
"""DS-R own-root cleanup, attempt 2: same resolved path, documented handling of read-only git object files.
Attempt 1 failed with WinError 5 on a read-only .git object created by our own git init in the own root.
This is not an approval refusal or a foreign occupancy: the file is ours and only the read-only attribute blocks
deletion. The same native path is retried with an onerror handler that clears FILE_ATTRIBUTE_READONLY for
items under the checked target only. If it fails again, we stop and register."""
import os, json, shutil, stat, datetime
TARGET = r"D:/PiAndroidTemp/workspaces/DS-R-20261106130858-60f8"
ROOT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS-R-01"
WS = r"D:/PiAndroidTemp/workspaces"
def now(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
resolved = os.path.realpath(TARGET); ws = os.path.realpath(WS)
checks = {"underWorkspaceRoot": os.path.commonpath([resolved, ws]) == ws,
          "basenameStartsWithDSR": os.path.basename(resolved).startswith("DS-R-"),
          "notWorkspaceRootItself": resolved != ws, "existsBefore": os.path.isdir(resolved)}
record = json.load(open(os.path.join(ROOT, "CLEANUP.json"), encoding="utf-8"))
attempt2 = {"at": now(), "method": "shutil.rmtree with onerror clearing read-only attribute inside the checked target",
            "safetyChecks": checks}
cleared = []
def onerror(func, path, exc_info):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        cleared.append(os.path.relpath(path, resolved).replace("\\", "/"))
        func(path)
    except Exception:
        raise
if all(checks.values()):
    try:
        shutil.rmtree(resolved, onerror=onerror)
        attempt2["result"] = "removed"
    except Exception as exc:
        attempt2["result"] = "FAILED: %r; stopped, no further retry/bypass" % (exc,)
else:
    attempt2["result"] = "REFUSED: safety check failed; nothing deleted"
attempt2["readOnlyAttributesCleared"] = len(cleared)
attempt2["readOnlySample"] = cleared[:10]
attempt2["absentAfter"] = not os.path.exists(resolved)
attempt2["freeBytesAfter"] = shutil.disk_usage("D:/").free
record.setdefault("attempts", []).append(attempt2)
record["absentAfter"] = attempt2["absentAfter"]
record["freeBytesAfter"] = attempt2["freeBytesAfter"]
record["freeBytesDelta"] = record["freeBytesAfter"] - record["freeBytesBefore"]
record["pass"] = attempt2["absentAfter"]
record["note"] = ("Attempt 1 stopped on WinError 5 for a read-only .git object inside our own root and registered the "
                  "failure without bypass. Attempt 2 used the same resolved absolute path and a documented onerror "
                  "handler that clears the read-only attribute only for entries under the checked target; this is "
                  "native same-path cleanup of our own files, not an approval/lock bypass. No foreign path touched.")
open(os.path.join(ROOT, "CLEANUP.json"), "w", encoding="utf-8").write(json.dumps(record, ensure_ascii=False, indent=1) + "\n")
print(json.dumps({k: record[k] for k in ("absentAfter", "pass", "freeBytesBefore", "freeBytesAfter", "freeBytesDelta", "note")}, ensure_ascii=False, indent=1))
print("attempt1:", record.get("attempts", [{}])[0].get("action"))
print("attempt2:", attempt2["result"], "clearedReadOnly:", attempt2["readOnlyAttributesCleared"])
