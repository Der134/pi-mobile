import json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382\work")
import ui
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382") / "evidence"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PROMPT = Path(sys.argv[1]).read_text(encoding="utf-8").strip()

def run(args, data=None, timeout=180): return subprocess.run([ADB,"-s",SER]+args, input=data, capture_output=True, timeout=timeout)
def shell(cmd, timeout=90): return run(["shell",cmd],timeout=timeout).stdout.decode("utf-8","replace")
def readas(path): return run(["exec-out","run-as",PKG,"cat",path]).stdout
def writeas(path, data):
    p = run(["exec-in","run-as",PKG,"sh","-c","umask 077; cat > %s" % path], data=data)
    assert p.returncode == 0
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

def main():
    # register ask-user-question (test config; removed at close-out)
    ui.shell("am force-stop %s" % PKG); time.sleep(2)
    settings = json.loads(readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
    settings["packages"] = ["npm:@juicesharp/rpiv-ask-user-question@2.15.0"]
    writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())
    say("settings:", readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
    ui.shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG); time.sleep(6)
    ui.tap("引擎"); time.sleep(1.5)
    if not any(l == "停止引擎" for l in labels()):
        ui.tap("启动引擎")
    for i in range(90):
        time.sleep(2)
        if any(l == "停止引擎" for l in labels()): break
        if not alive(): say("app dead"); return
    say("engine running at", i)
    ui.tap("聊天"); time.sleep(2)
    # wait for a session: check "轮 ·" status exists; otherwise send prompt (creates session)
    comp = None
    for n in ui.nodes():
        if n.get("class") == "android.widget.EditText": comp = n; break
    x, y = [int(v) for v in comp["center"].strip("[]").split(",")]
    ui.shell("input tap %d %d" % (x, y)); time.sleep(0.5)
    ui.shell("input text '%s'" % PROMPT.replace(" ", "%s").replace("'", "").replace('"', ""))
    time.sleep(0.8)
    say("typed:", [n.get("text") for n in ui.nodes() if n.get("class") == "android.widget.EditText"])
    say("send:", ui.tap("发送", exact=True))
    # wait for multiselect input dialog: it is an AlertDialog with title containing Features, and a 发送 button
    t0 = time.monotonic(); dlg = None
    while time.monotonic() - t0 < 120:
        if not alive(): break
        nodes = ui.nodes()
        has_send = any(ui.label(n) == "发送" for n in nodes)
        fields = [n for n in nodes if n.get("class") == "android.widget.EditText"]
        title_nodes = [n for n in nodes if ui.label(n) and "Features" in ui.label(n) and "Which features" in ui.label(n)]
        # dialog title includes question + option list + instructions
        long_title = [n for n in nodes if ui.label(n) and "Which features do you want?" in ui.label(n) and len(ui.label(n)) > 120]
        if has_send and fields and long_title:
            dlg = long_title[0]; break
        time.sleep(1.5)
    say("dialog found:", bool(dlg))
    if dlg:
        say("title:", ui.label(dlg)[:300])
        ui.dump("multi-1-dialog"); ui.screenshot("multi-1-dialog")
        fields = [n for n in ui.nodes() if n.get("class") == "android.widget.EditText"]
        fx, fy = [int(v) for v in fields[0]["center"].strip("[]").split(",")]
        ui.shell("input tap %d %d" % (fx, fy)); time.sleep(0.5)
        ui.shell("input text '1 2'"); time.sleep(0.6)
        say("input now:", [n.get("text") for n in ui.nodes() if n.get("class") == "android.widget.EditText"])
        say("send dialog:", ui.tap("发送", exact=True))
        rep = wait(lambda ls: [l for l in ls if re.search("Alpha|Beta|selected", l) and len(l) > 15 and "Which features" not in l], timeout=150)
        say("reply:", rep)
        say("alive:", alive())
        ui.dump("multi-2-final"); ui.screenshot("multi-2-final")
        d = "files/pihome/sessions/--data-data-com.pipocket.pipoc.leadrecheck.debug-files--"
        out = shell("run-as %s ls -t %s" % (PKG, d)).split()
        if out:
            data = run(["exec-out","run-as",PKG,"cat",d+"/"+out[0]]).stdout
            (EVID/"r13-session-multiselect.jsonl").write_bytes(data)
            say("session bytes:", len(data))
        log = run(["exec-out","run-as",PKG,"cat",FILES+"/logs/engine-2026-11-09.log"]).stdout
        (EVID/"r13-multiselect-engine.log").write_bytes(log)
        say("engine log bytes:", len(log))

    main()


main()
