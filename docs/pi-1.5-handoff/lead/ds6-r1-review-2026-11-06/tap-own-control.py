"""Tap one exact control in the fresh layout of this owned UI probe, then capture."""
import argparse
import json
import os
import re
import subprocess
import uuid
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--label", required=True, choices=["引擎", "聊天", "安装引擎资产", "启动引擎", "停止引擎", "允许"])
args = parser.parse_args()
pkg = "com.pipocket.pipoc.leadinspect973396fcfbcb.debug"
adb = "D:/Android/sdk/platform-tools/adb.exe"
serial = "02888C1205441540"
folder = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-ui-action-" + uuid.uuid4().hex)
folder.mkdir()
records = []


def run(name, argv):
    result = subprocess.run(argv, capture_output=True, timeout=30)
    (folder / (name + (".png" if name == "screenshot" else ".stdout.txt"))).write_bytes(result.stdout)
    (folder / (name + ".stderr.txt")).write_bytes(result.stderr)
    records.append({"name": name, "argv": argv, "exit": result.returncode})
    (folder / "COMMANDS.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert result.returncode == 0, (name, result.returncode)
    return result.stdout.decode("utf-8", errors="replace")


def focus(name):
    text = run(name, [adb, "-s", serial, "shell", "dumpsys", "window"])
    hits = re.findall(r"mCurrentFocus=Window\{([^ }]+) u\d+ ([A-Za-z0-9_.]+)/([^\s}]+)", text)
    assert len(hits) == 1 and hits[0][1] == pkg, "foreign or ambiguous foreground: zero input"
    return hits[0]


before = focus("focus-before")
layout = folder / "layout.json"
run("layout", ["C:/Users/12648/AppData/AndroidCLI/android.exe", "--sdk", "D:/Android/sdk", "layout", "--device", serial, "--full", "--flat", "--no-idle", "--output", str(layout)])
windows = json.loads(layout.read_text(encoding="utf-8"))
current = [w for w in windows if w.get("type") == "APPLICATION" and w.get("active") is True and w.get("focused") is True]
assert len(current) == 1
nodes = [node for node in current[0].get("content", [])
         if args.label in [node.get("text"), node.get("content-desc")]
         and "CLICKABLE" in node.get("interactions", []) and not node.get("hidden")]
assert len(nodes) == 1, (args.label, len(nodes))
assert focus("focus-before-tap") == before, "window generation changed: zero input"
values = [int(value) for value in re.findall(r"\d+", nodes[0]["bounds"])]
assert len(values) == 4 and values[0] < values[2] and values[1] < values[3]
x, y = (values[0] + values[2]) // 2, (values[1] + values[3]) // 2
run("tap", [adb, "-s", serial, "shell", "input", "tap", str(x), str(y)])
run("screenshot", [adb, "-s", serial, "exec-out", "screencap", "-p"])
(folder / "ACTION.json").write_text(json.dumps({"label": args.label, "sourceNode": nodes[0], "sourceWindow": before, "package": pkg, "folder": str(folder)}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"folder": str(folder), "screenshot": str(folder / "screenshot.png"), "label": args.label}))
