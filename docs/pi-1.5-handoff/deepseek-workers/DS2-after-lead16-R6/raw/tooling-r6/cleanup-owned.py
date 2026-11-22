#!/usr/bin/env python
"""P11 cleanup: stop only this worker's own dedicated emulator and record evidence.

The task root and its AVD data image are intentionally retained for review (temporary
files are cleaned only after durable delivery is verified by the leader). No other
device/ADB/shared process is touched.
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
SDK = r"D:\Android\sdk"
ADB = os.path.join(SDK, "platform-tools", "adb.exe")
SERIAL = "emulator-5608"
OUT = os.path.join(ROOT, "checks", "P11-cleanup.json")


def adb(args, timeout=120):
    cp = subprocess.run([ADB, "-s", SERIAL] + args, stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return {"exit": cp.returncode,
            "stdout": cp.stdout.decode("utf-8", "replace")[-2000:],
            "stderr": cp.stderr.decode("utf-8", "replace")[-1000:]}


def main():
    out = {"serial": SERIAL, "scope": "own dedicated emulator only; task root retained"}
    out["devicesBefore"] = adb(["devices", "-l"])["stdout"]
    out["kill"] = adb(["emu", "kill"])
    gone = False
    for _ in range(30):
        time.sleep(2)
        devices = adb(["devices", "-l"])["stdout"]
        if SERIAL not in devices:
            gone = True
            break
    out["devicesAfter"] = adb(["devices", "-l"])["stdout"]
    out["emulatorGone"] = gone
    out["taskRootRetained"] = ROOT
    out["avdDataRetained"] = os.path.join(ROOT, "work", "avd", "ds2r4.avd")
    out["didNotTouch"] = ["emulator-5606/other worker devices", "shared ADB server",
                          "F: sealed inputs", "other TMP roots"]
    out["ok"] = gone
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    sys.exit(0 if gone else 1)


if __name__ == "__main__":
    main()
