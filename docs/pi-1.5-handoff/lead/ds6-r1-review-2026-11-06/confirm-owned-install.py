"""Confirm only the user-approved USB install dialog, using a new layout before tapping."""
import json
import os
import re
import subprocess
import time
import uuid
from pathlib import Path

base = Path(__file__).resolve().parent
folder = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-install-confirm-" + uuid.uuid4().hex)
folder.mkdir()
adb = "D:/Android/sdk/platform-tools/adb.exe"
serial = "02888C1205441540"
cli = "C:/Users/12648/AppData/AndroidCLI/android.exe"
entry = base.parent / "disk-cleanup-2026-11-06/Use-ProjectTemp.cmd"
argv = [str(entry), "python", "-X", "utf8", "-B", str(base / "install-own-probe.py"),
        "--apk", str(base / "ui-probe-build/pipocket-ui-probe-debug.apk"),
        "--sha256", "7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9",
        "--package", "com.pipocket.pipoc.leadinspect973396fcfbcb.debug"]
record = {"scope": "user explicitly requested continue-install; normal install only", "folder": str(folder), "driver": argv, "samples": [], "taps": []}


def save():
    (folder / "RESULT.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


with (folder / "driver.stdout.txt").open("wb") as so, (folder / "driver.stderr.txt").open("wb") as se:
    driver = subprocess.Popen(argv, stdout=so, stderr=se, stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
    record["driverPid"] = driver.pid
    for attempt in range(12):
        if driver.poll() is not None:
            break
        layout = folder / f"layout-{attempt}.json"
        command = [cli, "--sdk", "D:/Android/sdk", "layout", "--device", serial, "--full", "--flat", "--no-idle", "--output", str(layout)]
        query = subprocess.run(command, capture_output=True, timeout=25)
        (folder / f"layout-{attempt}.stdout.txt").write_bytes(query.stdout)
        (folder / f"layout-{attempt}.stderr.txt").write_bytes(query.stderr)
        sample = {"argv": command, "exit": query.returncode, "layout": str(layout)}
        record["samples"].append(sample)
        save()
        if query.returncode != 0 or not layout.exists():
            continue
        windows = json.loads(layout.read_text(encoding="utf-8"))
        buttons = [node for window in windows if window.get("type") == "APPLICATION"
                   for node in window.get("content", []) if node.get("text") == "继续安装"
                   and "CLICKABLE" in node.get("interactions", []) and not node.get("hidden")]
        sample["continueButtons"] = buttons
        if len(buttons) != 1 or record["taps"]:
            continue
        focus = subprocess.run([adb, "-s", serial, "shell", "dumpsys", "window"], capture_output=True, timeout=10)
        (folder / f"focus-{attempt}.txt").write_bytes(focus.stdout)
        if focus.returncode != 0 or not re.search(rb"mCurrentFocus=Window\{[^\r\n}]*com\.miui\.securitycenter/com\.miui\.permcenter\.install\.AdbInstallActivity", focus.stdout):
            sample["focusRejected"] = True
            continue
        values = [int(x) for x in re.findall(r"\d+", buttons[0]["bounds"])]
        assert len(values) == 4 and values[2] > values[0] and values[3] > values[1]
        x, y = (values[0] + values[2]) // 2, (values[1] + values[3]) // 2
        tap_argv = [adb, "-s", serial, "shell", "input", "tap", str(x), str(y)]
        tapped = subprocess.run(tap_argv, capture_output=True, timeout=10)
        record["taps"].append({"argv": tap_argv, "exit": tapped.returncode, "sourceLayout": str(layout), "sourceNode": buttons[0], "action": "continue install only; no checkbox or policy change"})
        save()
        assert tapped.returncode == 0
        break
    try:
        record["driverExit"] = driver.wait(timeout=120)
    finally:
        save()
print(json.dumps({"folder": str(folder), "driverExit": record.get("driverExit"), "taps": len(record["taps"])}))
raise SystemExit(record.get("driverExit", 1))
