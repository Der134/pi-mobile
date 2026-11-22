import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775\work")
from vm import VM, adb

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = os.environ.get("PD_SERIAL", "02888C1205441540")
PKG = os.environ.get("PD_PKG", "com.pipocket.pipoc.leadrecheck.debug")
PROJ = "/data/user/0/%s/files/r9probe" % PKG
EV = PROJ + "/device-events.jsonl"
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775") / "evidence"
TAG = sys.argv[1] if len(sys.argv) > 1 else "stab"
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 6
WAIT_MATRIX = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
LOG = EVID / (TAG + "-" + time.strftime("%H%M%S") + ".jsonl")

def emit(rec):
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    keys = ("ev","round","ok","stopMs","error","toolsDelta","lsp","remaining","fgs","why")
    print(json.dumps({k: rec.get(k) for k in keys if k in rec}, ensure_ascii=False), flush=True)

def run(args, timeout=180):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

def shell(cmd, timeout=120):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def readas(path):
    return run(["exec-out", "run-as", PKG, "cat", path], timeout=120).stdout.decode("utf-8", "replace")

def tools_count():
    return readas(EV).count('"toolName"')

def uidnum():
    return shell("run-as %s id" % PKG).split("uid=")[1].split("(")[0].strip()

def proc_rows():
    out = shell("ps -A -o USER,PID,PPID,NAME")
    u = "u0_a" + uidnum()[-3:]
    return [l.split() for l in out.splitlines() if len(l.split()) >= 4 and l.split()[0] == u]

def descendants_of(pid):
    rows = proc_rows()
    by_parent = {}
    for r in rows:
        by_parent.setdefault(r[2], []).append(r)
    out = []
    stack = [str(pid)]
    seen = set()
    while stack:
        p = stack.pop()
        for r in by_parent.get(p, []):
            if r[1] in seen: continue
            seen.add(r[1]); out.append(r); stack.append(r[1])
    return out

def engine_left():
    return [r for r in proc_rows() if r[3] in ("pi", "libnode.so", "ast-grep", "bash") or r[3].startswith("ndk_translation")]

def fgs():
    out = shell("dumpsys activity services %s" % PKG)
    return {"ServiceRecord": "ServiceRecord" in out, "EngineForegroundService": "EngineForegroundService" in out}

def invoke(vm, sel):
    return vm.rpc("invoke", {"isolateId": vm.isolate, "targetId": vm.service, "selector": sel, "argumentIds": []})

def ensure_app():
    p = shell("pidof %s" % PKG).strip()
    if p: return p
    shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
    for _ in range(90):
        time.sleep(1)
        p = shell("pidof %s" % PKG).strip()
        if p: return p
    raise RuntimeError("app did not start")

def settle_stopped(vm, timeout=45):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        s = vm.vm_state()
        if s["current"] is None and s["cleanupError"] == "null":
            return s
        time.sleep(0.4)
    return vm.vm_state()

def wait_running(vm, timeout=240):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        s = vm.vm_state()
        if s["current"] is not None and s["status"] == "running":
            return s
        time.sleep(0.3)
    return vm.vm_state()

def recover(vm):
    s = vm.vm_state()
    if s["current"] is not None:
        try: invoke(vm, "stop")
        except Exception as e: emit({"ev": "stop_invoke_error", "error": str(e)})
        s = settle_stopped(vm, 30)
    if s["cleanupError"] != "null" or s["status"] == "stopping":
        try: invoke(vm, "forceReset")
        except Exception as e: emit({"ev": "force_reset_error", "error": str(e)})
        s = settle_stopped(vm, 60)
    return s

