import json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382\work")
import ui
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382") / "evidence"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PLOG = FILES + "/probe-ui-dialogs.log"
LOG = EVID / "ui-dialogs.jsonl"

def read_probe():
    p = subprocess.run([ADB,"-s",SER,"exec-out","run-as",PKG,"cat",PLOG], capture_output=True, timeout=120)
    return p.stdout.decode("utf-8","replace")
def labels(): return [ui.label(n) for n in ui.nodes() if ui.label(n)]
def alive(): return len(ui.nodes()) > 5
def log(rec):
    with LOG.open("a", encoding="utf-8") as fh: fh.write(json.dumps(rec, ensure_ascii=False)+"\n")
def say(*a, **k):
    k.pop("flush", None); print(*a, **k, flush=True)
def wait_probe(ev, timeout=90, step=1.5):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        for line in read_probe().splitlines():
            try: rec = json.loads(line)
            except Exception: continue
            if rec.get("ev") == ev: return rec
        if not alive(): return {"__dead__": True}
        time.sleep(step)
    return None
def wait_label(want, timeout=45, step=1):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        for n in ui.nodes():
            lab = ui.label(n)
            if lab and want in lab: return lab
        time.sleep(step)
    return None
def send_text(text):
    comp = None
    for n in ui.nodes():
        if n.get("class") == "android.widget.EditText": comp = n; break
    if comp is None: return False
    x, y = [int(v) for v in comp["center"].strip("[]").split(",")]
    ui.shell("input tap %d %d" % (x, y)); time.sleep(0.5)
    ui.shell("input text '%s'" % text.replace(" ", "%s").replace("'", ""))
    time.sleep(0.7)
    return ui.tap("发送", exact=True) is not None

def main():
    say("focus:", [l for l in ui.shell("dumpsys window").splitlines() if "mCurrentFocus=" in l])
    ui.shell("am force-stop %s" % PKG); time.sleep(2)
    ui.shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG); time.sleep(6)
    ui.tap("引擎"); time.sleep(1.5)
    # engine may be in crash state; use 强制重启 or 启动引擎
    ls = labels()
    if any(l == "启动引擎" for l in ls):
        ui.tap("启动引擎")
    elif any(l == "重置引擎资产" for l in ls):
        say("engine in crash state; tapping 重置引擎资产")
        ui.tap("重置引擎资产")
    for i in range(60):
        time.sleep(2)
        if any(l == "停止引擎" for l in labels()): break
        if not alive(): say("app dead"); return
    say("engine running at", i, "alive:", alive())
    ui.tap("聊天"); time.sleep(2)
    # wait for session (probe logs session_start)
    rec = wait_probe("session_start", timeout=60)
    say("session_start:", rec)
    # send the local command
    say("send /probe-dialogs:", send_text("/probe-dialogs"))
    rec = wait_probe("command_start", timeout=60)
    say("command_start:", rec)
    # Stage 1: select
    lbl = wait_label("probe-select-title", timeout=45)
    say("select dialog:", lbl); ui.dump("ui-1-select"); ui.screenshot("ui-1-select")
    say("tap opt A:", ui.tap("probe-opt-A"))
    say("select result:", wait_probe("select", timeout=45))
    # Stage 2: input
    lbl = wait_label("probe-input-title", timeout=45)
    say("input dialog:", lbl); ui.dump("ui-2-input"); ui.screenshot("ui-2-input")
    if send_text("probe-typed-input"):
        pass
    say("input result:", wait_probe("input", timeout=45))
    # Stage 3: confirm
    lbl = wait_label("probe-confirm-title", timeout=45)
    say("confirm dialog:", lbl); ui.dump("ui-3-confirm"); ui.screenshot("ui-3-confirm")
    say("tap 是:", ui.tap("是", exact=True))
    say("confirm result:", wait_probe("confirm", timeout=45))
    # Stage 4: editor
    lbl = wait_label("probe-editor-title", timeout=45)
    say("editor dialog:", lbl); ui.dump("ui-4-editor"); ui.screenshot("ui-4-editor")
    say("editor prefill text:", [n.get("text") for n in ui.nodes() if n.get("class") == "android.widget.EditText"])
    say("tap 发送:", ui.tap("发送", exact=True))
    say("editor result:", wait_probe("editor", timeout=45))
    say("done:", wait_probe("done", timeout=30))
    say("alive:", alive())
    ui.dump("ui-5-final"); ui.screenshot("ui-5-final")
    raw = read_probe(); (EVID/"probe-ui-dialogs.log").write_text(raw, encoding="utf-8")
    log({"ev":"final","alive":alive(),"probe":raw})
    say("PROBE LOG:\n" + raw)

main()
