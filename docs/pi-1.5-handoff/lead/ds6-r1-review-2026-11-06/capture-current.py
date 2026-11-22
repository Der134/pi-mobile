"""Read current tablet focus and one binary screenshot; never input or launch."""
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

root = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / "lead-tablet-visual"
root.mkdir(exist_ok=True)
stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
folder = root / stamp
folder.mkdir()
adb = "D:/Android/sdk/platform-tools/adb.exe"
serial = "02888C1205441540"
records = []
for name, args in (("window", ["shell", "dumpsys", "window"]), ("screen", ["exec-out", "screencap", "-p"])):
    argv = [adb, "-s", serial, *args]
    result = subprocess.run(argv, capture_output=True, timeout=30)
    file = folder / (name + (".png" if name == "screen" else ".txt"))
    file.write_bytes(result.stdout)
    (folder / (name + ".stderr.txt")).write_bytes(result.stderr)
    records.append({"argv": argv, "exit": result.returncode, "file": str(file)})
    assert result.returncode == 0
(folder / "RECORD.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"folder": str(folder), "screenshot": str(folder / "screen.png"), "focus": [line for line in (folder / "window.txt").read_text(encoding="utf-8").splitlines() if "mCurrentFocus=" in line]}, ensure_ascii=False))
