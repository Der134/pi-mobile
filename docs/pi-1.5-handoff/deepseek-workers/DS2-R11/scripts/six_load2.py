import json, os, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea\work")
from vm import VM, adb

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROID = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PLOG = FILES + "/probe-six.log"
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea") / "evidence"

def run(args, timeout=120):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

def shell(cmd, timeout=120):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def readas(path):
    return run(["exec-out", "run-as", PKG, "cat", path], timeout=120).stdout.decode("utf-8", "replace")

def dump_nodes():
    p = subprocess.run([ANDROID, "layout", "--device", SER, "--full"], capture_output=True, timeout=120)
    try: text = p.stdout.decode("utf-8")
    except UnicodeDecodeError: text = p.stdout.decode("gbk")
    start = text.find('[{"window-title"')
    if start < 0: return []
    try: tree = json.loads(text[start:])
    except Exception: return []
    out = []
    def walk(n):
        out.append(n)
        for c in n.get("children") or []: walk(c)
    for w in tree:
        if w.get("type") == "APPLICATION":
            for c in w.get("content") or []: walk(c)
    return out

def label(n):
    return " ".join(x for x in [n.get("text"), n.get("content-desc"), n.get("hint")] if x)

def tap_label(want, tries=8, wait=1.0, exact=True):
    for _ in range(tries):
        for n in dump_nodes():
            lab = label(n)
            if not lab: continue
            if "CLICKABLE" not in (n.get("interactions") or []): continue
            ok = (lab == want) if exact else want in lab
            if ok:
                x, y = [int(v) for v in n["center"].strip("[]").split(",")]
                shell("input tap %d %d" % (x, y))
                print("tap", lab[:50], "at", x, y, flush=True)
                return True
        time.sleep(wait)
    return False

def labels():
    return sorted({label(n) for n in dump_nodes() if label(n)})

def invoke(vm, sel):
    return vm.rpc("invoke", {"isolateId": vm.isolate, "targetId": vm.service, "selector": sel, "argumentIds": []})

def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "six-load2"
    log = EVID / (tag + "-" + time.strftime("%H%M%S") + ".jsonl")
    def emit(rec):
        with log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps({k: rec.get(k) for k in ("ev","status","counts","probeBytes","note") if k in rec}, ensure_ascii=False), flush=True)

    # ensure app running
    if not shell("pidof %s" % PKG).strip():
        shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
        time.sleep(5)
    vm = VM(); vm.state = vm.vm_state
    emit({"ev": "app", "pid": vm.pid, "state": vm.state()})
    # engine page
    tap_label("引擎", tries=4, wait=0.8)
    time.sleep(1.5)
    emit({"ev": "engine_page", "labels": labels()})
    s = vm.state()
    if s["current"] is None:
        tap_label("启动引擎", tries=5, wait=1.0)
    # wait running
    t0 = time.monotonic()
    while time.monotonic() - t0 < 180:
        s = vm.state()
        if s["current"] is not None and s["status"] == "running":
            break
        time.sleep(0.5)
    emit({"ev": "running", "status": s["status"], "hasCurrent": s["current"] is not None})
    time.sleep(3)
    emit({"ev": "engine_page_after", "labels": labels()})
    p = run(["exec-out", "screencap", "-p"]); (EVID / (tag + "-engine-page.png")).write_bytes(p.stdout)
    # chat page + new session
    tap_label("聊天", tries=4, wait=0.8)
    time.sleep(1.5)
    emit({"ev": "chat_page", "labels": labels()})
    opened = tap_label("新会话", tries=3, wait=1.0)
    if not opened:
        # try common variants
        for want in ("新对话", "新建会话", "+"):
            if tap_label(want, tries=1, wait=0.5): opened = True; break
    emit({"ev": "new_session", "opened": opened, "labels": labels()})
    # wait probe log
    t0 = time.monotonic()
    raw = ""
    while time.monotonic() - t0 < 90:
        raw = readas(PLOG)
        if raw.strip():
            break
        time.sleep(2)
    (EVID / (tag + "-probe.log")).write_text(raw, encoding="utf-8")
    emit({"ev": "probe", "probeBytes": len(raw)})
    counts = {}
    for line in raw.splitlines():
        try: rec = json.loads(line)
        except Exception: continue
        if rec.get("ev") == "all_tools":
            counts["allTools"] = rec.get("count")
            by = {}
            for t in rec.get("tools") or []:
                by[t.get("source") or "?"] = by.get(t.get("source") or "?", 0) + 1
            counts["toolSources"] = by
        elif rec.get("ev") == "commands":
            counts["commands"] = rec.get("count")
            by = {}
            for c in rec.get("commands") or []:
                by[c.get("source") or "?"] = by.get(c.get("source") or "?", 0) + 1
            counts["commandSources"] = by
        elif rec.get("ev") == "active_tools":
            counts["activeTools"] = len(rec.get("tools") or [])
    emit({"ev": "counts", "counts": counts})
    p = run(["exec-out", "screencap", "-p"]); (EVID / (tag + "-chat.png")).write_bytes(p.stdout)
    # engine log tail
    tail = readas(FILES + "/logs/engine-2026-11-09.log")
    (EVID / (tag + "-engine.log")).write_text(tail, encoding="utf-8")
    emit({"ev": "engine_log", "probeBytes": len(tail)})
    # stop engine
    try:
        invoke(vm, "stop")
        time.sleep(3)
    except Exception as e:
        emit({"ev": "stop_error", "note": str(e)})
    emit({"ev": "done", "note": str(log)})
    vm.ws.close()

main()
