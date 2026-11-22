import json, shutil, subprocess, sys, time
from pathlib import Path

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PROJ = FILES + "/r9probe"
EVID = Path(r"D:\PiAndroidTemp\workspaces\DS2-r10-20261109-ba2775") / "evidence"

def run(args, data=None, timeout=180):
    return subprocess.run([ADB, "-s", SER] + args, input=data, capture_output=True, timeout=timeout)

def shell(cmd, timeout=120):
    return run(["shell", cmd], timeout=timeout).stdout.decode("utf-8", "replace")

def readas(path):
    return run(["exec-out", "run-as", PKG, "cat", path], timeout=120).stdout

def writeas(path, data):
    p = run(["exec-in", "run-as", PKG, "sh", "-c", "umask 077; cat > %s" % path], data=data)
    assert p.returncode == 0, (path, p.stderr[-300:])

def main():
    # archive device-events before deletion
    ev = readas(PROJ + "/device-events.jsonl")
    (EVID / "tablet-device-events-final.jsonl").write_bytes(ev)
    print("archived events bytes:", len(ev))
    # archive current settings/prefs snapshot
    (EVID / "tablet-settings-before-cleanup.json").write_bytes(readas(FILES + "/pihome/settings.json"))
    print("settings:", readas(FILES + "/pihome/settings.json").decode("utf-8", "replace")[:300])
    # stop app to release engine
    shell("am force-stop %s" % PKG)
    time.sleep(2)
    # remove probe project + extension + engine_args
    shell("run-as %s rm -rf %s" % (PKG, PROJ))
    shell("run-as %s rm -f %s/pihome/extensions/ds2-probe-r9matrix.ts" % (PKG, FILES))
    shell("run-as %s rm -f %s/engine_args.json" % (PKG, FILES))
    # restore settings without test packages
    settings = json.loads(readas(FILES + "/pihome/settings.json").decode("utf-8", "replace"))
    settings.pop("packages", None)
    writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())
    # restore prefs: keep ext trust ack, drop workspace override
    prefs = """<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <boolean name="flutter.ext_trust_ack" value="true" />
</map>
"""
    writeas("/data/user/0/%s/shared_prefs/FlutterSharedPreferences.xml" % PKG, prefs.encode())
    # verify
    print("files now:", shell("run-as %s ls %s" % (PKG, FILES)))
    print("prefs now:", readas("/data/user/0/%s/shared_prefs/FlutterSharedPreferences.xml" % PKG).decode("utf-8", "replace"))
    print("settings now:", readas(FILES + "/pihome/settings.json").decode("utf-8", "replace"))
    print("engine_args exists:", "yes" if "No such" not in shell("run-as %s cat %s/engine_args.json" % (PKG, FILES)) else "no")
    print("extension exists:", "yes" if "ds2-probe" in shell("run-as %s ls %s/pihome/extensions" % (PKG, FILES)) else "no")
    # relaunch and let the engine page settle
    shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
    time.sleep(6)
    print("pid:", shell("pidof %s" % PKG).strip())
    print("procs:", [l for l in shell("ps -A -o USER,PID,PPID,NAME").splitlines() if "u0_a377" in l])

main()
