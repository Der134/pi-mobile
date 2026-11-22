import json, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, r"D:\PiAndroidTemp\workspaces\DS2-r12-20261109-8505d4\work")
import ui
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r12-20261109-8505d4") / "evidence"
def run(args, data=None, timeout=180):
    return subprocess.run([ADB,"-s",SER]+args, input=data, capture_output=True, timeout=timeout)
def shell(cmd, timeout=90): return run(["shell",cmd],timeout=timeout).stdout.decode("utf-8","replace")
def readas(path): return run(["exec-out","run-as",PKG,"cat",path]).stdout
def writeas(path, data):
    p = run(["exec-in","run-as",PKG,"sh","-c","umask 077; cat > %s" % path], data=data)
    assert p.returncode == 0

# stop engine
ui.tap("引擎"); time.sleep(1.5)
if any(ui.label(n) == "停止引擎" for n in ui.nodes()):
    ui.tap("停止引擎")
    for i in range(20):
        time.sleep(1)
        if any(ui.label(n) == "启动引擎" for n in ui.nodes()):
            print("engine stopped at", i); break
shell("am force-stop %s" % PKG); time.sleep(2)
settings = json.loads(readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
settings.pop("packages", None)
writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())
shell("run-as %s rm -rf %s/pihome/web-search-cache" % (PKG, FILES))
print("settings:", readas(FILES + "/pihome/settings.json").decode("utf-8","replace"))
print("extensions:", shell("run-as %s ls %s/pihome/extensions" % (PKG, FILES)))
print("engine_args:", shell("run-as %s ls %s/engine_args.json" % (PKG, FILES)))
shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG); time.sleep(6)
print("pid:", shell("pidof %s" % PKG).strip())
print("procs:", [l for l in shell("ps -A -o USER,PID,PPID,NAME").splitlines() if "u0_a377" in l])
print("fgs:", "ServiceRecord" in shell("dumpsys activity services %s" % PKG))
ui.dump("r12-final"); ui.screenshot("r12-final")
print("nodes:", len(ui.nodes()))
# final installed hash
print("pm path:", shell("pm path %s" % PKG).strip())
