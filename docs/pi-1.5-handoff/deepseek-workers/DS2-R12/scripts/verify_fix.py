import json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r12-20261109-8505d4\work")
import ui
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r12-20261109-8505d4") / "evidence"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
TAG = "fix-verify"
LOG = EVID / (TAG + ".jsonl")

def readas(path):
    return subprocess.run([ADB,"-s",SER,"exec-out","run-as",PKG,"cat",path], capture_output=True, timeout=180).stdout.decode("utf-8","replace")

def labels(): return [ui.label(n) for n in ui.nodes() if ui.label(n)]
def alive(): return len(ui.nodes()) > 5
def log(rec):
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False)+"\n")
def say(*a, **k):
    k.pop("flush", None)
    print(*a, **k, flush=True)

def shot(name): ui.screenshot(name)

def set_composer(text):
    comp = None
    for n in ui.nodes():
        if n.get("class") == "android.widget.EditText":
            comp = n; break
    if comp is None: return None
    x, y = [int(v) for v in comp["center"].strip("[]").split(",")]
    ui.shell("input tap %d %d" % (x, y)); time.sleep(0.6)
    cur = comp.get("text") or ""
    if cur:
        ui.shell("input keyevent 123")
        ui.shell("input keyevent " + " ".join(["67"] * (len(cur) + 30)))
        time.sleep(0.4)
    ui.shell("input text '%s'" % text.replace(" ", "%s").replace("'", "").replace('"', ""))
    time.sleep(0.9)
    return [n.get("text") for n in ui.nodes() if n.get("class") == "android.widget.EditText"]

def wait(pred, timeout=180, step=2):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if not alive(): return "__DEAD__"
        r = pred(labels())
        if r: return r
        time.sleep(step)
    return None

def ensure_engine():
    if not any("停止引擎" == l for l in labels()):
        ui.tap("引擎"); time.sleep(1.5)
        if not any("停止引擎" == l for l in labels()):
            ui.tap("启动引擎")
            for i in range(90):
                time.sleep(2)
                if any("停止引擎" == l for l in labels()): break
        ui.tap("聊天"); time.sleep(1.2)
    else:
        ui.tap("聊天"); time.sleep(1.0)

def main():
    if not ui.shell("pidof %s" % PKG).strip():
        ui.shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
        time.sleep(6)
    say("focus:", [l for l in ui.shell("dumpsys window").splitlines() if "mCurrentFocus=" in l])
    ensure_engine()
    say("engine running:", any("停止引擎" == l for l in labels()) or "deepseek" in " ".join(labels()))
    # ---- Test A: custom answer path ----
    promptA = Path(sys.argv[1]).read_text(encoding="utf-8").strip()
    typed = set_composer(promptA)
    say("A typed:", typed)
    log({"ev":"A_typed","typed":typed})
    say("A send:", ui.tap("发送", exact=True))
    d = wait(lambda ls: next((l for l in ls if "Type something." in l), None))
    say("A dialog:", d)
    log({"ev":"A_dialog","label":d})
    if d == "__DEAD__":
        shot(TAG+"-A-dead"); log({"ev":"A_dead"}); return
    shot(TAG+"-A-dialog")
    say("A tap type-something:", ui.tap("Type something."))
    inp = None
    t0 = time.monotonic()
    while time.monotonic() - t0 < 60:
        if not alive(): shot(TAG+"-A-dead2"); log({"ev":"A_dead_input"}); return
        fields = [n for n in ui.nodes() if n.get("class") == "android.widget.EditText"]
        if fields and any(ui.label(n) == "发送" for n in ui.nodes()):
            inp = fields[0]; break
        time.sleep(1.5)
    say("A input dialog:", bool(inp))
    shot(TAG+"-A-input")
    if inp:
        fx, fy = [int(v) for v in inp["center"].strip("[]").split(",")]
        ui.shell("input tap %d %d" % (fx, fy)); time.sleep(0.6)
        ui.shell("input text 'Purple'"); time.sleep(0.8)
        say("A input text:", [n.get("text") for n in ui.nodes() if n.get("class") == "android.widget.EditText"])
        say("A send dialog:", ui.tap("发送", exact=True))
        rep = wait(lambda ls: [l for l in ls if re.search("Purple", l) and len(l) > 10], timeout=150)
        say("A reply:", rep)
        log({"ev":"A_reply","labels":rep})
        aliveA = alive()
        say("A alive:", aliveA)
        log({"ev":"A_alive","alive":aliveA})
        shot(TAG+"-A-final")
        # ---- Test B: cancel path (select dialog dismissed) ----
        if aliveA:
            promptB = Path(sys.argv[2]).read_text(encoding="utf-8").strip()
            typedB = set_composer(promptB)
            say("B typed:", typedB)
            ui.tap("发送", exact=True)
            dB = wait(lambda ls: next((l for l in ls if "1. " in l and "取消" in ls), None))
            say("B dialog:", dB)
            log({"ev":"B_dialog","label":dB})
            if dB and dB != "__DEAD__":
                shot(TAG+"-B-dialog")
                say("B tap cancel:", ui.tap("取消", exact=True))
                repB = wait(lambda ls: [l for l in ls if re.search("cancel|Cancel|canceled|cancelled|没有|未回答", l) and len(l) > 10], timeout=150)
                say("B reply:", repB)
                log({"ev":"B_reply","labels":repB})
                say("B alive:", alive())
                log({"ev":"B_alive","alive":alive()})
                shot(TAG+"-B-final")
    # save logs
    data = readas(FILES + "/logs/engine-2026-11-09.log")
    (EVID/(TAG+"-engine.log")).write_text(data, encoding="utf-8")
    say("engine bytes:", len(data))
    say("done")

main()
