"""One bounded alternate native dump plus narrow automation logs; no UI input."""
import json
import os
import subprocess
import uuid
from pathlib import Path

folder = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-uia-diagnostic-" + uuid.uuid4().hex)
folder.mkdir()
adb = "D:/Android/sdk/platform-tools/adb.exe"
serial = "02888C1205441540"
remote = "/data/local/tmp/" + folder.name + ".xml"
commands = [
    ("compressed-dump", [adb, "-s", serial, "shell", "uiautomator", "dump", "--compressed", remote]),
    ("read-dump", [adb, "-s", serial, "shell", "cat", remote]),
    ("remove-own-dump", [adb, "-s", serial, "shell", "rm", "-f", remote]),
    ("automation-logs", [adb, "-s", serial, "logcat", "-d", "-v", "brief", "-t", "400", "UiAutomation:V", "UiAutomationConnection:V", "UiAutomationManager:V", "*:S"]),
]
records = []
for name, argv in commands:
    result = subprocess.run(argv, capture_output=True, timeout=40)
    (folder / (name + ".stdout.txt")).write_bytes(result.stdout)
    (folder / (name + ".stderr.txt")).write_bytes(result.stderr)
    records.append({"name": name, "argv": argv, "exit": result.returncode})
(folder / "RESULT.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"folder": str(folder), "commands": records}))
