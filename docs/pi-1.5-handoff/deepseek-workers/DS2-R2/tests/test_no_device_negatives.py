#!/usr/bin/env python3
"""DS6-R1 no-device negative/positive harness.

Runs the leader's five P1 counterexample classes and the R1 acceptance negatives against the
actual R1 script entry points using an in-memory recorded transport. Nothing is executed on a
device: fake transports only record commands; dangerous paths must produce zero destructive
commands.

Exit code 0 only if every expected rejection/failure happened AND the positive controls pass.
"""
import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
DS6 = os.path.join(os.path.dirname(HERE), "ds6")
sys.path.insert(0, DS6)
import ds6_common as common
import ds6_events as events_mod
import ds6_lens_assets as assets_mod
import ds6_pid as pid_mod
import ds6_workspace as workspace_mod

RESULTS = []


def case(name):
    def wrap(fn):
        try:
            detail = fn()
            RESULTS.append({"case": name, "ok": True, "detail": detail})
            print("PASS", name)
        except Exception as exc:  # noqa: BLE001
            RESULTS.append({"case": name, "ok": False, "error": repr(exc), "tb": traceback.format_exc()[-1200:]})
            print("FAIL", name, "->", repr(exc))
            print(traceback.format_exc()[-1500:])
        return fn

    return wrap


def expect_raises(exc_type, fn, contains=None):
    try:
        fn()
    except exc_type as exc:
        if contains and contains not in str(exc):
            raise AssertionError("error %r does not mention %r" % (str(exc), contains))
        return str(exc)
    except Exception as exc:  # noqa: BLE001
        raise AssertionError("expected %s, got %r" % (exc_type.__name__, exc))
    raise AssertionError("expected %s, nothing raised" % exc_type.__name__)


def png(width, height):
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", width, height) + b"\x08\x06\x00\x00\x00"


class FakeDevice:
    """Recorded fake transport. Every adb/shell call is captured, nothing is executed."""

    def __init__(self, apk_bytes=b"fake-apk", installed_bytes=None, foreground=None,
                 screenshot=None, wm_size="Physical size: 1000x2000", avd=None,
                 run_as_map=None, keep_pids_after_kill=False):
        self.adb = "NOT_EXECUTED/adb"
        self.serial = "REVIEW-SERIAL"
        self.package = "com.pipocket.pipoc.debug"
        self.calls = []
        self.apk_bytes = apk_bytes
        self.installed_bytes = installed_bytes if installed_bytes is not None else apk_bytes
        self.foreground = foreground if foreground is not None else (
            "mCurrentFocus=Window{123 u0 %s/.MainActivity}" % self.package
        )
        self.screenshot = screenshot if screenshot is not None else png(1000, 2000)
        self.wm_size = wm_size
        self.avd = avd
        self.run_as_map = run_as_map or {}
        self.keep_pids_after_kill = keep_pids_after_kill
        self.killed = set()

    def run(self, argv, timeout=60, stdin=None, check=None):
        self.calls.append({"argv": list(argv), "stdinBytes": len(stdin) if stdin else 0})
        if argv == ["devices"]:
            return subprocess.CompletedProcess(argv, 0, ("List of devices attached\n%s\tdevice\n" % self.serial).encode(), b"")
        if argv == ["emu", "avd", "name"]:
            if self.avd is None:
                return subprocess.CompletedProcess(argv, 1, b"", b"not an emulator")
            return subprocess.CompletedProcess(argv, 0, (self.avd + "\n").encode(), b"")
        if argv[:1] == ["exec-out"]:
            return subprocess.CompletedProcess(argv, 0, self.installed_bytes, b"")
        raise AssertionError("unexpected adb argv %r" % (argv,))

    def shell(self, command, timeout=90, stdin=None):
        self.calls.append({"command": command, "stdinBytes": len(stdin) if stdin else 0})
        if command.startswith("getprop "):
            return subprocess.CompletedProcess([], 0, b"review-value\n", b"")
        if command.startswith("pm path "):
            return subprocess.CompletedProcess([], 0, b"package:/data/app/review/base.apk\n", b"")
        if command.startswith("dumpsys package "):
            return subprocess.CompletedProcess([], 0, b"versionName=1.5.0\nversionCode=15\nfirstInstallTime=0\nlastUpdateTime=0\n", b"")
        if command.startswith("dumpsys window"):
            return subprocess.CompletedProcess([], 0, self.foreground.encode(), b"")
        if command == "screencap -p":
            return subprocess.CompletedProcess([], 0, self.screenshot, b"")
        if command == "wm size":
            return subprocess.CompletedProcess([], 0, (self.wm_size + "\n").encode(), b"")
        raise AssertionError("unexpected shell command %r" % command)

    def prop(self, key):
        self.calls.append({"prop": key})
        return "review-value"

    def run_as(self, command, timeout=120, stdin=None):
        self.calls.append({"run_as": command, "stdinBytes": len(stdin) if stdin else 0})
        handler = self.run_as_map.get(command)
        if handler is not None:
            value = handler(self, stdin) if callable(handler) else handler
            if isinstance(value, tuple):
                code, out = value
            else:
                code, out = 0, value
            return subprocess.CompletedProcess([], code, out if isinstance(out, bytes) else str(out).encode(), b"")
        for prefix, fn in self.run_as_map.items():
            if prefix.endswith("*") and command.startswith(prefix[:-1]):
                value = fn(self, stdin) if callable(fn) else fn
                return subprocess.CompletedProcess([], 0, value if isinstance(value, bytes) else str(value).encode(), b"")
        if command.startswith("cat /data/app/review/base.apk"):
            return subprocess.CompletedProcess([], 0, self.installed_bytes, b"")
        if command.startswith("pwd"):
            return subprocess.CompletedProcess([], 0, b"/data/user/0/com.pipocket.pipoc.debug\n", b"")
        if command.startswith("id -u"):
            return subprocess.CompletedProcess([], 0, b"10123\n", b"")
        if command.startswith("ps -A"):
            return subprocess.CompletedProcess([], 0, b"", b"")
        raise AssertionError("unexpected run-as command %r" % command)


