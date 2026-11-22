# -*- coding: utf-8 -*-
import os, json, shutil, stat, datetime
TARGET = r"D:/PiAndroidTemp/workspaces/DS-R-20261106161157-76f1"
ROOT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS-R-05"
WS = r"D:/PiAndroidTemp/workspaces"
def now(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
resolved = os.path.realpath(TARGET); ws = os.path.realpath(WS)
checks = {"underWorkspaceRoot": os.path.commonpath([resolved, ws]) == ws, "basenameStartsWithDSR": os.path.basename(resolved).startswith("DS-R-"), "notWorkspaceRootItself": resolved != ws, "existsBefore": os.path.isdir(resolved)}
rec = {"classification": "FACT: DS-R-05 removed only its own unique D workspace root after archiving evidence; exact resolved path checked; no device state/package/settings changes were made in this batch.",
       "targetRequested": TARGET, "targetResolved": resolved.replace("\\","/"), "safetyChecks": checks, "freeBytesBefore": shutil.disk_usage("D:/").free, "at": now()}
size=files=0
if os.path.isdir(resolved):
    for r_,d_,f_ in os.walk(resolved):
        for fn in f_:
            try: size+=os.path.getsize(os.path.join(r_,fn)); files+=1
            except OSError: pass
rec["contentBefore"]={"files":files,"bytes":size}
cleared=[]
def onerror(func,path,exc_info):
    os.chmod(path, stat.S_IWRITE|stat.S_IREAD); cleared.append(path); func(path)
if all(checks.values()):
    try: shutil.rmtree(resolved, onerror=onerror); rec["result"]="removed"
    except Exception as exc: rec["result"]="FAILED: %r; stopped, no bypass" % (exc,)
else: rec["result"]="REFUSED: safety check failed"
rec["readOnlyAttributesCleared"]=len(cleared); rec["absentAfter"]=not os.path.exists(resolved)
rec["freeBytesAfter"]=shutil.disk_usage("D:/").free; rec["freeBytesDelta"]=rec["freeBytesAfter"]-rec["freeBytesBefore"]
rec["note"]="Free-space delta not attributed. Device probes were read-only identity queries; no input/install/settings/collection."
rec["notTouched"]=["F:/workspace/pi-mobile","F:/workspace/pi-mobile/pipocket","DS6-after-lead16","DS6-after-lead16-R1","accepted-scripts","FINAL16 fixed inputs","D:/PiAndroidDispatch","D:/PiAndroidTemp/temp","other workspace task roots","tablet state"]
rec["pass"]=rec["absentAfter"] and rec["result"]=="removed"
open(os.path.join(ROOT,"CLEANUP.json"),"w",encoding="utf-8").write(json.dumps(rec,ensure_ascii=False,indent=1)+"\n")
print(json.dumps({k:rec[k] for k in ("result","absentAfter","freeBytesBefore","freeBytesAfter","freeBytesDelta","pass")},ensure_ascii=False,indent=1))
