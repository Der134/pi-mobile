import json, subprocess, sys
from pathlib import Path

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
FILES = "/data/user/0/%s/files" % PKG
PROBE = FILES + "/pihome/extensions/probe-six.ts"
PLOG = FILES + "/probe-six.log"
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea")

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
    shell("am force-stop %s" % PKG)
    # extension
    shell("run-as %s mkdir -p %s/pihome/extensions" % (PKG, FILES))
    writeas(PROBE, (ROOT/"work"/"probe-six.ts").read_bytes())
    # clear log
    shell("run-as %s rm -f %s" % (PKG, PLOG))
    # engine args: probe extension + log env
    args = {"extensions": [PROBE], "env": {"PROBE_LOG": PLOG}}
    writeas(FILES + "/engine_args.json", json.dumps(args, ensure_ascii=False).encode())
    # settings: register all six packages (kept as test configuration; restored at close-out)
    settings = json.loads(readas(FILES + "/pihome/settings.json").decode("utf-8", "replace"))
    settings["packages"] = [
        "npm:pi-lens@4.4.8",
        "npm:pi-powerline-footer@0.22.0",
        "npm:pi-subagents@0.84.0",
        "npm:pi-web-access@0.46.0",
        "npm:@juicesharp/rpiv-ask-user-question@2.15.0",
        "npm:@juicesharp/rpiv-todo@2.15.0",
    ]
    writeas(FILES + "/pihome/settings.json", json.dumps(settings, ensure_ascii=False).encode())
    print("probe deployed:", readas(PROBE).decode("utf-8", "replace")[:80])
    print("settings:", readas(FILES + "/pihome/settings.json").decode("utf-8", "replace"))
    print("engine_args:", readas(FILES + "/engine_args.json").decode("utf-8", "replace"))
    # launch
    shell("am start -n %s/com.pipocket.pipocket.MainActivity" % PKG)
    print("launched")

main()
