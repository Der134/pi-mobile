import json
from pathlib import Path
import re
import struct
import subprocess
import time
import xml.etree.ElementTree as ET

adb = r"D:\Android\sdk\platform-tools\adb.exe"
serial = "02888C1205441540"
apk = r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\trace-build\app\build\app\outputs\flutter-apk\app-debug.apk"
out = Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\trace-build")
remote = "/sdcard/lead-r8-install-window.xml"
records = []


def call(*args, timeout=10):
    return subprocess.run([adb, "-s", serial, *args], capture_output=True, timeout=timeout,
                          creationflags=subprocess.CREATE_NO_WINDOW)


proc = subprocess.Popen([adb, "-s", serial, "install", "-r", apk], stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
deadline = time.monotonic() + 90
last_focus = None
index = 0
while proc.poll() is None and time.monotonic() < deadline:
    focus = call("shell", "dumpsys", "window")
    line = next((x for x in focus.stdout.decode(errors="replace").splitlines()
                 if "mCurrentFocus=" in x), "")
    if line != last_focus:
        records.append({"focus": line, "at": time.time()})
        print("focus", line, flush=True)
        last_focus = line
    if any(x in line.lower() for x in ("packageinstaller", "securitycenter", "permissioncontroller")):
        png = call("exec-out", "screencap", "-p", timeout=20)
        if png.returncode or png.stdout[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", png.stdout[16:24]) != (2136, 3200):
            raise RuntimeError("unexpected screenshot or dimensions")
        index += 1
        (out / f"tablet-install-watch-{index}.png").write_bytes(png.stdout)
        dump = call("shell", "uiautomator", "dump", remote, timeout=20)
        xml = call("exec-out", "cat", remote, timeout=20)
        if dump.returncode or xml.returncode:
            records.append({"dumpExit": dump.returncode, "readExit": xml.returncode})
            time.sleep(1)
            continue
        (out / f"tablet-install-watch-{index}.xml").write_bytes(xml.stdout)
        tree = ET.fromstring(xml.stdout)
        texts = " ".join((n.attrib.get("text", "") + " " + n.attrib.get("content-desc", ""))
                         for n in tree.iter("node"))
        records.append({"dialogText": texts[:1000]})
        targets = [n for n in tree.iter("node") if n.attrib.get("text", "").strip() == "继续安装"
                   and n.attrib.get("clickable") == "true" and n.attrib.get("enabled") == "true"]
        if len(targets) == 1 and ("安装" in texts or "PiPocket" in texts):
            coords = re.findall(r"\d+", targets[0].attrib.get("bounds", ""))
            if len(coords) != 4:
                raise RuntimeError("invalid install button bounds")
            x1, y1, x2, y2 = map(int, coords)
            current = call("shell", "dumpsys", "window").stdout.decode(errors="replace")
            if line not in current:
                raise RuntimeError("foreground changed before install tap")
            x, y = (x1 + x2) // 2, (y1 + y2) // 2
            tapped = call("shell", "input", "tap", str(x), str(y))
            if tapped.returncode:
                raise RuntimeError("install tap failed")
            records.append({"tap": "继续安装", "x": x, "y": y})
            print("tapped 继续安装", x, y, flush=True)
            time.sleep(1)
    time.sleep(0.5)

if proc.poll() is None:
    proc.terminate()
    records.append({"timeout": True})
stdout, stderr = proc.communicate(timeout=15)
records.append({"exit": proc.returncode, "stdout": stdout.decode(errors="replace"),
                "stderr": stderr.decode(errors="replace")})
cleanup = call("shell", "rm", "-f", remote)
records.append({"ownUiDumpCleanupExit": cleanup.returncode})
(out / "tablet-install-watch.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(records[-2:], ensure_ascii=False), flush=True)
