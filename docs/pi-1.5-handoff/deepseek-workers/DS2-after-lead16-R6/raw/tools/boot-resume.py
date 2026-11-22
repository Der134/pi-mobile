#!/usr/bin/env python
"""P8-9: resume the DS2-R4 dedicated emulator without wiping its data image.

The first boot used -wipe-data for a fresh install; this resume keeps userdata so the
candidate package, installed engine/lens assets and pihome fixtures survive. Only files
inside this DS2 task root's own AVD directory are touched (stale emulator locks).
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
SDK = r"D:\Android\sdk"
WORK = os.path.join(ROOT, "work")
AVD_HOME = os.path.join(WORK, "avd")
ANDROID_USER = os.path.join(WORK, "android-user")
AVD = "ds2r4"
PORT = 5608
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
OUT = os.path.join(ROOT, "checks", "P8-resume-boot.json")
LOG = os.path.join(ROOT, "logs", "emulator-5608-resume.log")


def adb(args, timeout=120, env=None):
    cp = subprocess.run([os.path.join(SDK, "platform-tools", "adb.exe"), "-s", SERIAL] + args,
                        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True, encoding="utf-8",
                        errors="replace", timeout=timeout, env=env)
    return {"exit": cp.returncode, "stdout": cp.stdout[-5000:], "stderr": cp.stderr[-2000:]}


def main():
    out = {"serial": SERIAL, "avd": AVD, "mode": "resume-no-wipe", "steps": [], "problems": []}
    avd_dir = os.path.join(AVD_HOME, AVD + ".avd")
    out["avdDirExists"] = os.path.isdir(avd_dir)
    if not out["avdDirExists"]:
        out["problems"].append("avd-dir-missing")
        print(json.dumps(out, indent=2))
        sys.exit(1)
    # clear only stale lock files inside our own AVD directory
    removed = []
    for name in ("hardware-qemu.ini.lock", "multiinstance.lock"):
        p = os.path.join(avd_dir, name)
        if os.path.exists(p):
            try:
                os.remove(p)
                removed.append(name)
            except OSError as exc:
                out["problems"].append("lock-remove-failed:" + name + ":" + str(exc))
    out["removedLocks"] = removed
    env = {**os.environ, "ANDROID_HOME": SDK, "ANDROID_SDK_ROOT": SDK,
           "ANDROID_AVD_HOME": AVD_HOME, "ANDROID_USER_HOME": ANDROID_USER,
           "TEMP": os.path.join(WORK, "build-temp"),
           "TMP": os.path.join(WORK, "build-temp"),
           "TMPDIR": os.path.join(WORK, "build-temp")}
    os.makedirs(os.path.join(WORK, "build-temp"), exist_ok=True)
    log = open(LOG, "wb")
    creationflags = 0x00000008 | 0x00000200 if os.name == "nt" else 0
    emulator = subprocess.Popen(
        [os.path.join(SDK, "emulator", "emulator.exe"), "-avd", AVD,
         "-port", str(PORT), "-memory", "4096", "-cores", "4",
         "-no-window", "-no-snapshot", "-no-boot-anim",
         "-gpu", "swiftshader_indirect", "-no-audio", "-no-metrics"],
        stdin=subprocess.DEVNULL, stdout=log, stderr=log, env=env,
        creationflags=creationflags)
    out["emulatorPid"] = emulator.pid
    booted = False
    waits = []
    for i in range(90):
        time.sleep(4)
        if emulator.poll() is not None:
            waits.append({"i": i, "result": "emulator-exited", "code": emulator.returncode})
            break
        try:
            p = adb(["shell", "getprop", "sys.boot_completed"], timeout=25, env=env)
        except subprocess.TimeoutExpired:
            waits.append({"i": i, "result": "timeout"})
            continue
        waits.append({"i": i, "exit": p.get("exit"), "value": (p.get("stdout") or "").strip()})
        if (p.get("stdout") or "").strip() == "1":
            booted = True
            break
    out["waits"] = waits
    out["booted"] = booted
    out["emulatorRunning"] = emulator.poll() is None
    if not booted:
        out["problems"].append("boot-timeout")
    else:
        for name, cmd in [
            ("wake", ["shell", "input", "keyevent", "KEYCODE_WAKEUP"]),
            ("dismiss", ["shell", "wm", "dismiss-keyguard"]),
            ("anim1", ["shell", "settings", "put", "global", "window_animation_scale", "0"]),
            ("anim2", ["shell", "settings", "put", "global", "transition_animation_scale", "0"]),
            ("anim3", ["shell", "settings", "put", "global", "animator_duration_scale", "0"]),
            ("devices", ["devices", "-l"]),
            ("pm", ["shell", "pm", "path", PKG]),
            ("files", ["shell", "run-as %s sh -c 'ls files | head -30'" % PKG]),
            ("engineActive", ["shell", "run-as %s sh -c 'cat files/engine_active 2>/dev/null || echo NO'" % PKG]),
            ("lensMarker", ["shell", "run-as %s sh -c 'cat files/pipocket-lens-assets/.installed 2>/dev/null || echo NOMARKER'" % PKG]),
            ("assetsMarker", ["shell", "run-as %s sh -c 'cat files/.engine-assets-active.json 2>/dev/null || echo NO'" % PKG]),
            ("meminfo", ["shell", "cat", "/proc/meminfo"]),
        ]:
            r = adb(cmd, timeout=90, env=env)
            r["name"] = name
            out["steps"].append(r)
        for line in (out.get("steps") and [s for s in out["steps"] if s["name"] == "meminfo"][0]["stdout"].splitlines() or []):
            if line.startswith("MemTotal:"):
                out["memTotal"] = line.strip()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "booted": out["booted"],
        "emulatorPid": out["emulatorPid"],
        "emulatorRunning": out["emulatorRunning"],
        "removedLocks": removed,
        "memTotal": out.get("memTotal"),
        "steps": [{"name": s["name"], "exit": s["exit"], "stdout": s["stdout"][-500:]} for s in out["steps"]],
        "problems": out["problems"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if out["booted"] and not out["problems"] else 1)


if __name__ == "__main__":
    main()
