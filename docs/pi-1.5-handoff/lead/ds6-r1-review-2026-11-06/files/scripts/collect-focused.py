"""Owned tablet collection through focused-window inference; never inputs or launches.

AndroidCLI JSON has no package/window-id field. This entry correlates its unique
active, focused application window with native owner/frame/focus observations.
Exit 0 is READY_VISUAL_PENDING, never a feature or device PASS. The previous
native XML failure remains a separately bound diagnostic, not a required probe.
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
import zlib
from pathlib import Path

SERIAL = "02888C1205441540"
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
ANDROIDCLI = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
SDK = r"D:\Android\sdk"
EXPECTED_SIZES = {(3200, 2136), (2136, 3200)}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(argv, logdir, name, timeout=60, binary=False):
    logdir.mkdir(parents=True, exist_ok=True)
    out = logdir / (name + (".stdout.png" if binary else ".stdout.txt"))
    err = logdir / (name + ".stderr.txt")
    started = time.time()
    with out.open("wb") as so, err.open("wb") as se:
        try:
            code = subprocess.run(argv, stdout=so, stderr=se, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            code = 124
    return {"argv": argv, "exit": code, "elapsed": round(time.time() - started, 3),
            "stdout": None if binary else out.read_text(encoding="utf8", errors="replace"),
            "stdoutPath": str(out), "stderrPath": str(err),
            "stdoutSha256": sha(out.read_bytes()), "stderrSha256": sha(err.read_bytes())}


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
        if (zlib.crc32(tag + payload) & 0xffffffff) != struct.unpack(">I", data[pos + 8 + count:end])[0]:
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


def focus(text):
    found = re.findall(r"^\s*mCurrentFocus=Window\{([0-9a-f]+) u(\d+) ([^\s}]+)\}", text, re.M)
    if len(found) != 1 or "/" not in found[0][2]:
        return None
    token, user, component = found[0]
    return {"token": token, "user": int(user), "component": component, "package": component.split("/", 1)[0]}


def bounds(text):
    match = re.fullmatch(r"\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]", text or "")
    return list(map(int, match.groups())) if match else None


def native_window(text, wanted):
    if wanted is None:
        return None
    heads = list(re.finditer(r"^\s*Window #\d+ Window\{([0-9a-f]+) u(\d+) ([^\s}]+)\}:\s*$", text, re.M))
    matches = []
    for i, head in enumerate(heads):
        if (head[1], int(head[2]), head[3]) != (wanted["token"], wanted["user"], wanted["component"]):
            continue
        block = text[head.start():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        owner = re.search(r"^\s*mOwnerUid=(\d+)[^\r\n]*\bpackage=([^\s]+)", block, re.M)
        frame = re.findall(r"^\s*Frames:[^\r\n]*\bframe=(\[-?\d+,-?\d+\]\[-?\d+,-?\d+\])", block, re.M)
        display = re.findall(r"^\s*mDisplayId=(\d+)\b", block, re.M)
        if owner and len(frame) == 1 and len(display) == 1:
            matches.append({"ownerUid": int(owner[1]), "ownerPackage": owner[2], "frame": bounds(frame[0]),
                            "display": int(display[0]), "isVisible": bool(re.search(r"^\s*isVisible=true\s*$", block, re.M)),
                            "isOnScreen": bool(re.search(r"^\s*isOnScreen=true\s*$", block, re.M)),
                            "blockSha256": sha(block.encode("utf8"))})
    return matches[0] if len(matches) == 1 else None


def evaluate_binding(package, before_text, after_text, windows_before, windows_after, layout, image, required_exits):
    pre, post = focus(before_text), focus(after_text)
    win_pre, win_post = native_window(windows_before, pre), native_window(windows_after, post)
    apps = [w for w in layout if isinstance(w, dict) and w.get("type") == "APPLICATION"
            and w.get("active") is True and w.get("focused") is True] if isinstance(layout, list) else []
    cli = apps[0] if len(apps) == 1 else {}
    content = cli.get("content") or []
    nodes = [n for n in content if isinstance(n, dict)] if isinstance(content, list) else []
    labels = {n.get(k, "") for n in nodes for k in ("text", "content-desc")}
    nav = sorted(labels & {"引擎", "会话", "聊天", "设置"})
    facts = {"appNodes": len(nodes), "hasComposer": any(n.get("class") == "android.widget.EditText" for n in nodes),
             "hasSend": "发送" in labels, "navigation": nav}
    try:
        size = list(png_size(image))
        image_error = None
    except ValueError as exc:
        size, image_error = [], str(exc)
    frame = [0, 0, *size] if len(size) == 2 else None
    checks = {
        "requiredCommandsExitZero": bool(required_exits) and all(x == 0 for x in required_exits),
        "foregroundBeforeExactPackage": pre is not None and pre["package"] == package,
        "foregroundAfterExactPackage": post is not None and post["package"] == package,
        "sameFocusTokenUserComponent": pre is not None and pre == post,
        "nativeOwnerBefore": win_pre is not None and win_pre["ownerPackage"] == package,
        "nativeOwnerAfter": win_post is not None and win_post["ownerPackage"] == package,
        "sameNativeOwnerUid": win_pre is not None and win_post is not None and win_pre["ownerUid"] == win_post["ownerUid"],
        "nativeWindowVisible": all(w is not None and w["isVisible"] and w["isOnScreen"] for w in (win_pre, win_post)),
        "nativeDisplayZero": all(w is not None and w["display"] == 0 for w in (win_pre, win_post)),
        "singleActiveFocusedApplication": len(apps) == 1,
        "targetTitle": cli.get("window-title") == "PiPocket",
        "nativeFramesStableAndMatchPng": frame is not None and all(w is not None and w["frame"] == frame for w in (win_pre, win_post)),
        "cliBoundsMatchNativeFrameAndPng": frame is not None and bounds(cli.get("bounds")) == frame,
        "expectedPhysicalScreenshotSize": tuple(size) in EXPECTED_SIZES,
        "pngValid": image_error is None,
        "nodeCountAtLeastEight": facts["appNodes"] >= 8,
        "composer": facts["hasComposer"], "send": facts["hasSend"], "navigation": len(nav) >= 2,
    }
    return {"bindingMethod": "BOUND_BY_FOCUSED_WINDOW_INFERENCE", "nodePackageField": "NOT_AVAILABLE_IN_ANDROIDCLI_JSON",
            "beforeFocus": pre, "afterFocus": post, "nativeBefore": win_pre, "nativeAfter": win_post,
            "selectedWindow": {"title": cli.get("window-title"), "bounds": cli.get("bounds"), **facts},
            "screenshotSize": size, "imageError": image_error, "checks": checks,
            "machineReady": all(checks.values())}


def installed_path(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) != 1 or not re.fullmatch(r"package:/data/app/[A-Za-z0-9_~./+=-]+/base\.apk", lines[0]):
        return None
    path = lines[0][len("package:"):]
    return path if ".." not in path.split("/") else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True)
    ap.add_argument("--expect-apk-sha256", required=True)
    ap.add_argument("--native-diagnostic", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+", a.package) or not re.fullmatch(r"[0-9a-fA-F]{64}", a.expect_apk_sha256):
        ap.error("exact owned package and frozen APK SHA256 required")
    prior_path = Path(a.native_diagnostic).resolve()
    prior_bytes = prior_path.read_bytes()
    prior = json.loads(prior_bytes)
    out, workspace = Path(a.out).resolve(), Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]).resolve()
    if out == workspace or not out.is_relative_to(workspace) or out.exists():
        ap.error("--out must be a new path in the project's D workspace")
    out.mkdir(parents=True)
    nonce, logs = uuid.uuid4().hex, out / "logs"
    rec = {"nonce": nonce, "serial": SERIAL, "package": a.package, "startedLocal": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "expectedApkSha256": a.expect_apk_sha256.lower(), "commands": {},
           "nativeXml": {"status": "UNKNOWN_FOR_CURRENT_RUN", "notExecuted": True, "previousReport": str(prior_path),
                         "previousReportSha256": sha(prior_bytes), "previousPackage": prior.get("package"),
                         "previousExits": {k: v.get("exit") for k, v in prior.get("commands", {}).items() if "uiautomator" in k},
                         "note": "archive diagnostic only; not a mandatory oracle or current successful XML observation"},
           "dartSemantics": {"status": "NOT_COLLECTED_BY_THIS_ENTRY", "evidence": "separate same-package/PID evidence required"},
           "visualReview": {"status": "PENDING", "mustBind": "nonce, exact screenshot path and SHA256"}}
    def command(name, argv, timeout=60, binary=False):
        row = run(argv, logs, name, timeout, binary)
        row["nonce"] = nonce
        rec["commands"][name] = row
        return row
    def finish(status, code):
        rec["result"], rec["finishedLocal"] = status, time.strftime("%Y-%m-%dT%H:%M:%S%z")
        (out / "focused-collection.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf8")
        print(json.dumps({"result": status, "out": str(out), "nonce": nonce}, ensure_ascii=False))
        return code
    dev = command("01-devices", [ADB, "devices", "-l"])
    if dev["exit"] != 0 or not any(len(v := s.split()) > 1 and v[:2] == [SERIAL, "device"] for s in dev["stdout"].splitlines()):
        return finish("BLOCKED_DEVICE", 4)
    pre = command("02-focus-before", [ADB, "-s", SERIAL, "shell", "dumpsys", "window"])
    pre_focus = focus(pre["stdout"])
    if pre["exit"] != 0 or not pre_focus or pre_focus["package"] != a.package:
        return finish("BLOCKED_FOREGROUND_BEFORE", 4)
    windows_before = command("03-native-windows-before", [ADB, "-s", SERIAL, "shell", "dumpsys", "window", "-a", "windows"])
    pm_before = command("04-installed-path-before", [ADB, "-s", SERIAL, "shell", "pm", "path", a.package])
    remote_apk = installed_path(pm_before["stdout"])
    if pm_before["exit"] != 0 or remote_apk is None:
        return finish("BLOCKED_INSTALLED_IDENTITY", 4)
    pulled = out / "installed-base.apk"
    pulled_cmd = command("05-pull-installed-base", [ADB, "-s", SERIAL, "pull", remote_apk, str(pulled)], 180)
    rec["installedApk"] = {"remotePath": remote_apk, "localPath": str(pulled),
                           "sha256": sha(pulled.read_bytes()) if pulled.exists() else None}
    if pulled_cmd["exit"] != 0 or rec["installedApk"]["sha256"] != a.expect_apk_sha256.lower():
        return finish("BLOCKED_APK_HASH", 4)
    layout_path = out / "layout-cli.json"
    command("06-androidcli-layout", [ANDROIDCLI, "--sdk", SDK, "layout", "--device", SERIAL, "--full", "--flat", "--output", str(layout_path)], 90)
    try:
        layout_bytes = layout_path.read_bytes()
        layout = json.loads(layout_bytes)
        rec["layout"] = {"path": str(layout_path), "sha256": sha(layout_bytes)}
    except (OSError, json.JSONDecodeError) as exc:
        rec["layout"] = {"error": str(exc)}
        return finish("BLOCKED_LAYOUT", 4)
    shot = command("07-screenshot", [ADB, "-s", SERIAL, "exec-out", "screencap", "-p"], 120, True)
    image = Path(shot["stdoutPath"]).read_bytes()
    rec["screenshot"] = {"nonce": nonce, "path": shot["stdoutPath"], "sha256": sha(image), "bytes": len(image)}
    windows_after = command("08-native-windows-after", [ADB, "-s", SERIAL, "shell", "dumpsys", "window", "-a", "windows"])
    pm_after = command("09-installed-path-after", [ADB, "-s", SERIAL, "shell", "pm", "path", a.package])
    post = command("10-focus-after", [ADB, "-s", SERIAL, "shell", "dumpsys", "window"])
    binding = evaluate_binding(a.package, pre["stdout"], post["stdout"], windows_before["stdout"], windows_after["stdout"],
                               layout, image, [r["exit"] for r in rec["commands"].values()])
    binding["checks"]["installedPathStable"] = installed_path(pm_after["stdout"]) == remote_apk
    binding["checks"]["installedReadbackHashStable"] = pulled.is_file() and sha(pulled.read_bytes()) == a.expect_apk_sha256.lower()
    binding["checks"]["layoutBytesStable"] = layout_path.is_file() and sha(layout_path.read_bytes()) == rec["layout"]["sha256"]
    binding["checks"]["screenshotBytesStable"] = Path(shot["stdoutPath"]).is_file() and sha(Path(shot["stdoutPath"]).read_bytes()) == rec["screenshot"]["sha256"]
    binding["machineReady"] = all(binding["checks"].values())
    rec["binding"] = binding
    return finish("READY_VISUAL_PENDING" if binding["machineReady"] else "COLLECTION_BLOCKED", 0 if binding["machineReady"] else 4)


if __name__ == "__main__":
    raise SystemExit(main())
