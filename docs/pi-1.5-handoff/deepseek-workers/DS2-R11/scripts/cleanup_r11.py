import json, subprocess, time
from pathlib import Path

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea") / "evidence"

def run(args, data=None, timeout=180):
    return subprocess.run([ADB, "-s", SER] + args, input=data, capture_output=True, timeout=timeout)

def shell(cmd, timeout=90):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def readas(path):
    return run(["exec-out", "run-as", PKG, "cat", path], timeout=120).stdout

def writeas(path, data):
    p = run(["exec-in", "run-as", PKG, "sh", "-c", "umask 077; cat > %s" % path], data=data)
    assert p.returncode == 0, (path, p.stderr[-300:])

# archive before removal
(EVID / "r11-probe-six.log").write_bytes(readas(FILES + "/probe-six.log"))
(EVID / "r11-settings-with-six-packages.json").write_bytes(readas(FILES + "/pihome/settings.json"))
print("probe log lines:", (EVID/"r11-probe-six.log").read_text(errors="replace").count(chr(10)))
print("settings snapshot:", (EVID/"r11-settings-with-six-packages.json").read_text(errors="replace")[:200])

shell("am force-stop %s" % PKG); time.sleep(2)
shell("run-as %s rm -f %s/pihome/extensions/probe-six.ts" % (PKG, FILES))
shell("run-as %s rm -f %s/engine_args.json" % (PKG, FILES))
shell("run-as %s rm -f %s/probe-six.log" % (PKG, FILES))
settings = json.loads(readas(FILES + "/pihome/settings.json").decode("utf-8", "replace"))
settings.pop("packages", None)
writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())
print("settings now:", readas(FILES + "/pihome/settings.json").decode("utf-8", "replace"))
print("extensions dir:", shell("run-as %s ls %s/pihome/extensions" % (PKG, FILES)))
print("engine_args:", shell("run-as %s ls %s/engine_args.json" % (PKG, FILES)))
shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
time.sleep(6)
print("pid:", shell("pidof %s" % PKG).strip())
print("procs:", [l for l in shell("ps -A -o USER,PID,PPID,NAME").splitlines() if "u0_a377" in l])
print("fgs:", "ServiceRecord" in shell("dumpsys activity services %s" % PKG))
