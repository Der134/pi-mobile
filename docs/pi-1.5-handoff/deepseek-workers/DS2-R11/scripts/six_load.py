import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea\work")

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PLOG = FILES + "/probe-six.log"
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea") / "evidence"
TAG = sys.argv[1] if len(sys.argv) > 1 else "six-load"
WAIT = float(sys.argv[2]) if len(sys.argv) > 2 else 180.0

def run(args, timeout=180):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

def shell(cmd, timeout=120):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def readas(path):
    return run(["exec-out", "run-as", PKG, "cat", path], timeout=120).stdout.decode("utf-8", "replace")

def invoke(vm, sel):
    return vm.rpc("invoke", {"isolateId": vm.isolate, "targetId": vm.service, "selector": sel, "argumentIds": []})

def wait_running(vm, timeout):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        s = vm.vm_state()
        if s["current"] is not None and s["status"] == "running":
            return s
        time.sleep(0.5)
    return vm.vm_state()

def main():
    log = EVID / (TAG + "-" + time.strftime("%H%M%S") + ".jsonl")
    def emit(rec):
        with log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps({k: rec.get(k) for k in ("ev","status","probeBytes","lines","counts") if k in rec}, ensure_ascii=False), flush=True)

    vm = VM_full()
    s = vm.state()
    emit({"ev": "initial", "status": s["status"], "cleanupError": s["cleanupError"]})
    if s["current"] is None:
        invoke(vm, "start")
    s = wait_running(vm, WAIT)
    emit({"ev": "running", "status": s["status"], "hasCurrent": s["current"] is not None})
    # wait for probe log
    t0 = time.monotonic(); last = 0
    while time.monotonic() - t0 < 90:
        raw = readas(PLOG)
        if len(raw) > 0:
            break
        time.sleep(2)
    raw = readas(PLOG)
    (EVID / (TAG + "-probe.log")).write_text(raw, encoding="utf-8")
    emit({"ev": "probe", "probeBytes": len(raw), "lines": raw.count("\n")})
    # parse counts
    counts = {}
    for line in raw.splitlines():
        try: rec = json.loads(line)
        except Exception: continue
        if rec.get("ev") == "all_tools":
            counts["allTools"] = rec.get("count")
            bysrc = {}
            for t in rec.get("tools") or []:
                key = t.get("source") or "?"
                bysrc[key] = bysrc.get(key, 0) + 1
            counts["toolSources"] = bysrc
        if rec.get("ev") == "commands":
            counts["commands"] = rec.get("count")
            srcs = {}
            for c in rec.get("commands") or []:
                key = c.get("source") or "?"
                srcs[key] = srcs.get(key, 0) + 1
            counts["commandSources"] = srcs
        if rec.get("ev") == "active_tools":
            counts["activeTools"] = len(rec.get("tools") or [])
    emit({"ev": "counts", "counts": counts})
    # engine log tail
    logs = shell("run-as %s ls %s/logs" % (PKG, FILES)).split()
    tail = ""
    if logs:
        name = logs[-1]
        tail = readas("%s/logs/%s" % (FILES, name))
        (EVID / (TAG + "-engine.log")).write_text(tail, encoding="utf-8")
    emit({"ev": "engine_log", "bytes": len(tail)})
    # UI: capture current screen text and screenshot
    p = run(["exec-out", "screencap", "-p"])
    (EVID / (TAG + "-screen.png")).write_bytes(p.stdout)
    # stop engine to leave device idle
    try:
        invoke(vm, "stop")
        time.sleep(3)
    except Exception as e:
        emit({"ev": "stop_error", "error": str(e)})
    emit({"ev": "done", "log": str(log)})
    vm.close()

def VM_full():
    import importlib.util
    spec = importlib.util.spec_from_file_location("vmlib", r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea\work\vm.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    vm = mod.VM()
    vm.state = vm.vm_state
    vm.close = vm.ws.close
    return vm

main()
