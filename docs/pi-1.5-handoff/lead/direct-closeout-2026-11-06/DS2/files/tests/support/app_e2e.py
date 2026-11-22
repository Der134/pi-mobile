#!/usr/bin/env python3
"""Shared fake-adb end-to-end harness for ds6_app_runner tests (test-only, no device).

Drives the *actual* ds6_app_runner.py main() through prepare/capture/confirm-visual/verify/
cleanup against a private virtual device filesystem. The real fixture is executed by the
Node harness against the virtual workspace; only the pi runtime/pi-ai API is mocked.

No real adb, phone or host path outside the test's own temp directory is touched.
"""
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
R2 = os.path.dirname(os.path.dirname(HERE))
DS6 = os.path.join(R2, "ds6")
sys.path.insert(0, DS6)
sys.dont_write_bytecode = True

import ds6_common as common  # noqa: E402
import ds6_events as events_mod  # noqa: E402
import ds6_canary as canary_mod  # noqa: E402

NODE = os.environ.get("DS6_TEST_NODE", r"D:\Programs\nodejs\node.exe")
PYTHON = sys.executable
TOOL_NAMES = list(events_mod.EXPECTED_TOOLS)
PACKAGE = "com.pipocket.pipoc.debug"
SERIAL = "R2-FAKE-SERIAL"
ENGINE_CMDLINE = (
    "libnode.so /data/user/0/%s/files/pi-apk/dist/bundle/cli.js --mode rpc --no-session" % PACKAGE
)
APP_CMDLINE = PACKAGE
STARTTIME = "424242"


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    with open(path, "rb") as f:
        return sha_bytes(f.read())


def png(width, height, color=0):
    def chunk(kind, data):
        payload = kind + data
        return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)
    pixel = bytes([color & 0xFF, 0, 0, 0xFF])
    raw = b"\x00" + pixel * width
    body = b"".join(raw for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(body)) + chunk(b"IEND", b""))


def dump_xml(mode="cards", tools=None):
    tools = list(tools or TOOL_NAMES)
    if mode == "cards":
        nodes = []
        for index, name in enumerate(tools):
            y = 200 + index * 150
            nodes.append(
                '<node index="%d" text="" resource-id="com.pipocket.pipoc.debug:id/card%d" '
                'class="android.view.View" content-desc="工具 %s，执行成功，耗时 0.1" bounds="[40,%d][1040,%d]" />'
                % (index, index, name, y, y + 120)
            )
        return ('<hierarchy rotation="0">' + "".join(nodes) + "</hierarchy>").encode()
    if mode == "blob":
        # leader counterexample: one plain text node listing every tool name
        return (
            '<hierarchy rotation="0"><node index="0" text="%s" class="android.widget.TextView" '
            'bounds="[0,0][1080,2400]" /></hierarchy>' % " ".join(tools)
        ).encode()
    raise ValueError(mode)


