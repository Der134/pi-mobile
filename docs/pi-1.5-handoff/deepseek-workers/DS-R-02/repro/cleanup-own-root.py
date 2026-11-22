# -*- coding: utf-8 -*-
import os, json, shutil, stat, datetime
TARGET = r"D:/PiAndroidTemp/workspaces/DS-R-20261106135656-aa32"
ROOT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS-R-02"
WS = r"D:/PiAndroidTemp/workspaces"
def now(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
resolved = os.path.realpath(TARGET); ws = os.path.realpath(WS)
checks = {"underWorkspaceRoot": os.path.commonpath([resolved, ws]) == ws,
          "basenameStartsWithDSR": os.path.basename(resolved).startswith("DS-R-"),
          "notWorkspaceRootItself": resolved != ws, "existsBefore": os.path.isdir(resolved)}
rec = {"classification": "FACT: DS-R-02 removed only its own unique D workspace root after archiving evidence; exact resolved path checked; shared/worker/sealed inputs untouched.",
       "targetRequested": TARGET, "targetResolved": resolved.replace("\\","/"), "safetyChecks": checks,
       "freeBytesBefore": shutil.disk_usage("D:/").free, "at": now()}
size = files = 0
if os.path.isdir(resolved):
    for r_, d_, f_ in os.walk(resolved):
        for fn in f_:
            try: size += os.path.getsize(os.path.join(r_, fn)); files += 1
            except OSError: pass
rec["contentBefore"] = {"files": files, "bytes": size}
cleared = []
def onerror(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD); cleared.append(path); func(path)
if all(checks.values()):
    try:
        shutil.rmtree(resolved, onerror=onerror)
        rec["result"] = "removed"
    except Exception as exc:
        rec["result"] = "FAILED: %r; stopped, no bypass" % (exc,)
else:
    rec["result"] = "REFUSED: safety check failed"
rec["readOnlyAttributesCleared"] = len(cleared)
rec["absentAfter"] = not os.path.exists(resolved)
rec["freeBytesAfter"] = shutil.disk_usage("D:/").free
rec["freeBytesDelta"] = rec["freeBytesAfter"] - rec["freeBytesBefore"]
rec["note"] = "Free-space delta is not attributed (concurrent writers). Own git object files can be read-only; the onerror handler clears that attribute only inside the checked target."
rec["notTouched"] = ["F:/workspace/pi-mobile", "F:/workspace/pi-mobile/pipocket", "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4", "DS1-after-lead16-R3 and other sealed deliveries", "D:/PiAndroidDispatch dispatch packages", "D:/PiAndroidTemp/temp", "F:/workspace/acl-recovery-DS1-20261106"]
rec["pass"] = rec["absentAfter"] and rec["result"] == "removed"
open(os.path.join(ROOT, "CLEANUP.json"), "w", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
print(json.dumps({k: rec[k] for k in ("result","absentAfter","freeBytesBefore","freeBytesAfter","freeBytesDelta","readOnlyAttributesCleared","pass")}, ensure_ascii=False, indent=1))
