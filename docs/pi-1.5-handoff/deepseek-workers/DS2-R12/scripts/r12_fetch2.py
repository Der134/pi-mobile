import json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r12-20261109-8505d4\work")
import ui
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r12-20261109-8505d4") / "evidence"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PROMPT = Path(sys.argv[1]).read_text(encoding="utf-8").strip()

def run(args, data=None, timeout=180):
    return subprocess.run([ADB,"-s",SER]+args, input=data, capture_output=True, timeout=timeout)
def shell(cmd, timeout=90): return run(["shell",cmd],timeout=timeout).stdout.decode("utf-8","replace")
def readas(path): return run(["exec-out","run-as",PKG,"cat",path]).stdout
def writeas(path, data):
    p = run(["exec-in","run-as",PKG,"sh","-c","umask 077; cat > %s" % path], data=data)
    assert p.returncode == 0
def labels(): return [ui.label(n) for n in ui.nodes() if ui.label(n)]
def alive(): return len(ui.nodes()) > 5
def say(*a, **k):
    k.pop("flush", None); print(*a, **k, flush=True)

# register web-access and restart the app so the engine loads it
shell("am force-stop %s" % PKG); time.sleep(2)
settings = json.loads(readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
settings["packages"] = ["npm:pi-web-access@0.46.0"]
writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())
say("settings:", readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG); time.sleep(6)
ui.tap("引擎"); time.sleep(1.5)
if not any(l == "停止引擎" for l in labels()):
    ui.tap("启动引擎")
    for i in range(90):
        time.sleep(2)
        if any(l == "停止引擎" for l in labels()): break
say("engine running:", any(l == "停止引擎" for l in labels()))
ui.tap("聊天"); time.sleep(1.2)
# composer
comp = None
for n in ui.nodes():
    if n.get("class") == "android.widget.EditText": comp = n; break
x, y = [int(v) for v in comp["center"].strip("[]").split(",")]
ui.shell("input tap %d %d" % (x, y)); time.sleep(0.6)
ui.shell("input text '%s'" % PROMPT.replace(" ", "%s").replace("'", "").replace('"', ""))
time.sleep(0.9)
say("typed:", [n.get("text") for n in ui.nodes() if n.get("class") == "android.widget.EditText"])
say("send:", ui.tap("发送", exact=True))
rep = None
t0 = time.monotonic()
while time.monotonic() - t0 < 180:
    if not alive(): say("DEAD"); break
    ls = labels()
    hit = next((l for l in ls if "fetch_content" in l and ("执行" in l or "工具" in l)), None)
    text = next((l for l in ls if re.search("Example Domain", l) and "工具" not in l and len(l) > 20), None)
    if hit and text:
        rep = (hit[:200], text[:300]); break
    time.sleep(2)
say("result:", rep)
ui.dump("r12-fetch2-final"); ui.screenshot("r12-fetch2-final")
say("alive:", alive())
# save session
d = "files/pihome/sessions/--data-data-com.pipocket.pipoc.leadrecheck.debug-files--"
out = shell("run-as %s ls -t %s" % (PKG, d)).split()
if out:
    data = run(["exec-out","run-as",PKG,"cat",d+"/"+out[0]]).stdout
    (EVID/"r12-session-fetch2.jsonl").write_bytes(data)
    say("session bytes:", len(data))
# engine log
log = readas(FILES + "/logs/engine-2026-11-09.log")
(EVID/"r12-fetch2-engine.log").write_bytes(log)
say("engine bytes:", len(log))
