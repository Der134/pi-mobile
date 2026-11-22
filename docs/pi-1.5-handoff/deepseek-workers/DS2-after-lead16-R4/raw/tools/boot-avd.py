#!/usr/bin/env python
"""P8-1: create and boot the DS2-R4 dedicated emulator (own AVD home, own port).

Isolation contract: ANDROID_AVD_HOME / ANDROID_USER_HOME live inside this DS2 task root,
the emulator listens on a task-unique port (5608), and every adb command below targets
that serial explicitly. No shared ADB restart, no other emulator/device command.

Writes checks/P8-boot.json and logs/emulator-5608.log.
"""
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
SDK = r"D:\Android\sdk"
WORK = os.path.join(ROOT, "work")
AVD_HOME = os.path.join(WORK, "avd")
ANDROID_USER = os.path.join(WORK, "android-user")
PORT = 5608
SERIAL = "emulator-5608"
AVD = "ds2r4"
OUT = os.path.join(ROOT, "checks", "P8-boot.json")
LOG = os.path.join(ROOT, "logs", "emulator-5608.log")


def run(argv, timeout=600, env=None):
    cp = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True, encoding="utf-8",
                        errors="replace", timeout=timeout, env=env)
    return {"argv": argv, "exit": cp.returncode,
            "stdout": cp.stdout[-4000:], "stderr": cp.stderr[-4000:]}


def adb(args, timeout=120, env=None):
    return run([os.path.join(SDK, "platform-tools", "adb.exe"), "-s", SERIAL] + args,
               timeout=timeout, env=env)


def main():
    os.makedirs(AVD_HOME, exist_ok=True)
    os.makedirs(ANDROID_USER, exist_ok=True)
    with open(os.path.join(ANDROID_USER, "repositories.cfg"), "w", encoding="utf-8"):
        pass
    env = {**os.environ, "ANDROID_HOME": SDK, "ANDROID_SDK_ROOT": SDK,
           "ANDROID_AVD_HOME": AVD_HOME, "ANDROID_USER_HOME": ANDROID_USER,
           "TEMP": os.path.join(WORK, "build-temp"),
           "TMP": os.path.join(WORK, "build-temp"),
           "TMPDIR": os.path.join(WORK, "build-temp")}
    out = {"serial": SERIAL, "avd": AVD, "avdHome": AVD_HOME,
           "androidUserHome": ANDROID_USER, "steps": [], "problems": []}
    # exclusive port sanity: no other emulator may be listening on 5608
    devices = adb(["devices", "-l"], timeout=60, env=env)
    out["devicesBefore"] = devices
    if SERIAL in devices.get("stdout", ""):
        out["problems"].append("serial-already-in-use")
    # create AVD only if absent
    avd_ini = os.path.join(AVD_HOME, AVD + ".ini")
    if not os.path.exists(avd_ini):
        cp = subprocess.run(
            [os.path.join(SDK, "cmdline-tools", "latest", "bin", "avdmanager.bat"),
             "create", "avd", "-n", AVD, "-k", "system-images;android-36;google_apis;x86_64",
             "-d", "pixel_5", "-f"],
            input="no\n", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", timeout=300, env=env)
        out["steps"].append({"name": "avd-create", "argv": cp.args, "exit": cp.returncode,
                             "stdout": (cp.stdout or "")[-4000:],
                             "stderr": (cp.stderr or "")[-4000:]})
    out["avdConfig"] = {"iniExists": os.path.exists(avd_ini)}
    shutil.rmtree(os.path.join(WORK, "build-temp"), ignore_errors=True)
    os.makedirs(os.path.join(WORK, "build-temp"), exist_ok=True)
    log = open(LOG, "wb")
    creationflags = 0
    if os.name == "nt":
        creationflags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    emulator = subprocess.Popen(
        [os.path.join(SDK, "emulator", "emulator.exe"), "-avd", AVD,
         "-port", str(PORT), "-memory", "4096", "-cores", "4",
         "-no-window", "-no-snapshot", "-no-boot-anim",
         "-gpu", "swiftshader_indirect", "-no-audio", "-no-metrics",
         "-wipe-data"],
        stdin=subprocess.DEVNULL, stdout=log, stderr=log, env=env,
        creationflags=creationflags)
    out["emulatorPid"] = emulator.pid
    booted = False
    waits = []
    for i in range(90):
        time.sleep(4)
        try:
            p = adb(["shell", "getprop", "sys.boot_completed"], timeout=25, env=env)
        except subprocess.TimeoutExpired:
            waits.append({"i": i, "result": "adb-timeout"})
            continue
        waits.append({"i": i, "exit": p.get("exit"), "value": p.get("stdout", "").strip()})
        if (p.get("stdout") or "").strip() == "1":
            booted = True
            break
        if emulator.poll() is not None:
            out["problems"].append("emulator-exited-early")
            break
    out["waits"] = waits
    out["booted"] = booted
    if not booted:
        out["problems"].append("boot-timeout")
    else:
        for name, cmd in [
            ("wake", ["shell", "input", "keyevent", "KEYCODE_WAKEUP"]),
            ("dismiss", ["shell", "wm", "dismiss-keyguard"]),
            ("anim1", ["shell", "settings", "put", "global", "window_animation_scale", "0"]),
            ("anim2", ["shell", "settings", "put", "global", "transition_animation_scale", "0"]),
            ("anim3", ["shell", "settings", "put", "global", "animator_duration_scale", "0"]),
            ("props", ["shell", "getprop", "ro.build.version.sdk"]),
            ("abi", ["shell", "getprop", "ro.product.cpu.abi"]),
            ("mem", ["shell", "cat", "/proc/meminfo"]),
            ("devices", ["devices", "-l"]),
            ("wm", ["shell", "wm", "size"]),
        ]:
            r = adb(cmd, timeout=60, env=env)
            r["name"] = name
            out["steps"].append(r)
        mem = [s for s in out["steps"] if s.get("name") == "mem"]
        if mem and mem[0]["stdout"]:
            for line in mem[0]["stdout"].splitlines():
                if line.startswith("MemTotal:"):
                    out["memTotal"] = line.strip()
    out["emulatorRunning"] = emulator.poll() is None
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "booted": out["booted"],
        "emulatorPid": out["emulatorPid"],
        "emulatorRunning": out["emulatorRunning"],
        "memTotal": out.get("memTotal"),
        "sdk": [s for s in out["steps"] if s.get("name") in ("props", "abi", "wm")],
        "devices": [s.get("stdout") for s in out["steps"] if s.get("name") == "devices"],
        "problems": out["problems"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if out["booted"] and not out["problems"] else 1)


if __name__ == "__main__":
    main()
