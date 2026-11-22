import json
from pathlib import Path
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROID = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SERIAL = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
OUT = Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b")


def run(args):
    p = subprocess.run(args, capture_output=True, timeout=90)
    if p.returncode:
        raise RuntimeError((args, p.returncode, p.stderr[-500:]))
    return p.stdout


focus = run([ADB, "-s", SERIAL, "shell", "dumpsys window"])
focus_line = next((x for x in focus.decode(errors="replace").splitlines()
                   if "mCurrentFocus=" in x), "")
if PKG not in focus_line:
    raise RuntimeError(f"foreground guard: {focus_line}")

png = run([ADB, "-s", SERIAL, "exec-out", "screencap", "-p"])
if png[:8] != bytes([137, 80, 78, 71, 13, 10, 26, 10]):
    raise RuntimeError("screenshot is not PNG")
width, height = struct.unpack(">II", png[16:24])
if (width, height) not in ((2136, 3200), (3200, 2136)):
    raise RuntimeError(f"screenshot dimensions: {(width, height)}")
(OUT / "tablet-ui-latest.png").write_bytes(png)

nodes = []


def walk(n):
    nodes.append(n)
    for child in n.get("children") or []:
        walk(child)


result = subprocess.CompletedProcess([], 1)
if result.returncode == 0:
    raw = result.stdout
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("gbk")
    start = text.find('[{"window-title"')
    if start < 0:
        raise RuntimeError(f"layout not JSON: {text[:200]}")
    tree = json.loads(text[start:])
    (OUT / "tablet-ui-latest.json").write_bytes(raw[start:])
    for window in tree:
        if window.get("type") == "APPLICATION":
            for item in window.get("content") or []:
                walk(item)
else:
    remote = "/sdcard/probe-lead-r8-window.xml"
    run([ADB, "-s", SERIAL, "shell", "uiautomator", "dump", remote])
    raw = run([ADB, "-s", SERIAL, "exec-out", "cat", remote])
    (OUT / "tablet-ui-latest.xml").write_bytes(raw)
    run([ADB, "-s", SERIAL, "shell", "rm", "-f", remote])
    for item in ET.fromstring(raw).iter("node"):
        attrs = item.attrib
        bounds = attrs.get("bounds", "")
        parts = __import__("re").findall(r"\d+", bounds)
        if len(parts) != 4:
            continue
        x1, y1, x2, y2 = map(int, parts)
        nodes.append({"text": attrs.get("text"),
                      "content-desc": attrs.get("content-desc"),
                      "class": attrs.get("class"),
                      "center": f"[{(x1+x2)//2},{(y1+y2)//2}]",
                      "interactions": ["CLICKABLE"] if attrs.get("clickable") == "true" else []})

needle = sys.argv[1] if len(sys.argv) > 1 else ""
matches = []
for n in nodes:
    label = " ".join(x for x in (n.get("text"), n.get("content-desc"), n.get("hint")) if x)
    if needle == "__edittext__":
        if n.get("class") != "android.widget.EditText":
            continue
    elif needle and needle not in label:
        continue
    if not label and needle != "__edittext__":
        continue
    matches.append({"label": label[:150], "class": n.get("class"),
                    "center": n.get("center"), "interactions": n.get("interactions")})
print(json.dumps({"focus": focus_line, "dimensions": [width, height],
                  "matches": matches[:30]}, ensure_ascii=False, indent=2))

if len(sys.argv) > 2 and sys.argv[2] == "tap":
    exact = [n for n in matches if n["label"] == needle]
    if len(exact) == 1:
        matches = exact
    if len(matches) != 1 or not matches[0]["center"]:
        raise RuntimeError(f"tap requires one target: {len(matches)}")
    if "CLICKABLE" not in (matches[0]["interactions"] or []):
        raise RuntimeError("target is not clickable")
    x, y = (int(v) for v in matches[0]["center"].strip("[]").split(","))
    run([ADB, "-s", SERIAL, "shell", "input", "tap", str(x), str(y)])
    print("tapped", x, y)
