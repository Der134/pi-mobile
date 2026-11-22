#!/usr/bin/env python
"""P8-6: capture live engine state: process/RSS, engine log, lens debug lines,
App UI state and screenshot. Read-only on device.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
SDK = r"D:\Android\sdk"
ADB = os.path.join(SDK, "platform-tools", "adb.exe")
SERIAL = "emulator-5608"
PKG = "com.pipocket.pipoc.ds2r4.debug"
DEV = os.path.join(ROOT, "work", "device")
OUT = os.path.join(ROOT, "checks", "P8-engine-state.json")
REMOTE = "/sdcard/ds2r4"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def adb(args, timeout=180):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return {"exit": cp.returncode,
            "stdout": cp.stdout.decode("utf-8", "replace"),
            "stderr": cp.stderr.decode("utf-8", "replace")}


def sh(cmd, timeout=180):
    return adb(["shell", cmd], timeout=timeout)


def run_as(cmd, timeout=180):
    return sh("run-as %s sh -c '%s'" % (PKG, cmd.replace("'", "'\"'\"'")), timeout=timeout)


def dump(name):
    sh("mkdir -p " + REMOTE, timeout=60)
    sh("uiautomator dump %s/%s.xml" % (REMOTE, name), timeout=120)
    local = os.path.join(DEV, name + ".xml")
    adb(["pull", "%s/%s.xml" % (REMOTE, name), local], timeout=180)
    if not os.path.exists(local):
        return []
    text = open(local, "r", encoding="utf-8", errors="replace").read()
    nodes = []
    for m in re.finditer(r"<node[^>]*>", text):
        raw = m.group(0)

        def attr(key):
            hit = re.search(key + r'="([^"]*)"', raw)
            return hit.group(1) if hit else ""

        bounds = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', raw)
        nodes.append({"text": attr("text"), "desc": attr("content-desc"),
                      "cls": attr("class"), "hint": attr("hint"),
                      "clickable": 'clickable="true"' in raw,
                      "bounds": [int(x) for x in bounds.groups()] if bounds else None})
    return nodes


def screenshot(name):
    sh("screencap -p %s/%s.png" % (REMOTE, name), timeout=120)
    local = os.path.join(DEV, name + ".png")
    adb(["pull", "%s/%s.png" % (REMOTE, name), local], timeout=180)
    return {"name": name, "path": local,
            "bytes": os.path.getsize(local) if os.path.exists(local) else 0,
            "sha256": sha256_file(local) if os.path.exists(local) else None}


def main():
    os.makedirs(DEV, exist_ok=True)
    out = {"serial": SERIAL, "package": PKG, "problems": []}
    ps = sh("ps -A -o PID,PPID,ARGS", timeout=60).get("stdout") or ""
    engine = []
    for line in ps.splitlines():
        if "cli.js" in line and PKG not in line and "grep" not in line:
            engine.append(line.strip())
        elif "libnode.so" in line and "cli.js" in line:
            engine.append(line.strip())
    out["psEngineLines"] = engine
    out["psNdk"] = [l.strip() for l in ps.splitlines() if "ndk_translation" in l][:10]
    # pick the engine pid from the cmdline with --mode rpc
    pid = None
    for line in engine:
        if "--mode rpc" in line:
            pid = line.split()[0]
            break
    out["enginePid"] = pid
    if pid:
        out["status"] = run_as("cat /proc/%s/status" % pid, timeout=60).get("stdout", "")[-3000:]
        vm = {}
        for line in (out["status"] or "").splitlines():
            if line.startswith(("VmRSS:", "VmHWM:", "VmSize:", "Threads:")):
                key, _, val = line.partition(":")
                vm[key] = val.strip()
        out["vm"] = vm
        out["childEnviron"] = run_as(
            "tr '\\0' '\\n' < /proc/%s/environ 2>/dev/null | grep -E "
            "'^(NODE_OPTIONS|PIPOCKET_LENS_TOOLS_DIR|PIPOCKET_LENS_PACKAGE_ROOT|LD_LIBRARY_PATH)=' || echo NO"
            % pid, timeout=60).get("stdout")
    out["engineLog"] = run_as("cat files/logs/engine-2026-11-06.log 2>/dev/null | tail -300",
                              timeout=120).get("stdout", "")[-20000:]
    out["logLines"] = len((out["engineLog"] or "").splitlines())
    out["lensDebugLines"] = [l for l in (out["engineLog"] or "").splitlines()
                             if "ast-grep" in l or "managed tools" in l or "pi-lens" in l][:60]
    out["events"] = run_as("cat files/device-events.jsonl 2>/dev/null | head -50 || echo NOEVENTS",
                           timeout=60).get("stdout", "")[-6000:]
    nodes = dump("p0-engine-state")
    for attempt in range(3):
        if len(nodes) >= 5:
            break
        time.sleep(4)
        nodes = dump("p0-engine-state")
    out["uiDescs"] = [n["desc"] for n in nodes if n["desc"]][:40]
    out["uiTexts"] = [n["text"] for n in nodes if n["text"]][:40]
    out["screenshot"] = screenshot("s8-engine-live")
    out["devices"] = adb(["devices", "-l"], timeout=60).get("stdout")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "enginePid": pid,
        "vm": out.get("vm"),
        "psEngineLines": out["psEngineLines"][-4:],
        "logLines": out["logLines"],
        "engineLog": out["engineLog"][-8000:],
        "lensDebugLines": out["lensDebugLines"],
        "events": out["events"][:2000],
        "uiDescs": out["uiDescs"],
        "uiTexts": out["uiTexts"],
        "screenshot": out["screenshot"],
        "devices": out["devices"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
