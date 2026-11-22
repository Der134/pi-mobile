#!/usr/bin/env python
"""P8-8: compact live device/engine check after session resume.

Read-only: devices, engine process cmdline, marker, extensions, events file, engine log,
UI status. Writes checks/P8-device-check.json.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SDK = r"D:\Android\sdk"
ADB = os.path.join(SDK, "platform-tools", "adb.exe")
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
OUT = os.path.join(ROOT, "checks", "P8-device-check.json")
REMOTE = "/sdcard/ds2r4"
DEV = os.path.join(ROOT, "work", "device")


def adb(args, timeout=120):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return {"exit": cp.returncode,
            "stdout": cp.stdout.decode("utf-8", "replace"),
            "stderr": cp.stderr.decode("utf-8", "replace")}


def sh(cmd, timeout=120):
    return adb(["shell", cmd], timeout=timeout)


def run_as(cmd, timeout=120):
    return sh("run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'")), timeout=timeout)


def main():
    out = {"serial": SERIAL, "package": PKG}
    out["devices"] = adb(["devices", "-l"], timeout=60)["stdout"]
    ps = sh("ps -A -o PID,PPID,ARGS", timeout=60)["stdout"]
    out["psNode"] = [l.strip() for l in ps.splitlines() if "ndk_translation" in l][:10]
    out["pidof"] = sh("pidof %s" % PKG, timeout=60)["stdout"].strip()
    out["engineActive"] = run_as("cat files/engine_active 2>/dev/null || echo NO")["stdout"]
    out["assetsMarker"] = run_as("cat files/.engine-assets-active.json 2>/dev/null || echo NO")["stdout"]
    out["extensions"] = run_as("ls -la files/pihome/extensions 2>/dev/null || echo NONE")["stdout"]
    out["eventsLineCount"] = run_as("wc -l files/device-events.jsonl 2>/dev/null || echo NOEVENTS")["stdout"]
    out["eventsTail"] = run_as("tail -3 files/device-events.jsonl 2>/dev/null || echo NOEVENTS")["stdout"][-4000:]
    out["engineLog"] = run_as("cat files/logs/engine-2026-11-06.log 2>/dev/null | tail -200")["stdout"][-16000:]
    out["logLines"] = len(out["engineLog"].splitlines())
    out["pihomeSessions"] = run_as("find files/pihome/sessions -type f 2>/dev/null | head -10 || echo NONE")["stdout"]
    out["engineLastMod"] = run_as("ls -la files/logs/ files/device-events.jsonl 2>/dev/null")["stdout"]
    # UI status through a fresh dump
    os.makedirs(DEV, exist_ok=True)
    sh("mkdir -p " + REMOTE, timeout=60)
    sh("uiautomator dump %s/resume.xml" % REMOTE, timeout=120)
    local = os.path.join(DEV, "resume.xml")
    adb(["pull", "%s/resume.xml" % REMOTE, local], timeout=180)
    descs = []
    if os.path.exists(local):
        text = open(local, "r", encoding="utf-8", errors="replace").read()
        for m in re.finditer(r'content-desc="([^"]*)"', text):
            if m.group(1):
                descs.append(m.group(1))
    out["uiDescs"] = descs[:30]
    out["screenshotNote"] = "see checks/P8-device-check.json; screenshots taken by feature scripts"
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "devices": out["devices"],
        "psNode": out["psNode"],
        "pidof": out["pidof"],
        "engineActive": out["engineActive"],
        "extensions": out["extensions"],
        "eventsLineCount": out["eventsLineCount"],
        "eventsTail": out["eventsTail"],
        "engineLog": out["engineLog"][-6000:],
        "logLines": out["logLines"],
        "pihomeSessions": out["pihomeSessions"],
        "uiDescs": out["uiDescs"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
