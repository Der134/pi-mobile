"""Create and boot a uniquely owned Android test emulator, no shared AVD writes."""
import json
import os
import socket
import subprocess
import time
import uuid
from pathlib import Path

base = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]).resolve()
task = base / ("lead-ds2-device-" + uuid.uuid4().hex[:16])
task.mkdir()
for name in ("android-user", "avd-home"):
    (task / name).mkdir()
(task / "android-user/repositories.cfg").write_text("", encoding="utf-8")
env = os.environ.copy()
env.pop("ANDROID_SDK_HOME", None)
env.update({"ANDROID_USER_HOME": str(task / "android-user"), "ANDROID_AVD_HOME": str(task / "avd-home"), "JAVA_HOME": "C:/Program Files/Java/jdk-22", "ANDROID_HOME": "D:/Android/sdk", "ANDROID_SDK_ROOT": "D:/Android/sdk"})
record = {"taskRoot": str(task), "owner": "lead DS2 R6 direct-fix", "env": {k: env.get(k) for k in ("TEMP", "TMP", "TMPDIR", "ANDROID_USER_HOME", "ANDROID_AVD_HOME")}, "commands": []}


def save():
    (task / "OWNERSHIP.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def free(port):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


port = next((p for p in range(5610, 5650, 2) if free(p) and free(p + 1)), None)
assert port is not None
name = "lead_ds2_" + task.name[-16:]
record.update({"avdName": name, "serial": "emulator-" + str(port), "port": port, "path": str(task / "avd-home" / (name + ".avd"))})
argv = ["D:/Android/sdk/cmdline-tools/latest/bin/avdmanager.bat", "create", "avd", "-n", name, "-k", "system-images;android-36;google_apis;x86_64", "-d", "pixel_5"]
save()
result = subprocess.run(argv, input=b"no\n", stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=120)
(task / "avd-create.stdout").write_bytes(result.stdout)
(task / "avd-create.stderr").write_bytes(result.stderr)
record["commands"].append({"argv": argv, "exit": result.returncode})
save()
assert result.returncode == 0
config = task / "avd-home" / (name + ".avd") / "config.ini"
with config.open("a", encoding="utf-8") as stream:
    stream.write("\nhw.ramSize=4096\ndisk.dataPartition.size=8G\n")
argv = ["D:/Android/sdk/emulator/emulator.exe", "-avd", name, "-port", str(port), "-no-window", "-no-audio", "-no-boot-anim", "-no-snapshot-save", "-no-snapshot-load", "-gpu", "swiftshader_indirect", "-memory", "4096"]
with (task / "emulator.stdout").open("wb") as so, (task / "emulator.stderr").open("wb") as se:
    process = subprocess.Popen(argv, stdout=so, stderr=se, env=env, creationflags=subprocess.CREATE_NO_WINDOW)
record["commands"].append({"argv": argv, "pid": process.pid})
record["emulatorPid"] = process.pid
save()
adb = "D:/Android/sdk/platform-tools/adb.exe"
for attempt in range(120):
    if process.poll() is not None:
        record["error"] = "emulator exited " + str(process.returncode)
        break
    check = subprocess.run([adb, "-s", record["serial"], "shell", "getprop", "sys.boot_completed"], capture_output=True, timeout=10)
    if check.returncode == 0 and check.stdout.strip() == b"1":
        record["bootCompleted"] = True
        break
    time.sleep(1)
else:
    record["error"] = "boot not completed within 120 observations"
save()
print(json.dumps({"taskRoot": str(task), "serial": record["serial"], "pid": process.pid, "bootCompleted": record.get("bootCompleted", False), "error": record.get("error")}, ensure_ascii=False))
raise SystemExit(0 if record.get("bootCompleted") else 1)
