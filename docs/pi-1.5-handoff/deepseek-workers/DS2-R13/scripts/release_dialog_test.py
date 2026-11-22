import json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382\work")
import ui
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382") / "evidence"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"

def run(args, timeout=180): return subprocess.run([ADB,"-s",SER]+args, capture_output=True, timeout=timeout)
def shell(cmd, timeout=90): return run(["shell",cmd],timeout=timeout).stdout.decode("utf-8","replace")
def labels(): return [ui.label(n) for n in ui.nodes() if ui.label(n)]
def alive(): return len(ui.nodes()) > 5
def say(*a, **k):
    k.pop("flush", None); print(*a, **k, flush=True)
def wait(pred, timeout=180, step=2):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if not alive(): return "__DEAD__"
        r = pred(labels())
        if r: return r
        time.sleep(step)
    return None
def send_text(text):
    comp = None
    for n in ui.nodes():
        if n.get("class") == "android.widget.EditText": comp = n; break
    if comp is None: return False
    x, y = [int(v) for v in comp["center"].strip("[]").split(",")]
    ui.shell("input tap %d %d" % (x, y)); time.sleep(0.5)
    ui.shell("input keyevent 123")
    ui.shell("input keyevent " + " ".join(["67"] * 80))
    ui.shell("input text '%s'" % text.replace(" ", "%s"))
    time.sleep(0.7)
    return ui.tap("发送", exact=True) is not None

def main():
    say("focus:", [l for l in shell("dumpsys window").splitlines() if "mCurrentFocus=" in l])
    shell("am force-stop %s" % PKG); time.sleep(2)
    shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG); time.sleep(8)
    say("pid:", shell("pidof %s" % PKG).strip())
    ui.tap("聊天"); time.sleep(1.5)
    ls = labels()
    model = [l for l in ls if "deepseek" in l]
    say("model label:", model)
    ui.dump("rel-1-chat"); ui.screenshot("rel-1-chat")
    # start engine
    ui.tap("引擎"); time.sleep(1.5)
    if not any(l == "停止引擎" for l in labels()):
        ui.tap("启动引擎")
    for i in range(90):
        time.sleep(2)
        if any(l == "停止引擎" for l in labels()): break
        if not alive(): say("app dead during engine start"); return
    say("engine running at", i)
    ui.tap("聊天"); time.sleep(2)
    # send probe command
    say("send /probe-dialogs:", send_text("/probe-dialogs"))
    # stage 1 select
    t0 = time.monotonic(); dlg = None
    while time.monotonic() - t0 < 60:
        dlg = next((l for l in labels() if "probe-select-title" in l), None)
        if dlg: break
        time.sleep(1.5)
    say("select dialog:", dlg)
    ui.dump("rel-2-select"); ui.screenshot("rel-2-select")
    say("tap opt A:", ui.tap("probe-opt-A"))
    # stage 2 input
    t0 = time.monotonic(); dlg = None
    while time.monotonic() - t0 < 60:
        nodes = ui.nodes()
        if any(ui.label(n) == "发送" for n in nodes) and any((ui.label(n) or "").find("probe-input-title") >= 0 for n in nodes):
            dlg = "input"; break
        time.sleep(1.5)
    say("input dialog:", dlg)
    ui.dump("rel-3-input"); ui.screenshot("rel-3-input")
    if dlg:
        fields = [n for n in ui.nodes() if n.get("class") == "android.widget.EditText"]
        if fields:
            fx, fy = [int(v) for v in fields[0]["center"].strip("[]").split(",")]
            ui.shell("input tap %d %d" % (fx, fy)); time.sleep(0.5)
            ui.shell("input text 'rel-input'"); time.sleep(0.5)
            say("tap 发送:", ui.tap("发送", exact=True))
    # stage 3 confirm
    t0 = time.monotonic(); dlg = None
    while time.monotonic() - t0 < 60:
        dlg = next((l for l in labels() if "probe-confirm-title" in l), None)
        if dlg: break
        time.sleep(1.5)
    say("confirm dialog:", dlg)
    ui.dump("rel-4-confirm"); ui.screenshot("rel-4-confirm")
    say("tap 是:", ui.tap("是", exact=True))
    # stage 4 editor
    t0 = time.monotonic(); dlg = None
    while time.monotonic() - t0 < 60:
        dlg = next((l for l in labels() if "probe-editor-title" in l), None)
        if dlg: break
        time.sleep(1.5)
    say("editor dialog:", dlg)
    ui.dump("rel-5-editor"); ui.screenshot("rel-5-editor")
    say("editor text:", [n.get("text") for n in ui.nodes() if n.get("class") == "android.widget.EditText"])
    say("tap 发送:", ui.tap("发送", exact=True))
    time.sleep(3)
    say("alive after dialogs:", alive())
    ui.dump("rel-6-final"); ui.screenshot("rel-6-final")
    # read engine log from UI: engine page -> expand full log
    ui.tap("引擎"); time.sleep(2)
    hit = ui.tap("展开完整日志")
    say("expand log:", hit)
    time.sleep(2)
    ui.dump("rel-7-engine-log")
    ui.screenshot("rel-7-engine-log")
    frames = [l for l in labels() if "[ext-ui" in l]
    say("ext-ui frames visible:", len(frames))
    (EVID/"r13-release-frames.txt").write_text("\n".join(frames), encoding="utf-8")
    say("frames:\n" + "\n".join(f[:260] for f in frames[-12:]))

main()
