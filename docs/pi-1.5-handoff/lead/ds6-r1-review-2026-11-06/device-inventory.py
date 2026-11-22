"""Current tablet read-only inventory; no input, launch, install, or ADB restart."""
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ADB = "D:/Android/sdk/platform-tools/adb.exe"
SERIAL = "02888C1205441540"
ROOT = Path(__file__).resolve().parent


def main():
    assert Path(os.environ["TEMP"]).resolve() == Path("D:/PiAndroidTemp/temp").resolve()
    out = ROOT / ("device-current-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    out.mkdir()
    records = []

    def run(tag, argv):
        start = datetime.now(timezone.utc).isoformat()
        result = subprocess.run(argv, capture_output=True, timeout=30)
        (out / (tag + ".stdout.txt")).write_bytes(result.stdout)
        (out / (tag + ".stderr.txt")).write_bytes(result.stderr)
        records.append({"name": tag, "argv": argv, "startedAt": start, "exit": result.returncode, "finishedAt": datetime.now(timezone.utc).isoformat()})
        return result.stdout.decode("utf-8", errors="replace") if result.returncode == 0 else ""

    devices = run("devices", [ADB, "devices", "-l"])
    visible = any(len(words := line.split()) >= 2 and words[:2] == [SERIAL, "device"] for line in devices.splitlines())
    if visible:
        for tag, args in (("serial", ["get-serialno"]), ("model", ["shell", "getprop", "ro.product.model"]), ("abi", ["shell", "getprop", "ro.product.cpu.abi"]), ("window", ["shell", "dumpsys", "window"]), ("packages", ["shell", "pm", "list", "packages", "pipocket"])):
            run(tag, [ADB, "-s", SERIAL, *args])
    record = {"scope": "current device identity only", "tabletVisible": visible, "serial": SERIAL, "commands": records, "inputInstallLaunchOrRestart": 0, "env": {key: os.environ.get(key) for key in ("TEMP", "TMP", "TMPDIR")}}
    (out / "RESULT.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(out), "tabletVisible": visible, "devices": devices, "exitCodes": [r["exit"] for r in records]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