class Sim:
    """One isolated fake-device scenario."""

    def __init__(self, name, apk_bytes=b"fake-candidate-apk-bytes", installed_bytes=None,
                 foreground=None, screenshot_size=(1080, 2400), wm_size="Physical size: 1080x2400",
                 dump_mode="cards"):
        self.name = name
        self.root = tempfile.mkdtemp(prefix="ds2r2-sim-%s-" % name)
        self.vroot = os.path.join(self.root, "device")
        os.makedirs(self.vroot)
        self.log = os.path.join(self.root, "adb-calls.jsonl")
        self.state_path = os.path.join(self.root, "fake-state.json")
        self.apk = os.path.join(self.root, "candidate.apk")
        with open(self.apk, "wb") as f:
            f.write(apk_bytes)
        self.installed_remote = "/data/app/~~x/%s/base.apk" % PACKAGE
        self.vm_write(self.installed_remote, installed_bytes if installed_bytes is not None else apk_bytes)
        self.screenshot = os.path.join(self.root, "screen.png")
        with open(self.screenshot, "wb") as f:
            f.write(png(*screenshot_size))
        self.dump_path = os.path.join(self.root, "dump.xml")
        self.set_dump(mode=dump_mode)
        self.foreground = foreground or "mCurrentFocus=Window{1 u0 %s/.MainActivity}" % PACKAGE
        self.wm_size = wm_size
        self.state = {
            "vroot": self.vroot,
            "log": self.log,
            "serial": SERIAL,
            "package": PACKAGE,
            "uid": "10123",
            "installed_remote": self.installed_remote,
            "foreground": self.foreground,
            "wm_size": wm_size,
            "screenshot_host": self.screenshot,
            "dump_template_host": self.dump_path,
            "proctable": [
                {"pid": 700, "ppid": 1, "uid": "10123", "starttime": "111",
                 "cmdline": APP_CMDLINE, "name": PACKAGE},
            ],
            "links": {},
        }
        self.save_state()
        self.wrapper = os.path.join(self.root, "adb.cmd")
        with open(self.wrapper, "w", encoding="utf-8") as f:
            f.write('@echo off\r\n"%s" -B "%s" %%*\r\n' % (PYTHON, os.path.join(HERE, "fake_adb.py")))
        self.env = dict(os.environ)
        self.env["FAKE_ADB_STATE"] = self.state_path
        self.out = os.path.join(self.root, "out")
        os.makedirs(self.out, exist_ok=True)
        self.expect_path = os.path.join(self.root, "EXPECTED.json")
        self.write_expect()

    # ---- device/filesystem helpers
    def save_state(self):
        with open(self.state_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f)

    def host(self, device_path):
        return os.path.join(self.vroot, "dev", *[p for p in device_path.split("/") if p])

    def vm_write(self, device_path, data):
        target = self.host(device_path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(data)

    def vm_read(self, device_path):
        with open(self.host(device_path), "rb") as f:
            return f.read()

    def vm_exists(self, device_path):
        return os.path.exists(self.host(device_path))

    def set_dump(self, mode="cards", tools=None):
        with open(self.dump_path, "wb") as f:
            f.write(dump_xml(mode, tools))

    def set_screenshot(self, width, height):
        with open(self.screenshot, "wb") as f:
            f.write(png(width, height))

    def write_expect(self, **overrides):
        exp = {
            "candidateApkPath": self.apk,
            "candidateApkSha256": sha_file(self.apk),
            "candidateApkKind": "debug",
            "candidateVersionName": "1.5.0",
            "candidateVersionCode": 15,
            "packageName": PACKAGE,
            "serial": SERIAL,
            "engineCliSha256": "1" * 63 + "a",
            "libnodeSha256": "2" * 63 + "b",
            "assetTgzSha256": "de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563",
            "assetManifestSha256": "7ce8cf6a28937bf234072e6aa60285c737a1416c9f650311189100afd11d485c",
            "nativeLibSha256": "ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def",
            "lensBundleFiles": 1678,
            "lensManifestVersion": 2,
            "piLensVersion": "4.4.8",
            "lensToolCount": 13,
        }
        exp.update(overrides)
        with open(self.expect_path, "w", encoding="utf-8") as f:
            json.dump(exp, f)
        return exp

    def set_engine(self, pid, starttime=STARTTIME, parent_cmdline=APP_CMDLINE):
        self.state["proctable"] = [
            {"pid": 700, "ppid": 1, "uid": "10123", "starttime": "111",
             "cmdline": parent_cmdline, "name": PACKAGE},
            {"pid": int(pid), "ppid": 700, "uid": "10123", "starttime": str(starttime),
             "cmdline": ENGINE_CMDLINE, "name": "libnode.so"},
        ]
        self.save_state()

    # ---- stage drivers
    def run_stage(self, stage, extra=None, out=None, expect=None):
        out = out or self.out
        report = os.path.join(self.root, "report-%s-%s.json" % (stage, os.path.basename(out)))
        argv = [
            PYTHON, "-B", os.path.join(DS6, "ds6_app_runner.py"),
            "--adb", self.wrapper, "--expect", expect or self.expect_path,
            "--out", out, "--report", report, "--stage", stage,
            "--interval", "0.02", "--timeout", "60",
        ] + list(extra or [])
        proc = subprocess.run(argv, env=self.env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=180)
        try:
            with open(report, encoding="utf-8") as f:
                payload = json.load(f)
        except Exception:  # noqa: BLE001
            payload = {"_stdout": proc.stdout[-3000:], "_stderr": proc.stderr[-3000:]}
        payload["_exit"] = proc.returncode
        payload["_stdout"] = proc.stdout[-4000:]
        payload["_stderr"] = proc.stderr[-4000:]
        return payload

    def run_harness(self, fixture, root_device_path, stage=None):
        host_root = self.host(root_device_path)
        os.makedirs(host_root, exist_ok=True)
        work = os.path.join(self.root, "harness-%s-%s" % (fixture, stage or "matrix"))
        out = os.path.join(self.root, "harness-%s-%s.json" % (fixture, stage or "matrix"))
        env = dict(self.env)
        env["DS6_PROC_IDENTITY"] = json.dumps({
            "ppid": 700,
            "starttime": STARTTIME,
            "cmdline": ENGINE_CMDLINE,
            "uid": "10123",
        })
        argv = [
            NODE, os.path.join(HERE, "fixture_harness.mjs"),
            "--fixture", os.path.join(DS6, "fixture", fixture),
            "--root", host_root, "--work", work, "--out", out,
        ]
        if stage:
            argv += ["--stage", stage]
        proc = subprocess.run(argv, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=120)
        if not os.path.isfile(out):
            raise AssertionError("fixture harness failed: %s %s" % (proc.stdout[-800:], proc.stderr[-800:]))
        with open(out, encoding="utf-8") as f:
            summary = json.load(f)
        summary["_exit"] = proc.returncode
        if proc.returncode != 0:
            raise AssertionError("fixture harness exit %d: %s" % (proc.returncode, proc.stderr[-800:]))
        self.set_engine(summary["pid"])
        return summary

    def read_json(self, path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def write_json(self, path, payload):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)

    def calls(self):
        if not os.path.isfile(self.log):
            return []
        rows = []
        with open(self.log, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        return rows

    def destructive_calls(self):
        rows = []
        for row in self.calls():
            text = json.dumps(row)
            if any(token in text for token in ("rm -rf", "rm -f ", "rmdir", "kill -9")):
                rows.append(row)
        return rows

    def bundle(self):
        return self.read_json(os.path.join(self.out, "app-bundle.json"))

    def series(self):
        return self.read_json(os.path.join(self.out, "app-series.json"))

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)
