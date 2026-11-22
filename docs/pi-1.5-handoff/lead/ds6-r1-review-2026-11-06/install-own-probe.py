"""Install only a new, hash-bound leader UI probe; never replace an existing package."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

ADB = "D:/Android/sdk/platform-tools/adb.exe"
AAPT = "D:/Android/sdk/build-tools/36.0.0/aapt.exe"
SERIAL = "02888C1205441540"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--package", required=True)
    args = parser.parse_args()
    assert re.fullmatch(r"com\.pipocket\.pipoc\.leadinspect[a-f0-9]+\.debug", args.package)
    assert Path(os.environ["TEMP"]).resolve() == Path("D:/PiAndroidTemp/temp").resolve()
    apk = Path(args.apk).resolve()
    assert sha(apk) == args.sha256
    task = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-tablet-ui-" + uuid.uuid4().hex)
    task.mkdir()
    records = []
    facts = {"scope": "own new UI probe only, phase A", "package": args.package, "serial": SERIAL, "apkSha256": args.sha256, "apk": str(apk), "taskRoot": str(task), "commands": records}

    def save():
        (task / "INSTALL.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def run(name, argv, *, expected=0, timeout=45, input_bytes=None):
        start = datetime.now(timezone.utc).isoformat()
        result = subprocess.run(argv, input=input_bytes, capture_output=True, timeout=timeout)
        (task / (name + ".stdout.txt")).write_bytes(result.stdout)
        (task / (name + ".stderr.txt")).write_bytes(result.stderr)
        records.append({"name": name, "argv": argv, "startedAt": start, "finishedAt": datetime.now(timezone.utc).isoformat(), "exit": result.returncode})
        save()
        assert result.returncode == expected, (name, result.returncode, result.stderr.decode(errors="replace"))
        return result.stdout.decode("utf-8", errors="replace")

    devices = run("devices", [ADB, "devices", "-l"])
    assert any(len(words := line.split()) >= 2 and words[:2] == [SERIAL, "device"] for line in devices.splitlines())
    packages = run("packages-before", [ADB, "-s", SERIAL, "shell", "pm", "list", "packages", args.package])
    assert "package:" + args.package not in packages.splitlines(), "package already exists; refusing any replacement"
    badging = run("badging", [AAPT, "dump", "badging", str(apk)])
    assert f"package: name='{args.package}'" in badging
    activity = re.search(r"launchable-activity: name='([^']+)'", badging)
    assert activity
    facts["activity"] = activity.group(1)
    run("install", [ADB, "-s", SERIAL, "install", "-t", str(apk)], timeout=120)
    run("force-stop-own-new-package", [ADB, "-s", SERIAL, "shell", "am", "force-stop", args.package])
    run("prepare-owner-directory", [ADB, "-s", SERIAL, "shell", "run-as", args.package, "mkdir", "-p", "files"])
    # Plain ASCII owner metadata only; no binary fixture or credentials cross stdin.
    owner = json.dumps({"owner": "leader-ds56-direct", "nonce": task.name, "package": args.package, "apkSha256": args.sha256}, sort_keys=True).encode("ascii")
    run("write-owner", [ADB, "-s", SERIAL, "shell", "run-as", args.package, "tee", "files/leader-ui-owner.json"], input_bytes=owner)
    readback = run("read-owner", [ADB, "-s", SERIAL, "shell", "run-as", args.package, "cat", "files/leader-ui-owner.json"])
    assert json.loads(readback) == json.loads(owner)
    facts["ownerSha256"] = hashlib.sha256(owner).hexdigest()
    remote = run("pm-path", [ADB, "-s", SERIAL, "shell", "pm", "path", args.package]).strip()
    assert remote.startswith("package:") and len(remote.splitlines()) == 1
    run("pull-installed-apk", [ADB, "-s", SERIAL, "pull", remote.removeprefix("package:"), str(task / "installed.apk")], timeout=120)
    facts["installedApkSha256"] = sha(task / "installed.apk")
    assert facts["installedApkSha256"] == args.sha256
    run("start-own-new-package", [ADB, "-s", SERIAL, "shell", "am", "start", "-W", "-n", args.package + "/" + facts["activity"]], timeout=60)
    focus = run("focus-after-start", [ADB, "-s", SERIAL, "shell", "dumpsys", "window"])
    matches = re.findall(r"mCurrentFocus=Window\{[^\r\n}]*\s([A-Za-z0-9_.]+)/[^\s}]+", focus)
    facts["foregroundAfterStart"] = matches[0] if len(matches) == 1 else None
    facts["foregroundMatches"] = facts["foregroundAfterStart"] == args.package
    save()
    assert facts["foregroundMatches"], "foreground mismatch; no taps or input allowed"
    print(json.dumps({"taskRoot": str(task), "package": args.package, "installedSha256": facts["installedApkSha256"], "foregroundMatches": True}))


if __name__ == "__main__":
    main()
