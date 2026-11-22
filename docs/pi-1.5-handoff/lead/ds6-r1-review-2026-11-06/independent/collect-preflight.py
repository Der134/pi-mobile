"""Tablet collection diagnostic; no UI input, launch, install, or server restart.

Run through Run-DS6.cmd with --package <owned-debug-package> --out <new-D-task-dir>.
Exit 0 means machine collection ready, with visual review still required. It is
not a device feature PASS. AndroidCLI lacks package ownership; native XML is
the exact-package oracle. Dart SemanticsOwner remains UNKNOWN.
"""
import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

SERIAL = "02888C1205441540"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROIDCLI = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SDK = r"D:\Android\sdk"
EXPECTED_SIZES = {(3200, 2136), (2136, 3200)}


def run(argv, logdir, name, timeout=60, binary=False):
    logdir.mkdir(parents=True, exist_ok=True)
    out = logdir / (name + (".stdout.png" if binary else ".stdout.txt"))
    err = logdir / (name + ".stderr.txt")
    t0 = time.time()
    timed_out = False
    with out.open("wb") as so, err.open("wb") as se:
        try:
            proc = subprocess.run(argv, stdout=so, stderr=se, timeout=timeout)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            code, timed_out = 124, True
    return {"argv": argv, "exit": code, "timedOut": timed_out,
            "elapsed": round(time.time() - t0, 3),
            "stdout": None if binary else out.read_text(encoding="utf-8", errors="replace"),
            "stderr": err.read_text(encoding="utf-8", errors="replace"),
            "stdoutPath": str(out), "stderrPath": str(err),
            "stdoutSha256": hashlib.sha256(out.read_bytes()).hexdigest(),
            "stderrSha256": hashlib.sha256(err.read_bytes()).hexdigest()}


def focus_package(text):
    values = re.findall(r"mCurrentFocus=Window\{[^\r\n}]*\s([A-Za-z0-9_.]+)/[^\s}]+", text)
    return values[0] if len(values) == 1 else None


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("invalid PNG signature")
    pos, size, ended = 8, None, False
    while pos + 12 <= len(data):
        count = struct.unpack(">I", data[pos:pos + 4])[0]
        tag, end = data[pos + 4:pos + 8], pos + 12 + count
        if end > len(data):
            raise ValueError("truncated PNG chunk")
        payload = data[pos + 8:pos + 8 + count]
        crc = struct.unpack(">I", data[pos + 8 + count:end])[0]
        if zlib.crc32(tag + payload) & 0xffffffff != crc:
            raise ValueError("PNG CRC mismatch")
        if pos == 8:
            if tag != b"IHDR" or count != 13:
                raise ValueError("missing PNG IHDR")
            size = tuple(struct.unpack(">II", payload[:8]))
        if tag == b"IEND":
            ended = count == 0 and end == len(data)
            break
        pos = end
    if not ended or not size or min(size) <= 0:
        raise ValueError("incomplete PNG")
    return size


def xml_facts(text, package):
    root = ET.fromstring(text)
    nodes = [n for n in root.iter("node") if n.get("package") == package]
    labels = {n.get(k, "") for n in nodes for k in ("text", "content-desc")}
    nav = sorted(labels & {"引擎", "会话", "聊天", "设置"})
    return {"package": package, "appNodes": len(nodes),
            "hasComposer": any(n.get("class") == "android.widget.EditText" for n in nodes),
            "hasSend": "发送" in labels, "navLabels": nav}


