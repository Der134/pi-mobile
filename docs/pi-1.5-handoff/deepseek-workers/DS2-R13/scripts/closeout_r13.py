import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382\work")
import ui
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r13-20261109-c41382") / "evidence"
def run(args, data=None, timeout=180): return subprocess.run([ADB,"-s",SER]+args, input=data, capture_output=True, timeout=timeout)
def shell(cmd, timeout=90): return run(["shell",cmd],timeout=timeout).stdout.decode("utf-8","replace")
def readas(path): return run(["exec-out","run-as",PKG,"cat",path]).stdout
def writeas(path, data):
    p = run(["exec-in","run-as",PKG,"sh","-c","umask 077; cat > %s" % path], data=data)
    assert p.returncode == 0

def say(*a, **k):
    k.pop("flush", None); print(*a, **k, flush=True)

# 1) stop engine via UI
ui.tap("引擎"); time.sleep(1.5)
if any(ui.label(n) == "停止引擎" for n in ui.nodes()):
    ui.tap("停止引擎")
    for i in range(20):
        time.sleep(1)
        if any(ui.label(n) == "启动引擎" for n in ui.nodes()):
            say("engine stopped at", i); break
shell("am force-stop %s" % PKG); time.sleep(2)
# 2) archive probe logs then delete test config
for name in ("probe-ui-dialogs.log",):
    data = readas(FILES + "/" + name)
    if data:
        (EVID/("r13-final-" + name)).write_bytes(data)
settings = json.loads(readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
settings.pop("packages", None)
writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())
shell("run-as %s rm -f %s/engine_args.json %s/pihome/extensions/probe-ui-dialogs.ts %s/probe-ui-dialogs.log" % (PKG, FILES, FILES, FILES))
say("settings now:", readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
say("extensions:", shell("run-as %s ls %s/pihome/extensions" % (PKG, FILES)))
say("engine_args:", shell("run-as %s ls %s/engine_args.json" % (PKG, FILES)))
# 3) relaunch and verify clean
shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG); time.sleep(7)
say("pid:", shell("pidof %s" % PKG).strip())
say("procs:", [l for l in shell("ps -A -o USER,PID,PPID,NAME").splitlines() if "u0_a377" in l])
say("fgs:", "ServiceRecord" in shell("dumpsys activity services %s" % PKG))
ui.tap("聊天"); time.sleep(1.5)
labels = [ui.label(n) for n in ui.nodes() if ui.label(n)]
say("model label:", [l for l in labels if "deepseek" in l][:3])
ui.dump("r13-closeout"); ui.screenshot("r13-closeout")
say("nodes:", len(ui.nodes()))
say("pm path:", shell("pm path %s" % PKG).strip())
# version check
dv = shell("dumpsys package %s" % PKG)
say("version lines:", [l.strip() for l in dv.splitlines() if "versionName" in l][:2])
