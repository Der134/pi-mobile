import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775\work")
from vm import VM, adb

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = os.environ.get("PD_SERIAL", "02888C1205441540")
PKG = os.environ.get("PD_PKG", "com.pipocket.pipoc.leadrecheck.debug")
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775") / "evidence"
TAG = sys.argv[1] if len(sys.argv) > 1 else "prep"
ITERS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
DELAY = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
LOG = EVID / (TAG + "-" + time.strftime("%H%M%S") + ".jsonl")

def emit(rec):
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    keys = ("ev","iter","dt","status","cleanupError","prep","spawns","orphans","note")
    print(json.dumps({k: rec.get(k) for k in keys if k in rec}, ensure_ascii=False), flush=True)

def run(args, timeout=120):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

def shell(cmd, timeout=60):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def invoke(vm, sel):
    return vm.rpc("invoke", {"isolateId": vm.isolate, "targetId": vm.service, "selector": sel, "argumentIds": []})

def snap(vm, t0=None):
    s = vm.vm_state()
    return {"status": s["status"], "cleanupError": s["cleanupError"],
            "prep": s.get("_preparations"), "spawns": s.get("_spawns"), "orphans": s.get("_orphans"),
            "hasCurrent": s["current"] is not None,
            "dt": round(time.monotonic()-t0, 3) if t0 else None}

def settle(vm, timeout=45):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        s = vm.vm_state()
        if s["current"] is None and s["cleanupError"] == "null": return s
        time.sleep(0.4)
    return vm.vm_state()

def main():
    emit({"ev": "start", "iters": ITERS, "delay": DELAY, "log": str(LOG)})
    vm = VM()
    s = settle(vm, 30)
    for i in range(1, ITERS + 1):
        # ensure clean
        s = snap(vm)
        if s["hasCurrent"] or s["cleanupError"] != "null":
            try: invoke(vm, "forceReset")
            except Exception as e: emit({"ev": "force_reset_error", "error": str(e)})
            settle(vm, 60)
        emit({"ev": "iter_begin", "iter": i})
        invoke(vm, "start")
        time.sleep(DELAY)
        t0 = time.monotonic()
        try: invoke(vm, "stop")
        except Exception as e: emit({"ev": "stop_error", "error": str(e)})
        prep_zero_at = None
        samples = []
        for k in range(100):
            time.sleep(0.2)
            st = snap(vm, t0)
            samples.append(st)
            if st["prep"] == 0 and prep_zero_at is None:
                prep_zero_at = st["dt"]
            if st["cleanupError"] != "null" and st["prep"] == 0 and st["dt"] > 1.0:
                break
            if st["hasCurrent"] is False and st["status"] == "stopped" and st["dt"] > 0.8:
                break
        last = samples[-1] if samples else {}
        emit({"ev": "iter_state", "iter": i, "final": last, "prepZeroAt": prep_zero_at, "samples": len(samples)})
        # if stuck, wait longer without reset to observe whether anything clears it
        if last.get("cleanupError") not in (None, "null"):
            for k in range(50):
                time.sleep(0.5)
                st = snap(vm, t0)
                if st["cleanupError"] in (None, "null") or st["status"] == "stopped":
                    emit({"ev": "auto_cleared", "iter": i, "at": st["dt"], "state": st})
                    break
            else:
                emit({"ev": "still_stuck", "iter": i, "state": snap(vm, t0)})
            try: invoke(vm, "forceReset")
            except Exception as e: emit({"ev": "force_reset_error", "error": str(e)})
            s2 = settle(vm, 60)
            emit({"ev": "after_reset", "iter": i, "status": s2["status"], "cleanupError": s2["cleanupError"], "hasCurrent": s2["current"] is not None})
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ev": "iter_samples", "iter": i, "samples": samples}, ensure_ascii=False) + "\n")
    emit({"ev": "done", "log": str(LOG)})
    vm.ws.close()

main()