def main():
    emit({"ev": "start", "serial": SER, "pkg": PKG, "rounds": ROUNDS, "log": str(LOG)})
    app_pid = ensure_app()
    vm = VM(); app_pid = vm.pid
    emit({"ev": "app", "pid": app_pid})
    s = recover(vm)
    emit({"ev": "baseline_state", "status": s["status"], "cleanupError": s["cleanupError"]})
    results = []
    for i in range(1, ROUNDS + 1):
        s = recover(vm)
        if s["current"] is not None or s["cleanupError"] != "null":
            emit({"ev": "round_abort", "round": i, "why": "not clean before start", "status": s["status"], "cleanupError": s["cleanupError"]})
            results.append(False); continue
        tools0 = tools_count()
        emit({"ev": "round_begin", "round": i, "tools0": tools0})
        invoke(vm, "start")
        emit({"ev": "start_invoked", "round": i})
        s = wait_running(vm)
        emit({"ev": "running_seen", "round": i, "status": s["status"], "hasCurrent": s["current"] is not None})
        if s["current"] is None:
            emit({"ev": "round_fail", "round": i, "why": "engine did not start", "status": s["status"], "cleanupError": s["cleanupError"]})
            results.append(False); continue
        t0 = time.monotonic()
        matrix = {"tools": 0, "lsp": False}
        lastlog = 0.0
        while time.monotonic() - t0 < WAIT_MATRIX:
            ch = descendants_of(app_pid)
            n = [c[3] for c in ch]
            td = tools_count() - tools0
            matrix = {"tools": td, "lsp": any(x in ("libnode.so", "ast-grep") for x in n)}
            if time.monotonic() - lastlog > 10:
                emit({"ev": "matrix_wait", "round": i, "elapsed": round(time.monotonic()-t0,1), "toolsDelta": td, "children": n[:6]})
                lastlog = time.monotonic()
            if td >= 3 and matrix["lsp"]:
                break
            time.sleep(1.0)
        pre = vm.vm_state()
        ch = descendants_of(app_pid)
        names = [c[3] for c in ch]
        emit({"ev": "pre_stop", "round": i, "toolsDelta": matrix["tools"], "children": names,
              "fgs": fgs(), "status": pre["status"], "cleanupError": pre["cleanupError"]})
        t0 = time.monotonic()
        invoke(vm, "stop")
        samples = []; final = None; fail = False
        while time.monotonic() - t0 < 40:
            st = vm.vm_state(); st["dt"] = round(time.monotonic() - t0, 3)
            samples.append(st)
            if st["cleanupError"] != "null": final = st; fail = True; break
            if st["current"] is None and st["status"] == "stopped" and st["dt"] > 0.6: final = st; break
            if st["dt"] > 20 and st["status"] == "stopping": final = st; fail = True; break
            time.sleep(0.15)
        time.sleep(0.4)
        left = engine_left()
        after = fgs()
        ok = (not fail) and final is not None and final.get("cleanupError") == "null" and not left and not after["ServiceRecord"]
        rec = {"ev": "round_result", "round": i, "ok": ok, "failed": fail,
               "stopMs": round(samples[-1]["dt"] if samples else -1, 3),
               "error": (final or {}).get("cleanupError"),
               "status": (final or {}).get("status"),
               "remaining": left[:8], "fgs": after,
               "childrenBefore": names, "toolsDelta": matrix["tools"], "samples": len(samples)}
        emit(rec)
        if not ok:
            p = run(["exec-out", "screencap", "-p"])
            (EVID / (TAG + "-fail-%d.png" % i)).write_bytes(p.stdout)
            (EVID / (TAG + "-fail-%d-samples.json" % i)).write_text(json.dumps(samples, ensure_ascii=False, indent=1), encoding="utf-8")
            (EVID / (TAG + "-fail-%d-logcat.txt" % i)).write_text(run(["logcat", "-d", "--pid", str(app_pid)], timeout=240).stdout.decode("utf-8", "replace"), encoding="utf-8")
            recover(vm)
        results.append(ok)
        time.sleep(0.5)
    emit({"ev": "done", "results": results, "okCount": sum(1 for r in results if r), "total": len(results), "log": str(LOG)})
    vm.ws.close()

main()
