import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775\work")
from vm import VM, adb

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = os.environ.get("PD_SERIAL", "02888C1205441540")
PKG = os.environ.get("PD_PKG", "com.pipocket.pipoc.leadrecheck.debug")
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775") / "evidence"
TAG = sys.argv[1] if len(sys.argv) > 1 else "stress"
DELAY_SPEC = sys.argv[2] if len(sys.argv) > 2 else "0,0.15,0.3,0.6"
REPEAT = int(sys.argv[3]) if len(sys.argv) > 3 else 2
LOAD_DEVICE = int(sys.argv[4]) if len(sys.argv) > 4 else 0
LOG = EVID / (TAG + "-" + time.strftime("%H%M%S") + ".jsonl")

def emit(rec):
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    keys = ("ev","iter","delay","ok","failed","stopMs","error","status","why","stuck")
    print(json.dumps({k: rec.get(k) for k in keys if k in rec}, ensure_ascii=False), flush=True)

def run(args, timeout=180):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

def shell(cmd, timeout=120):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def invoke(vm, sel):
    return vm.rpc("invoke", {"isolateId": vm.isolate, "targetId": vm.service, "selector": sel, "argumentIds": []})

def uidnum():
    return shell("run-as %s id" % PKG).split("uid=")[1].split("(")[0].strip()

def proc_rows():
    out = shell("ps -A -o USER,PID,PPID,NAME")
    u = "u0_a" + uidnum()[-3:]
    return [l.split() for l in out.splitlines() if len(l.split()) >= 4 and l.split()[0] == u]

def engine_left():
    return [r for r in proc_rows() if r[3] in ("pi", "libnode.so", "ast-grep") or r[3].startswith("ndk_translation")]

def fgs():
    out = shell("dumpsys activity services %s" % PKG)
    return {"ServiceRecord": "ServiceRecord" in out, "EngineForegroundService": "EngineForegroundService" in out}

def ensure_app():
    p = shell("pidof %s" % PKG).strip()
    if p: return p
    shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
    for _ in range(90):
        time.sleep(1)
        p = shell("pidof %s" % PKG).strip()
        if p: return p
    raise RuntimeError("app did not start")

def settle(vm, timeout=60):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        s = vm.vm_state()
        if s["current"] is None and s["cleanupError"] == "null":
            return s
        time.sleep(0.4)
    return vm.vm_state()

def recover(vm):
    s = vm.vm_state()
    if s["current"] is not None:
        try: invoke(vm, "stop")
        except Exception as e: emit({"ev": "stop_invoke_error", "error": str(e)})
        s = settle(vm, 30)
    if s["cleanupError"] != "null" or s["status"] in ("stopping", "starting"):
        try: invoke(vm, "forceReset")
        except Exception as e: emit({"ev": "force_reset_error", "error": str(e)})
        s = settle(vm, 60)
    if not (s["current"] is None and s["cleanupError"] == "null"):
        emit({"ev": "recover_incomplete", "status": s["status"], "cleanupError": s["cleanupError"]})
    return s

def start_load(n):
    if n <= 0: return []
    pids = []
    for i in range(n):
        p = subprocess.run([ADB, "-s", SER, "shell", "sh", "-c",
                            "nohup sh -c 'while :; do :; done' >/dev/null 2>&1 & echo $!"],
                           capture_output=True, timeout=60)
        pid = p.stdout.decode().strip().splitlines()[-1] if p.stdout.strip() else ""
        pids.append(pid)
    time.sleep(1)
    return pids

def stop_load(pids):
    for pid in pids:
        if pid:
            run(["shell", "kill", "-9", pid], timeout=30)

def main():
    emit({"ev": "start", "serial": SER, "delays": DELAY_SPEC, "repeat": REPEAT, "load": LOAD_DEVICE, "log": str(LOG)})
    app_pid = ensure_app()
    vm = VM(); app_pid = vm.pid
    emit({"ev": "app", "pid": app_pid})
    load_pids = start_load(LOAD_DEVICE)
    emit({"ev": "load", "pids": load_pids})
    delays = [float(x) for x in DELAY_SPEC.split(",")]
    results = []
    it = 0
    try:
        for rep in range(REPEAT):
            for delay in delays:
                it += 1
                s = recover(vm)
                if not (s["current"] is None and s["cleanupError"] == "null"):
                    emit({"ev": "iter_abort", "iter": it, "why": "not clean", "status": s["status"], "cleanupError": s["cleanupError"]})
                    results.append({"iter": it, "delay": delay, "ok": False, "why": "not clean"})
                    continue
                emit({"ev": "iter_begin", "iter": it, "delay": delay, "status": s["status"]})
                invoke(vm, "start")
                if delay > 0: time.sleep(delay)
                t0 = time.monotonic()
                try:
                    invoke(vm, "stop")
                except Exception as e:
                    emit({"ev": "stop_call_error", "iter": it, "error": str(e)})
                samples = []; final = None; fail = False
                while time.monotonic() - t0 < 60:
                    st = vm.vm_state(); st["dt"] = round(time.monotonic() - t0, 3)
                    samples.append(st)
                    if st["cleanupError"] != "null": final = st; fail = True; break
                    if st["current"] is None and st["status"] == "stopped" and st["dt"] > 0.6: final = st; break
                    if st["dt"] > 30: final = st; break
                    time.sleep(0.2)
                time.sleep(0.4)
                left = engine_left()
                after = fgs()
                stuck = bool(final) and final.get("status") == "stopping"
                ok = (not fail) and final is not None and final.get("cleanupError") == "null" and not left and not after["ServiceRecord"] and not stuck
                rec = {"ev": "iter_result", "iter": it, "delay": delay, "ok": ok, "failed": fail, "stuck": stuck,
                       "stopMs": round(samples[-1]["dt"] if samples else -1, 3),
                       "error": (final or {}).get("cleanupError"),
                       "status": (final or {}).get("status"),
                       "remaining": left[:8], "fgs": after, "samples": len(samples)}
                emit(rec)
                if not ok:
                    p = run(["exec-out", "screencap", "-p"])
                    (EVID / (TAG + "-fail-%d.png" % it)).write_bytes(p.stdout)
                    (EVID / (TAG + "-fail-%d-samples.json" % it)).write_text(json.dumps(samples, ensure_ascii=False, indent=1), encoding="utf-8")
                    (EVID / (TAG + "-fail-%d-logcat.txt" % it)).write_text(run(["logcat", "-d", "--pid", str(app_pid)], timeout=240).stdout.decode("utf-8", "replace"), encoding="utf-8")
                results.append(rec)
                recover(vm)
                time.sleep(0.5)
    finally:
        stop_load(load_pids)
    emit({"ev": "done", "total": len(results), "okCount": sum(1 for r in results if r.get("ok")), "results": [
        {"iter": r.get("iter"), "delay": r.get("delay"), "ok": r.get("ok"), "error": r.get("error")} for r in results], "log": str(LOG)})
    vm.ws.close()

main()
