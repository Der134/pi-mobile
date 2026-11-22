#!/usr/bin/env python3
"""DS6 preflight: device identity, package identity, foreground gate, screenshot size gate.

Exit codes: 0 = all gates pass, 3 = gate FAILED (stop, zero input), 2 = input/expect invalid.
DS2 handoff; not executed on any device by DS2.
"""
import argparse
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ds6_common import Blocked, Device, find_adb, load_expect, record, sha256_file


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise Blocked("screenshot is not a PNG: " + path)
    return struct.unpack(">II", head[16:24])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adb")
    ap.add_argument("--serial", required=True)
    ap.add_argument("--package", required=True)
    ap.add_argument("--apk", required=True)
    ap.add_argument("--expect", required=True)
    ap.add_argument("--phase", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dev = None
    result = {"phase": args.phase, "classification": "FACT", "gates": {}, "verdict": None}
    try:
        exp = load_expect(args.expect)
        adb = find_adb(args.adb)
        dev = Device(adb, args.serial, args.package, os.path.dirname(os.path.abspath(args.out)))
        result["adb"] = adb
        result["serial"] = args.serial
        # 1 device identity
        devices = dev.run(["devices"]).stdout.decode("utf-8", "replace")
        if args.serial not in devices or "device" not in devices.split(args.serial, 1)[1].splitlines()[0]:
            raise Blocked("serial not attached or unauthorized: " + devices)
        result["gates"]["deviceAttached"] = True
        result["device"] = {"ro.serialno": dev.prop("ro.serialno"),
                            "ro.product.cpu.abilist": dev.prop("ro.product.cpu.abilist"),
                            "ro.build.version.sdk": dev.prop("ro.build.version.sdk")}
        avd = dev.run(["emu", "avd", "name"], check=None)
        result["device"]["avd"] = avd.stdout.decode("utf-8", "replace").strip() if avd.returncode == 0 else None
        # 2 apk identity
        local_sha = sha256_file(args.apk)
        result["gates"]["apkMatchesExpected"] = (local_sha == exp["candidateApkSha256"])
        result["apk"] = {"path": args.apk, "sha256": local_sha, "expected": exp["candidateApkSha256"], "kind": exp["candidateApkKind"]}
        if not result["gates"]["apkMatchesExpected"]:
            raise Blocked("APK sha256 differs from EXPECTED.json")
        # 3 installed package identity
        pm = dev.shell("pm path " + args.package).stdout.decode("utf-8", "replace").strip()
        result["package"] = {"pmPath": pm}
        if "package:" not in pm:
            raise Blocked("package not installed: " + args.package)
        inst = dev.shell("dumpsys package %s | grep -E 'versionName|versionCode|firstInstallTime|lastUpdateTime' | head -6" % args.package)
        result["package"]["dumpsys"] = inst.stdout.decode("utf-8", "replace").strip()
        # 4 foreground gate
        focus = dev.shell("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' | head -4").stdout.decode("utf-8", "replace")
        result["foreground"] = focus
        result["gates"]["foregroundIsTarget"] = args.package in focus
        if not result["gates"]["foregroundIsTarget"]:
            raise Blocked("foreground is not the target package; refusing to input")
        # 5 screenshot size / orientation
        shot = os.path.join(os.path.dirname(os.path.abspath(args.out)), "preflight-%s.png" % args.phase)
        with open(shot, "wb") as f:
            f.write(dev.shell("screencap -p").stdout)
        sw, sh = png_size(shot)
        wm = dev.shell("wm size").stdout.decode("utf-8", "replace")
        result["display"] = {"screenshot": [sw, sh], "wmSize": wm.strip(), "orientation": "portrait" if sh >= sw else "landscape"}
        result["gates"]["screenshotNonEmpty"] = sw > 100 and sh > 100
        if not result["gates"]["screenshotNonEmpty"]:
            raise Blocked("screenshot has unexpected size")
        result["verdict"] = "PASS"
    except Blocked as e:
        result["verdict"] = "FAILED"
        result["blocked"] = str(e)
    finally:
        if dev is not None:
            try:
                result["adbCalls"] = dev.dump_calls(os.path.basename(args.out.replace(".json", "-calls.json")))
            except Exception:
                pass
        record(args.out, result)
    print(json.dumps({k: result.get(k) for k in ("verdict", "blocked", "gates", "device", "display", "apk")}, ensure_ascii=False, indent=1))
    return 0 if result["verdict"] == "PASS" else 3


if __name__ == "__main__":
    sys.exit(main())