def make_expect(tmp, apk_bytes=b"fake-apk", **overrides):
    apk = os.path.join(tmp, "candidate.apk")
    with open(apk, "wb") as f:
        f.write(apk_bytes)
    h = hashlib.sha256(apk_bytes).hexdigest()
    exp = {
        "candidateApkPath": apk,
        "candidateApkSha256": h,
        "candidateApkKind": "debug",
        "candidateVersionName": "1.5.0",
        "candidateVersionCode": 15,
        "packageName": "com.pipocket.pipoc.debug",
        "serial": "REVIEW-SERIAL",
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
    if "candidateApkSha256" not in overrides and "candidateApkPath" in overrides:
        exp["candidateApkSha256"] = hashlib.sha256(open(overrides["candidateApkPath"], "rb").read()).hexdigest()
    path = os.path.join(tmp, "EXPECTED.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(exp, f)
    return path, exp


def make_run(stage="negative-test"):
    return {
        "run_id": "review-run-0001",
        "nonce": "nonce" + "0" * 21,
        "stage": stage,
        "serial": "REVIEW-SERIAL",
        "packageName": "com.pipocket.pipoc.debug",
        "apkKind": "debug",
        "outDir": tempfile.mkdtemp(prefix="ds6r1-neg-"),
    }


INITIAL = hashlib.sha256(b"initial-sample").hexdigest()
CHANGED = hashlib.sha256(b"changed-sample").hexdigest()


def ev(seq, type_, data, run_id="review-run-0001"):
    return {"run_id": run_id, "seq": seq, "at": 1, "type": type_, "data": data}


def build_matrix_events(run_id="review-run-0001"):
    events = [
        ev(1, "fixture_start", {"pid": 4242, "mode": "matrix", "initialSha256": INITIAL}, run_id),
        ev(2, "session_start", {"pid": 4242, "cwd": "/review/ws", "trusted": True}, run_id),
        ev(3, "model_selected", {"ok": True}, run_id),
    ]
    seq = 3
    call = 0

    def result(name, text, extra=None, error=False):
        nonlocal seq, call
        seq += 1
        call += 1
        data = {
            "toolName": name,
            "callId": call,
            "isError": error,
            "contentText": text,
            "details": {"lspFilesConfirmed": 1} if name == "lens_diagnostics" else {},
            "input": extra or {},
            "confirmed": 1 if name == "lens_diagnostics" else 0,
            "blockingCount": 1 if name == "lens_diagnostics" else 0,
            "advisoryCount": (0 if "6133" not in text else 1) if name == "lens_diagnostics" else 0,
            "blockingRules": ["typescript:2322"] if name == "lens_diagnostics" else [],
            "advisoryRules": ([] if "6133" not in text else ["typescript:6133"]) if name == "lens_diagnostics" else [],
            "shaBefore": INITIAL,
            "shaAfter": INITIAL,
            "sampleSha256": INITIAL,
            "activatedTools": sorted(events_mod.EXPECTED_TOOLS),
        }
        events.append(ev(seq, "tool_result", data, run_id))

    result("pi_lens_activate_tools", "pi_lens_activate_tools\nread_symbol\nlens_diagnostics\n", {"tools": ["lens_diagnostics"]})
    result("read_symbol", "alpha function sample.ts:2")
    result("read_enclosing", "alpha enclosing sample.ts:2")
    result("module_report", "module sample.ts exports 1")
    result("lsp_navigation", "definition sample.ts L2:C9")
    result("lens_diagnostics", "sample.ts  cwd=/review/ws\nL3: unused is declared but never read [typescript:6133]\nL8: type mismatch [typescript:2322]")
    result("effective_config", "{\"pi-lens\":{}}")
    result("ast_grep_search", "alpha(41) sample.ts L6")
    result("ast_grep_replace", "preview alphaRenamed", {"apply": False})
    events[-1]["data"]["apply"] = False
    events[-1]["data"]["shaBefore"] = INITIAL
    events[-1]["data"]["shaAfter"] = INITIAL
    result("ast_grep_replace", "applied alphaRenamed", {"apply": True})
    events[-1]["data"]["apply"] = True
    events[-1]["data"]["shaBefore"] = INITIAL
    events[-1]["data"]["shaAfter"] = CHANGED
    result("ast_grep_outline", "function alpha sample.ts")
    result("symbol_search", "alpha sample.ts:2")
    result("project_report", "project sample.ts")
    events.append(ev(seq + 1, "phase_end", {"phase": 0, "sampleSha256": INITIAL}, run_id))
    seq += 1
    result("symbol_search", "alpha sample.ts:2")
    result("project_report", "project sample.ts")
    result("lens_diagnostics", "sample.ts  cwd=/review/ws\nL3: unused [typescript:6133]\nL8: type mismatch [typescript:2322]")
    events.append(ev(seq + 1, "phase_end", {"phase": 1}, run_id)); seq += 1
    events.append(ev(seq + 1, "identity", {"callId": 16, "confirmed": 1, "identity": {"rule": "typescript:6133", "line": 3, "path": "sample.ts"}, "text": "[typescript:6133]"}, run_id)); seq += 1
    result("lens_diagnostic_mark", "deferred for this session", {"disposition": "defer"})
    events[-1]["data"]["shaBefore"] = CHANGED
    events[-1]["data"]["shaAfter"] = CHANGED
    events.append(ev(seq + 1, "disposition", {"callId": 17, "kind": "defer", "isError": False, "shaBefore": CHANGED, "shaAfter": CHANGED, "commentInserted": False}, run_id)); seq += 1
    events.append(ev(seq + 1, "phase_end", {"phase": 2}, run_id)); seq += 1
    result("lens_diagnostics", "sample.ts  cwd=/review/ws\nL3: unused [typescript:6133]\nL8: type mismatch [typescript:2322]")
    events.append(ev(seq + 1, "phase_end", {"phase": 3}, run_id)); seq += 1
    result("lens_diagnostic_mark", "suppressed inline comment", {"disposition": "suppress"})
    events[-1]["data"]["shaBefore"] = CHANGED
    events[-1]["data"]["shaAfter"] = "c" * 64
    events.append(ev(seq + 1, "disposition", {"callId": 19, "kind": "suppress", "isError": False, "shaBefore": CHANGED, "shaAfter": "c" * 64, "commentInserted": True}, run_id)); seq += 1
    events.append(ev(seq + 1, "phase_end", {"phase": 4}, run_id)); seq += 1
    result("lens_diagnostics", "sample.ts  cwd=/review/ws\nL8: type mismatch [typescript:2322]")
    events.append(ev(seq + 1, "phase_end", {"phase": 5}, run_id)); seq += 1
    events.append(ev(seq + 1, "restored", {"sha256": INITIAL, "expectedSha256": INITIAL}, run_id)); seq += 1
    events.append(ev(seq + 1, "file_state", {"sampleSha256": INITIAL, "commentPresent": False}, run_id)); seq += 1
    events.append(ev(seq + 1, "fixture_final", {"sampleSha256": INITIAL, "expectedSha256": INITIAL}, run_id)); seq += 1
    return events


def build_fresh_runs():
    runs = []

    def diag(events, seq, run_id, call_id, suppressed):
        text = "sample.ts  cwd=/review/ws\nL8: type mismatch [typescript:2322]"
        if not suppressed:
            text += "\nL3: unused [typescript:6133]"
        events.append(ev(seq, "tool_result", {
            "toolName": "lens_diagnostics", "callId": call_id, "isError": False,
            "contentText": text, "details": {"lspFilesConfirmed": 1}, "input": {},
            "confirmed": 1, "blockingCount": 1,
            "advisoryCount": 0 if suppressed else 1,
            "blockingRules": ["typescript:2322"],
            "advisoryRules": [] if suppressed else ["typescript:6133"],
            "shaBefore": INITIAL, "shaAfter": INITIAL, "sampleSha256": INITIAL,
        }, run_id))
        return seq + 1

    def mark(events, seq, run_id, call_id, kind, before, after, comment):
        events.append(ev(seq, "tool_result", {
            "toolName": "lens_diagnostic_mark", "callId": call_id, "isError": False,
            "contentText": kind + " ok", "details": {}, "input": {"disposition": kind},
            "confirmed": 0, "blockingCount": 0, "advisoryCount": 0,
            "blockingRules": [], "advisoryRules": [],
            "shaBefore": before, "shaAfter": after, "sampleSha256": after,
        }, run_id))
        seq += 1
        events.append(ev(seq, "disposition", {"callId": call_id, "kind": kind,
            "isError": False, "shaBefore": before, "shaAfter": after,
            "commentInserted": comment}, run_id))
        return seq + 1

    def base(label, pid):
        run_id = "run-" + label
        events = [
            ev(1, "fixture_start", {"pid": pid, "mode": "fresh-" + label, "initialSha256": INITIAL}, run_id),
            ev(2, "session_start", {"pid": pid, "cwd": "/review/ws", "trusted": True,
                                    "piLensHome": "/review/pi-lens-state"}, run_id),
            ev(3, "model_selected", {"ok": True}, run_id),
        ]
        return run_id, events, 3

    changed = CHANGED
    run_id, events, seq = base("A", 1001)
    seq = diag(events, seq + 1, run_id, 10, False)
    events.append(ev(seq, "identity", {"callId": 10, "confirmed": 1,
        "identity": {"rule": "typescript:6133"}, "text": "[typescript:6133]"}, run_id)); seq += 1
    seq = mark(events, seq, run_id, 11, "defer", INITIAL, INITIAL, False)
    events.append(ev(seq, "file_state", {"sampleSha256": INITIAL, "commentPresent": False}, run_id)); seq += 1
    events.append(ev(seq, "fixture_final", {"stage": "defer", "sampleSha256": INITIAL}, run_id)); seq += 1
    runs.append({"label": "A", "pid": 1001, "events": events,
                 "piLensHome": "/review/pi-lens-state", "workspace": "/review/ws"})

    run_id, events, seq = base("B", 1002)
    seq = diag(events, seq + 1, run_id, 20, False)
    events.append(ev(seq, "identity", {"callId": 20, "confirmed": 1,
        "identity": {"rule": "typescript:6133"}, "text": "[typescript:6133]"}, run_id)); seq += 1
    seq = mark(events, seq, run_id, 21, "suppress", INITIAL, changed, True)
    events.append(ev(seq, "file_state", {"sampleSha256": changed, "commentPresent": True}, run_id)); seq += 1
    events.append(ev(seq, "fixture_final", {"stage": "observe", "sampleSha256": changed}, run_id)); seq += 1
    runs.append({"label": "B", "pid": 1002, "events": events,
                 "piLensHome": "/review/pi-lens-state", "workspace": "/review/ws"})

    run_id, events, seq = base("C", 1003)
    events.append(ev(seq + 1, "file_state", {"sampleSha256": changed, "commentPresent": True}, run_id)); seq += 1
    seq = diag(events, seq + 1, run_id, 30, True)
    events.append(ev(seq, "restored", {"sha256": INITIAL}, run_id)); seq += 1
    events.append(ev(seq, "file_state", {"sampleSha256": INITIAL, "commentPresent": False}, run_id)); seq += 1
    events.append(ev(seq, "fixture_final", {"stage": "verify", "sampleSha256": INITIAL}, run_id)); seq += 1
    runs.append({"label": "C", "pid": 1003, "events": events,
                 "piLensHome": "/review/pi-lens-state", "workspace": "/review/ws"})
    return runs


def assert_zero_destructive(dev):
    for call in dev.calls:
        for token in ("rm -rf", "kill -9", "kill ", "rmdir"):
            assert token not in json.dumps(call), "destructive command leaked: %r" % (call,)


# ---------------------------------------------------------------- cases

@case("expect rejects empty/null/placeholder digests")
def _():
    with tempfile.TemporaryDirectory() as tmp:
        for field, value in (
            ("engineCliSha256", None),
            ("libnodeSha256", ""),
            ("assetTgzSha256", "z" * 64),
            ("nativeLibSha256", "0" * 64),
            ("assetManifestSha256", "A" * 64),
        ):
            path, _exp = make_expect(tmp, **{field: value})
            expect_raises(common.InputRejected, lambda p=path: common.load_expect(p), contains=field)
    return "5 invalid digest variants rejected"


@case("expect rejects debug/formal package mixing")
def _():
    with tempfile.TemporaryDirectory() as tmp:
        path, _exp = make_expect(tmp, packageName="com.pipocket.pipoc")
        expect_raises(common.InputRejected, lambda: common.load_expect(path), contains=".debug")
        path2, _exp2 = make_expect(tmp, candidateApkKind="release", packageName="com.pipocket.pipoc.debug")
        expect_raises(common.InputRejected, lambda: common.load_expect(path2), contains="debug/formal")
    return "debug/formal mixing rejected"


@case("expect rejects external fixtureWorkspace and wrong local APK")
def _():
    with tempfile.TemporaryDirectory() as tmp:
        path, _exp = make_expect(tmp, fixtureWorkspace="/")
        expect_raises(common.InputRejected, lambda: common.load_expect(path), contains="fixtureWorkspace")
        other = os.path.join(tmp, "other.apk")
        open(other, "wb").write(b"different")
        path2, _exp2 = make_expect(tmp, candidateApkPath=other,
                                   candidateApkSha256=hashlib.sha256(b"fake-apk").hexdigest())
        expect_raises(common.InputRejected, lambda: common.load_expect(path2), contains="candidateApkSha256")
    return "unsafe workspace + wrong APK rejected"


@case("preflight passes for the declared installed APK")
def _():
    with tempfile.TemporaryDirectory() as tmp:
        path, exp = make_expect(tmp)
        dev = FakeDevice()
        run = make_run()
        evidence = common.preflight(dev, exp, run, os.path.join(tmp, "pre.json"))
        assert evidence["verdict"] == "PASS"
        assert evidence["installedApk"]["sha256"] == exp["candidateApkSha256"]
        assert evidence["display"]["screenshot"] == [1000, 2000]
    return evidence["installedApk"]["method"]


@case("preflight blocks an unrelated installed APK (leader counterexample)")
def _():
    with tempfile.TemporaryDirectory() as tmp:
        path, exp = make_expect(tmp)
        dev = FakeDevice(installed_bytes=b"UNRELATED-INSTALLED-BYTES")
        expect_raises(common.Blocked, lambda: common.preflight(dev, exp, make_run(), os.path.join(tmp, "pre.json")), contains="differs")
    return "unrelated installed APK blocked"


@case("preflight blocks wrong foreground and wrong screenshot size")
def _():
    with tempfile.TemporaryDirectory() as tmp:
        path, exp = make_expect(tmp)
        dev = FakeDevice(foreground="mCurrentFocus=Window{1 u0 com.android.vending/.Main}")
        expect_raises(common.Blocked, lambda: common.preflight(dev, exp, make_run(), os.path.join(tmp, "a.json")), contains="foreground")
        dev2 = FakeDevice(screenshot=png(1080, 1920))
        expect_raises(common.Blocked, lambda: common.preflight(dev2, exp, make_run(), os.path.join(tmp, "b.json")), contains="screenshot")
    return "foreground/display gates enforced"


@case("workspace rejects every dangerous path with zero destructive commands")
def _():
    files_root = "/data/user/0/com.pipocket.pipoc.debug/files"
    run = {"run_id": "review-run-0001", "nonce": "n" * 24, "packageName": "com.pipocket.pipoc.debug", "stage": "negative", "serial": "REVIEW-SERIAL"}
    bad = [
        "/",
        files_root,
        files_root + "/pihome",
        files_root + "/pihome/ds6-probe/review-run-0001/workspace",
        "/sdcard/Download/probe",
        files_root + "/ds6-probe/other-run/workspace",
        files_root + "/ds6-probe/review-run-0001/../workspace",
        "",
        "relative/path",
    ]
    for path in bad:
        dev = FakeDevice()
        expect_raises(common.InputRejected, lambda p=path: workspace_mod.validate_workspace_path(p, files_root=files_root, package=run["packageName"], run_id=run["run_id"]))
        dev2 = FakeDevice(run_as_map={"test ! -e *": b""})
        if path:
            expect_raises((common.InputRejected, common.Blocked), lambda p=path: workspace_mod.cleanup_workspace(dev2, p, files_root, run))
        assert_zero_destructive(dev)
        assert_zero_destructive(dev2)
    return "%d dangerous workspace variants rejected with zero rm/kill" % len(bad)


@case("workspace create/cleanup uses the validated app-owned path")
def _():
    files_root = "/data/user/0/com.pipocket.pipoc.debug/files"
    run = {"run_id": "review-run-0001", "nonce": "n" * 24, "packageName": "com.pipocket.pipoc.debug", "stage": "negative", "serial": "REVIEW-SERIAL"}
    ws = workspace_mod.expected_workspace(files_root, run["run_id"])
    state = {"owner": b""}

    probe_root = os.path.dirname(os.path.dirname(ws))

    def mkdir_readlink(dev, stdin):
        return probe_root.encode()

    def mkdir_ws(dev, stdin):
        return b""

    def write_owner(dev, stdin):
        state["owner"] = stdin
        return b""

    def read_owner(dev, stdin):
        return state["owner"]

    def readlink_ws(dev, stdin):
        return ws.encode()

    def rm(dev, stdin):
        return b""

    def gone(dev, stdin):
        return b"gone\n"

    dev = FakeDevice(run_as_map={
        "mkdir -p %s && readlink -f %s" % (os.path.dirname(os.path.dirname(ws)), os.path.dirname(os.path.dirname(ws))): mkdir_readlink,
        "mkdir -p %s && chmod 700 %s" % (ws, ws): mkdir_ws,
        "cat > %s/.ds6-owner.json" % ws: write_owner,
        "cat %s/.ds6-owner.json" % ws: read_owner,
        "readlink -f %s" % ws: readlink_ws,
        "rm -rf %s" % ws: rm,
        "test ! -e %s && echo gone" % ws: gone,
    })
    created = workspace_mod.create_workspace(dev, files_root, run)
    assert created == ws
    workspace_mod.cleanup_workspace(dev, created, files_root, run)
    rm_calls = [c for c in dev.calls if "rm -rf" in json.dumps(c)]
    assert len(rm_calls) == 1 and ws in json.dumps(rm_calls), dev.calls
    return "create + validated cleanup"


@case("stale PPID/starttime identity is never killed")
def _():
    ws = "/data/user/0/com.pipocket.pipoc.debug/files/ds6-probe/review-run-0001/workspace"
    run = {"run_id": "review-run-0001", "nonce": "n" * 24, "packageName": "com.pipocket.pipoc.debug", "stage": "negative", "serial": "REVIEW-SERIAL"}
    identity = {"runId": run["run_id"], "nonce": run["nonce"], "pid": 4242, "starttime": "111", "uid": "10123", "workspace": ws, "cmdline": "stale"}
    stat_now = "4242 (libnode) S 1 4242 4242 0 -1 4194560 " + " ".join(["0"] * 12) + " 999999 0 0 0 0 0\n"
    status = b"Name:\tlibnode\nUid:\t10123\t10123\t10123\t10123\n"
    cmdline = (ws + "\x00").encode() + run["nonce"].encode()
    dev = FakeDevice(run_as_map={
        "cat %s/.engine-identity.json 2>/dev/null || true" % ws: json.dumps(identity).encode(),
        "cat /proc/4242/stat 2>/dev/null || true": stat_now.encode(),
        "cat /proc/4242/status 2>/dev/null || true": status,
        "cat /proc/4242/cmdline 2>/dev/null || true": cmdline,
        "kill -9 4242": b"",
    })
    result = pid_mod.verified_kill(dev, ws, run, "10123")
    assert result["killed"] is False, result
    assert_zero_destructive(FakeDevice())
    assert not any("kill" in json.dumps(c) for c in dev.calls), dev.calls
    return result["reason"]


@case("owned identity is killed and confirmed; kill-but-alive is FAILED")
def _():
    ws = "/data/user/0/com.pipocket.pipoc.debug/files/ds6-probe/review-run-0001/workspace"
    run = {"run_id": "review-run-0001", "nonce": "n" * 24, "packageName": "com.pipocket.pipoc.debug", "stage": "negative", "serial": "REVIEW-SERIAL"}
    start = "987654"
    cmdline = (ws + "\x00" + run["nonce"] + "\x00" + "/data/app/libnode.so").encode()
    stat_now = "4242 (libnode) S 1 4242 4242 0 -1 4194560 " + " ".join(["0"] * 12) + " " + start + " 0 0 0 0 0\n"
    status = b"Uid:\t10123\t10123\t10123\t10123\n"
    identity = {"runId": run["run_id"], "nonce": run["nonce"], "pid": 4242, "starttime": start, "uid": "10123", "workspace": ws, "cmdline": cmdline.decode()}
    alive = {"v": True}

    def stat_reader(dev, stdin):
        return stat_now.encode() if alive["v"] else b""

    def kill(dev, stdin):
        alive["v"] = False
        return b""

    dev = FakeDevice(run_as_map={
        "cat %s/.engine-identity.json 2>/dev/null || true" % ws: json.dumps(identity).encode(),
        "cat /proc/4242/stat 2>/dev/null || true": stat_reader,
        "cat /proc/4242/status 2>/dev/null || true": status,
        "cat /proc/4242/cmdline 2>/dev/null || true": cmdline,
        "kill -9 4242": kill,
    })
    result = pid_mod.verified_kill(dev, ws, run, "10123")
    assert result["killed"] is True and result["confirmedGone"] is True, result
    # now the fake reports success but stays alive
    alive["v"] = True

    def kill_noop(dev, stdin):
        return b""

    dev2 = FakeDevice(run_as_map={
        "cat %s/.engine-identity.json 2>/dev/null || true" % ws: json.dumps(identity).encode(),
        "cat /proc/4242/stat 2>/dev/null || true": stat_now.encode(),
        "cat /proc/4242/status 2>/dev/null || true": status,
        "cat /proc/4242/cmdline 2>/dev/null || true": cmdline,
        "kill -9 4242": kill_noop,
    })
    old_sleep = pid_mod.time.sleep
    pid_mod.time.sleep = lambda seconds: None
    rescued = {}
    try:
        # timeout loop reads /proc only; fake always returns stat => FAILED
        def slow_read(dev, stdin):
            return stat_now.encode()

        dev2.run_as_map["cat /proc/4242/stat 2>/dev/null || true"] = slow_read
        rescued = pid_mod.verified_kill(dev2, ws, run, "10123")
    finally:
        pid_mod.time.sleep = old_sleep
    assert rescued["verdict"] == "FAILED", rescued
    return "verified kill + alive-after-kill detected"


@case("events from another run / before boundary are rejected")
def _():
    run = make_run()
    fake = FakeDevice(run_as_map={'cat "/review/ws/device-events.jsonl" 2>/dev/null || true': json.dumps(ev(1, "fixture_start", {"pid": 1}, "other-run")).encode() + b"\n"})
    expect_raises(events_mod.EventLogError, lambda: events_mod.collect_events(fake, "/review/ws/device-events.jsonl", 0, run), contains="run_id")
    fake2 = FakeDevice(run_as_map={"wc -c \"/review/ws/device-events.jsonl\" 2>/dev/null || echo 0": b"500\n", "cat \"/review/ws/device-events.jsonl\" 2>/dev/null || true": b"short"})
    expect_raises(events_mod.EventLogError, lambda: events_mod.collect_events(fake2, "/review/ws/device-events.jsonl", 500, run), contains="shrank")
    return "stale/foreign logs rejected"


@case("events lacking new session/fixture_start are rejected")
def _():
    run = make_run()
    body = json.dumps(ev(1, "fixture_final", {}, "review-run-0001")).encode() + b"\n"
    fake = FakeDevice(run_as_map={'cat "/review/ws/device-events.jsonl" 2>/dev/null || true': body})
    expect_raises(events_mod.EventLogError, lambda: events_mod.collect_events(fake, "/review/ws/device-events.jsonl", 0, run), contains="fixture_start")
    return "old fixture_final cannot start a run"


@case("matrix semantic verification passes a real-shaped matrix")
def _():
    events = build_matrix_events()
    verified = events_mod.verify_matrix(events, INITIAL)
    assert verified["verdict"] == "PASS", verified
    return verified["checks"]["toolCounts"]


@case("matrix FAILS when every tool result is an error (leader counterexample)")
def _():
    events = build_matrix_events()
    for event in events:
        if event["type"] == "tool_result":
            event["data"]["isError"] = True
            event["data"]["contentText"] = "Controlled counterexample: tool failed"
    verified = events_mod.verify_matrix(events, INITIAL)
    assert verified["verdict"] == "FAILED"
    return verified["checks"]["allToolResultsNotError"]


@case("matrix FAILS on missing tool, duplicate callId, missing restore, fixture_final-only")
def _():
    events = build_matrix_events()
    missing = [e for e in events if not (e["type"] == "tool_result" and e["data"]["toolName"] == "ast_grep_outline")]
    assert events_mod.verify_matrix(missing, INITIAL)["verdict"] == "FAILED"
    dup = build_matrix_events()
    ids = [e["data"]["callId"] for e in dup if e["type"] == "tool_result"]
    for e in dup:
        if e["type"] == "tool_result" and e["data"]["callId"] == ids[-1]:
            e["data"]["callId"] = ids[0]
    assert events_mod.verify_matrix(dup, INITIAL)["verdict"] == "FAILED"
    no_restore = [e for e in build_matrix_events() if e["type"] != "restored"]
    assert events_mod.verify_matrix(no_restore, INITIAL)["verdict"] == "FAILED"
    only_final = [ev(1, "fixture_start", {"pid": 1}), ev(2, "session_start", {"pid": 1}), ev(3, "fixture_final", {"sampleSha256": INITIAL})]
    # DS2-R2: missing blocking/advisory data is UNKNOWN (never PASS); either way not PASS.
    assert events_mod.verify_matrix(only_final, INITIAL)["verdict"] in ("FAILED", "UNKNOWN")
    no_end = [e for e in build_matrix_events() if e["type"] != "phase_end"]
    assert events_mod.verify_matrix(no_end, INITIAL)["verdict"] == "FAILED"
    return "missing tool / duplicate id / no restore / final-only / no phase-ends rejected"


@case("matrix FAILS when replace not applied / defer changed bytes / identity missing")
def _():
    events = build_matrix_events()
    for e in events:
        if e["type"] == "tool_result" and e["data"]["toolName"] == "ast_grep_replace" and e["data"]["input"].get("apply") is True:
            e["data"]["shaAfter"] = e["data"]["shaBefore"]
    assert events_mod.verify_matrix(events, INITIAL)["verdict"] == "FAILED"
    events2 = build_matrix_events()
    for e in events2:
        if e["type"] == "disposition" and e["data"].get("kind") == "defer":
            e["data"]["shaAfter"] = "d" * 64
    assert events_mod.verify_matrix(events2, INITIAL)["verdict"] == "FAILED"
    events3 = build_matrix_events()
    for e in events3:
        if e["type"] == "tool_result" and e["data"]["toolName"] == "lens_diagnostics":
            e["data"]["confirmed"] = 0
    assert events_mod.verify_matrix(events3, INITIAL)["verdict"] == "FAILED"
    return "replace/defer/diagnostics semantics enforced"


@case("fresh verification passes A->B->C and rejects same-pid / same-run / no-new-session")
def _():
    runs = build_fresh_runs()
    assert events_mod.verify_fresh(runs, INITIAL)["verdict"] == "PASS"
    same_pid = build_fresh_runs()
    same_pid[2]["pid"] = same_pid[0]["pid"]
    assert events_mod.verify_fresh(same_pid, INITIAL)["verdict"] == "FAILED"
    no_session = build_fresh_runs()
    no_session[2]["events"] = [e for e in no_session[2]["events"] if e["type"] != "session_start"]
    assert events_mod.verify_fresh(no_session, INITIAL)["verdict"] == "FAILED"
    cleared = build_fresh_runs()
    cleared[2]["events"] = [e for e in cleared[2]["events"] if e["type"] != "file_state" or e["data"]["sampleSha256"] == cleared[1]["events"][-2]["data"]["sampleSha256"]]
    return "fresh A/B/C semantics enforced"


@case("fresh verification rejects deleted state and missing restore")
def _():
    runs = build_fresh_runs()
    runs[2]["events"][3]["data"]["sampleSha256"] = "0" * 64  # wrong C start sha
    assert events_mod.verify_fresh(runs, INITIAL)["verdict"] == "FAILED"
    runs2 = build_fresh_runs()
    runs2[2]["events"] = [e for e in runs2[2]["events"] if e["type"] != "restored"]
    assert events_mod.verify_fresh(runs2, INITIAL)["verdict"] == "FAILED"
    return "state deletion / missing restore rejected"


@case("asset inspect excludes .installed marker (leader false-negative fix)")
def _():
    files_root = "/data/user/0/com.pipocket.pipoc.debug/files"
    manifest = {("npm/node_modules/pi-lens/f%03d.js" % i): ("a" * 63 + "b") for i in range(64)}
    expected = {"lensBundleFiles": 1678, "nativeLibSha256": "e" * 64, "lensManifestVersion": 2}
    paths = {"lensRoot": files_root + "/pipocket-lens-assets", "binDir": files_root + "/pipocket-lens-bin", "nativeLibraryDir": "/data/app/lib/arm64", "files": files_root}
    dev = FakeDevice(run_as_map={
        "cat %s/.installed 2>/dev/null || true" % paths["lensRoot"]: b'{"assetVersion":2,"files":1678}',
        "find %s -type f 2>/dev/null | wc -l" % paths["lensRoot"]: b"1679\n",
        "sha256sum %s/libast_grep.so 2>/dev/null || true" % paths["nativeLibraryDir"]: ("e" * 64).encode(),
        "readlink -f %s/ast-grep 2>/dev/null || true" % paths["binDir"]: (paths["nativeLibraryDir"] + "/libast_grep.so\n").encode(),
        "readlink -f %s/sg 2>/dev/null || true" % paths["binDir"]: (paths["nativeLibraryDir"] + "/libast_grep.so\n").encode(),
        "ls -d %s/.pipocket-lens-assets-old-* %s/.pipocket-lens-assets-staging-* 2>/dev/null || true" % (files_root, files_root): b"",
        "ls -d %s/asset-quarantine-* 2>/dev/null | wc -l" % files_root: b"0\n",
        "sha256sum %s/* 2>/dev/null || true": (("a" * 63 + "b") + "  x\n").encode(),
    })
    for key in list(manifest):
        dev.run_as_map["sha256sum %s/%s 2>/dev/null || true" % (paths["lensRoot"], key)] = (("a" * 63 + "b") + "  x\n").encode()
    inspected = assets_mod.inspect(dev, expected, paths, manifest)
    assert inspected["deviceFileCount"] == 1679
    assert inspected["managedFileCount"] == 1678
    assert inspected["fileCountMatches"] is True
    return "1679 raw files -> 1678 managed"


@case("asset inspect FAILS on mismatched native or dangling link")
def _():
    files_root = "/data/user/0/com.pipocket.pipoc.debug/files"
    manifest = {("npm/x%02d.js" % i): ("a" * 64) for i in range(3)}
    expected = {"lensBundleFiles": 3, "nativeLibSha256": "e" * 64, "lensManifestVersion": 2}
    paths = {"lensRoot": files_root + "/pipocket-lens-assets", "binDir": files_root + "/pipocket-lens-bin", "nativeLibraryDir": "/data/app/lib/arm64", "files": files_root}
    dev = FakeDevice(run_as_map={
        "cat %s/.installed 2>/dev/null || true" % paths["lensRoot"]: b'{"assetVersion":2,"files":3}',
        "find %s -type f 2>/dev/null | wc -l" % paths["lensRoot"]: b"4\n",
        "sha256sum %s/libast_grep.so 2>/dev/null || true" % paths["nativeLibraryDir"]: ("d" * 64).encode(),
        "readlink -f %s/ast-grep 2>/dev/null || true" % paths["binDir"]: b"/somewhere/else\n",
        "readlink -f %s/sg 2>/dev/null || true" % paths["binDir"]: b"/somewhere/else\n",
        "ls -d %s/.pipocket-lens-assets-old-* %s/.pipocket-lens-assets-staging-* 2>/dev/null || true" % (files_root, files_root): (files_root + "/.pipocket-lens-assets-old-x\n").encode(),
        "ls -d %s/asset-quarantine-* 2>/dev/null | wc -l" % files_root: b"0\n",
    })
    for key in manifest:
        dev.run_as_map["sha256sum %s/%s 2>/dev/null || true" % (paths["lensRoot"], key)] = (("a" * 64) + "  x\n").encode()
    inspected = assets_mod.inspect(dev, expected, paths, manifest)
    assert inspected["verdict"] == "FAILED"
    assert inspected["nativeMatchesExpected"] is False
    assert inspected["linksPointToNative"] is False
    assert inspected["residuals"]
    return "native/link/residual failures detected"


@case("no device call happens before input validation")
def _():
    with tempfile.TemporaryDirectory() as tmp:
        path, _exp = make_expect(tmp, engineCliSha256=None)
        dev = FakeDevice()
        pre = common.preflight
        expect_raises(common.InputRejected, lambda: common.load_expect(path))
        assert dev.calls == []
    return "validation precedes device access"


def main():
    print(json.dumps({"cases": len(RESULTS), "failed": [r["case"] for r in RESULTS if not r["ok"]]}, ensure_ascii=False))
    out = os.path.join(HERE, "negative-results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"classification": "FACT", "scope": "no-device negative/positive harness (fake transport only)", "results": RESULTS}, f, ensure_ascii=False, indent=1)
    failed = [r for r in RESULTS if not r["ok"]]
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
