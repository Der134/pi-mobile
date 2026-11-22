"""Start one owned installation so the leader can observe its confirmation dialog."""
import json
import os
import subprocess
import uuid
from pathlib import Path

base = Path(__file__).resolve().parent
entry = base.parent / "disk-cleanup-2026-11-06/Use-ProjectTemp.cmd"
folder = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-install-monitor-" + uuid.uuid4().hex)
folder.mkdir()
argv = [str(entry), "python", "-X", "utf8", "-B", str(base / "install-own-probe.py"),
        "--apk", str(base / "ui-probe-build/pipocket-ui-probe-debug.apk"),
        "--sha256", "7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9",
        "--package", "com.pipocket.pipoc.leadinspect973396fcfbcb.debug"]
with (folder / "driver.stdout.txt").open("wb") as stdout, (folder / "driver.stderr.txt").open("wb") as stderr:
    process = subprocess.Popen(argv, stdout=stdout, stderr=stderr, stdin=subprocess.DEVNULL,
                               creationflags=subprocess.CREATE_NO_WINDOW)
record = {"pid": process.pid, "argv": argv, "folder": str(folder),
          "scope": "one new-package normal install; observe and confirm manually; no bypass flags"}
(folder / "START.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print(json.dumps(record))