def collection_checks(facts, package, before, after, screenshot, commands_ok):
    return {"allCommandsExitZero": commands_ok,
            "foregroundBefore": before == package,
            "foregroundAfter": after == package,
            "exactPackageNodeCount": facts.get("appNodes", 0) >= 8,
            "composer": facts.get("hasComposer") is True,
            "send": facts.get("hasSend") is True,
            "navigation": len(facts.get("navLabels", [])) >= 2,
            "screenshot": screenshot.get("valid") is True,
            "screenshotSize": tuple(screenshot.get("size", [])) in EXPECTED_SIZES}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+", a.package):
        ap.error("--package must be the exact owned debug package")
    out = Path(a.out).resolve()
    workspace = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]).resolve()
    if out == workspace or not out.is_relative_to(workspace) or out.exists():
        ap.error("--out must be a new path inside the project's D workspace")
    out.mkdir(parents=True)
    logs, nonce = out / "logs", uuid.uuid4().hex
    rec = {"startedLocal": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "serial": SERIAL,
           "package": a.package, "out": str(out), "nonce": nonce, "commands": {},
           "dartSemanticsOwner": {"status": "UNKNOWN", "missing": "same-run Dart semantics capture"},
           "visualReview": {"status": "PENDING", "mustBind": "nonce, screenshot path and SHA256"}}

    def command(name, argv, timeout=60, binary=False):
        result = run(argv, logs, name, timeout, binary)
        result["nonce"] = nonce
        rec["commands"][name] = result
        return result

    def finish(result, code):
        rec["result"], rec["finishedLocal"] = result, time.strftime("%Y-%m-%dT%H:%M:%S%z")
        (out / "preflight.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"result": result, "nonce": nonce, "out": str(out)}, ensure_ascii=False))
        return code

    dev = command("01-devices", [ADB, "devices", "-l"])
    online = any(len(v := line.split()) >= 2 and v[0] == SERIAL and v[1] == "device"
                 for line in dev["stdout"].splitlines())
    if dev["exit"] != 0 or not online:
        return finish("BLOCKED_DEVICE", 4)
    pre = command("02-focus-before", [ADB, "-s", SERIAL, "shell", "dumpsys", "window"])
    before = focus_package(pre["stdout"])
    rec["foregroundBefore"] = before
    if pre["exit"] != 0 or before != a.package:
        return finish("BLOCKED_FOREGROUND_BEFORE", 4)
    for name, args in {
            "03-wm-size": ["wm", "size"], "04-wm-density": ["wm", "density"],
            "05-window-displays": ["dumpsys", "window", "displays"],
            "06-activities": ["dumpsys", "activity", "activities"],
            "07-accessibility": ["dumpsys", "accessibility"],
            "08-a11y-enabled": ["settings", "get", "secure", "accessibility_enabled"],
            "09-a11y-services": ["settings", "get", "secure", "enabled_accessibility_services"]}.items():
        command(name, [ADB, "-s", SERIAL, "shell", *args])
    remote = "/data/local/tmp/ds6-preflight-" + nonce + ".xml"
    try:
        command("10-uiautomator-dump", [ADB, "-s", SERIAL, "shell", "uiautomator", "dump", remote], 90)
        cat = command("11-uiautomator-cat", [ADB, "-s", SERIAL, "shell", "cat", remote])
        try:
            rec["uiautomatorFacts"] = xml_facts(cat["stdout"], a.package)
        except ET.ParseError as exc:
            rec["uiautomatorFacts"] = {"parseError": str(exc)}
    finally:
        command("12-uiautomator-cleanup", [ADB, "-s", SERIAL, "shell", "rm", "-f", remote])
    cli = out / "layout-cli.json"
    command("13-androidcli-layout", [ANDROIDCLI, "--sdk", SDK, "layout", "--device", SERIAL,
                                    "--full", "--flat", "--output", str(cli)], 90)
    rec["androidCliFacts"] = {"ownership": "UNKNOWN", "gateSource": False, "captured": False,
                              "reason": "archived AndroidCLI format has no package field"}
    if cli.exists():
        rec["androidCliFacts"].update({"path": str(cli), "sha256": hashlib.sha256(cli.read_bytes()).hexdigest()})
        try:
            rec["androidCliFacts"]["captured"] = isinstance(json.loads(cli.read_text(encoding="utf-8")), list)
        except json.JSONDecodeError as exc:
            rec["androidCliFacts"]["parseError"] = str(exc)
    shot = command("14-screencap", [ADB, "-s", SERIAL, "exec-out", "screencap", "-p"], 120, True)
    screen = {"nonce": nonce, "path": shot["stdoutPath"], "sha256": shot["stdoutSha256"], "valid": False}
    if shot["exit"] == 0:
        try:
            screen.update({"valid": True, "size": list(png_size(Path(shot["stdoutPath"]).read_bytes()))})
        except ValueError as exc:
            screen["error"] = str(exc)
    rec["screenshot"] = screen
    post = command("15-focus-after", [ADB, "-s", SERIAL, "shell", "dumpsys", "window"])
    after = focus_package(post["stdout"])
    rec["foregroundAfter"] = after
    checks = collection_checks(rec["uiautomatorFacts"], a.package, before, after, screen,
                               all(x["exit"] == 0 for x in rec["commands"].values()))
    checks["androidCliCapture"] = rec["androidCliFacts"]["captured"]
    rec["collectionChecks"] = checks
    return finish("MACHINE_READY_VISUAL_PENDING" if all(checks.values()) else "COLLECTION_BLOCKED",
                  0 if all(checks.values()) else 4)


if __name__ == "__main__":
    raise SystemExit(main())
