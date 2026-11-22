import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea\work")
from vm import VM, adb

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROID = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea") / "evidence"

def run(args, timeout=120):
    return subprocess.run([ADB, "-s", SER] + args, capture_output=True, timeout=timeout)

def shell(cmd, timeout=120):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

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

def edit_texts():
    return [n.get("text") for n in dump_nodes() if n.get("class") == "android.widget.EditText"]

def tap_label(want, tries=8, wait=1.0, exact=True):
    for _ in range(tries):
        for n in dump_nodes():
            lab = label(n)
            if not lab or "CLICKABLE" not in (n.get("interactions") or []): continue
            if (lab == want) if exact else (want in lab):
                x, y = [int(v) for v in n["center"].strip("[]").split(",")]
                shell("input tap %d %d" % (x, y)); return True
        time.sleep(wait)
    return False

def invoke(vm, sel):
    return vm.rpc("invoke", {"isolateId": vm.isolate, "targetId": vm.service, "selector": sel, "argumentIds": []})

def type_cmd(cmd):
    comp = None
    for n in dump_nodes():
        if n.get("class") == "android.widget.EditText" and "CLICKABLE" in (n.get("interactions") or []):
            comp = n; break
    if comp is None: return False, []
    x, y = [int(v) for v in comp["center"].strip("[]").split(",")]
    shell("input tap %d %d" % (x, y)); time.sleep(0.6)
    # clear any existing text
    existing = edit_texts()
    if existing and existing[0]:
        shell("input keyevent 123")
        for _ in range(len(existing[0]) + 6):
            shell("input keyevent 67")
        time.sleep(0.4)
    shell("input text '%s'" % cmd.replace(" ", "%s")); time.sleep(0.8)
    return True, edit_texts()

def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "cmdprobe2"
    cmds = sys.argv[2].split("|") if len(sys.argv) > 2 else ["/todos"]
    log = EVID / (tag + "-" + time.strftime("%H%M%S") + ".jsonl")
    def emit(rec):
        with log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(json.dumps({k: rec.get(k) for k in ("ev","cmd","typed","status","note") if k in rec}, ensure_ascii=False)[:600], flush=True)

    if not shell("pidof %s" % PKG).strip():
        shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG); time.sleep(5)
    vm = VM(); vm.state = vm.vm_state
    if vm.state()["current"] is None:
        invoke(vm, "start")
    t0 = time.monotonic()
    while time.monotonic() - t0 < 180:
        s = vm.state()
        if s["current"] is not None and s["status"] == "running": break
        time.sleep(0.5)
    emit({"ev": "running", "status": vm.state()["status"]})
    tap_label("聊天", tries=4, wait=0.8); time.sleep(1.2)
    for cmd in cmds:
        ok, typed = type_cmd(cmd)
        emit({"ev": "typed", "cmd": cmd, "ok": ok, "typed": typed})
        if not ok or not typed or typed[0].strip() != cmd:
            emit({"ev": "type_mismatch", "cmd": cmd, "typed": typed})
            # try again once
            ok, typed = type_cmd(cmd)
            emit({"ev": "typed_retry", "cmd": cmd, "typed": typed})
        sent = tap_label("发送", tries=2, wait=0.4)
        if not sent: shell("input keyevent 66")
        emit({"ev": "sent", "cmd": cmd, "sentButton": sent, "typed": edit_texts()})
        time.sleep(7)
        nodes = dump_nodes()
        texts = [label(n) for n in nodes if label(n)]
        longtexts = sorted(set(texts), key=len, reverse=True)[:8]
        emit({"ev": "result", "cmd": cmd, "texts": longtexts})
        p = run(["exec-out", "screencap", "-p"])
        (EVID / (tag + "-" + cmd.strip("/").replace("/", "_") + ".png")).write_bytes(p.stdout)
        time.sleep(1.5)
    try: invoke(vm, "stop"); time.sleep(3)
    except Exception as e: emit({"ev": "stop_error", "note": str(e)})
    emit({"ev": "done", "note": str(log)})
    vm.ws.close()

main()
