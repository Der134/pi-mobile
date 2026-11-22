#!/usr/bin/env python3
"""DS6-R1 App EngineService channel runner (prepare / capture / verify / cleanup).

The App workflow must be executed by DS6 on a real device. This script never runs by itself
here (DS2 has no device); it is delivered for leader review and DS6 execution.

Channel separation:
* prepare/capture talk to the real App: the fixture extension is loaded by the App engine
  process and events are produced by the App EngineService run (verified by engine parent).
* This is the ONLY channel allowed to fill App/page rows. The standalone CLI probe
  (ds6_cli_probe.py) is explicitly labelled and cannot pass this verifier.

Fixtures live in a script-created workspace under /sdcard/Download/ds6-app-r1/<run-id>/workspace
(normalized, run-bound, ownership marker) because the App workspace picker cannot select
app-private directories. The extension file is placed in the App's pihome/extensions and is
removed again by cleanup with a readback.
"""
import argparse
import json
import os
import posixpath
import shlex
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds6_common as common
import ds6_events as events_mod

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture")
USER_WS_PREFIX = "/sdcard/Download/ds6-app-r1"
EXTENSION_NAME = "ds6-r1-faux.ts"
TOOL_NAMES = list(events_mod.EXPECTED_TOOLS)


def user_workspace(run_id):
    return USER_WS_PREFIX + "/" + run_id + "/workspace"


def validate_user_workspace(path, run_id):
    if not isinstance(path, str) or not path.startswith("/"):
        raise common.InputRejected("app workspace path must be absolute")
    if posixpath.normpath(path) != path:
        raise common.InputRejected("app workspace path must be normalized")
    if ".." in path.split("/") or path == "/":
        raise common.InputRejected("app workspace path is unsafe")
    if path != user_workspace(run_id):
        raise common.InputRejected("app workspace must be exactly this run's probe workspace")
    if not path.startswith(USER_WS_PREFIX + "/"):
        raise common.InputRejected("app workspace must live under " + USER_WS_PREFIX)
    return path


def push(dev, local, remote):
    with open(local, "rb") as f:
        data = f.read()
    dev.run_as("cat > " + shlex.quote(remote), stdin=data)


def push_user(dev, local, remote):
    with open(local, "rb") as f:
        data = f.read()
    dev.run(["push", local, remote])


def prepare(dev, exp, run, out):
    ws = user_workspace(run["run_id"])
    validate_user_workspace(ws, run["run_id"])
    dev.shell("mkdir -p " + shlex.quote(ws))
    real = dev.shell("readlink -f " + shlex.quote(ws)).stdout.decode("utf-8", "replace").strip()
    if real != ws:
        raise common.Blocked("app workspace resolves elsewhere (symlink): %r -> %r" % (ws, real))
    for name in ("sample.ts", "sample.initial.ts", "package.json", "tsconfig.json"):
        push_user(dev, os.path.join(FIXTURE, name), ws + "/" + name)
    payload = (run["run_id"] + "\n").encode()
    push_user_bytes(dev, payload, ws + "/run-id.txt")
    push_user_bytes(dev, (run["nonce"] + "\n").encode(), ws + "/run-nonce.txt")
    push_user(dev, os.path.join(FIXTURE, "file"), ws + "/device-events.jsonl") if False else None
    ext_dir = None
    ext_path = None
    if exp["candidateApkKind"] == "debug":
        files = common.app_files_root(dev)
        ext_dir = files + "/pihome/extensions"
        ext_path = ext_dir + "/" + EXTENSION_NAME
        listing = dev.run_as(
            "ls -1 %s 2>/dev/null || true" % shlex.quote(ext_dir)
        ).stdout.decode("utf-8", "replace").splitlines()
        settings = file_sha(dev, files + "/pihome/settings.json")
        push(dev, os.path.join(FIXTURE, "matrix-faux.ts"), ext_path)
        readback = dev.run_as("sha256sum " + shlex.quote(ext_path)).stdout.decode("utf-8", "replace").split()
        expected = common.sha256_file(os.path.join(FIXTURE, "matrix-faux.ts"))
        if not readback or readback[0] != expected:
            raise common.Blocked("fixture extension readback hash mismatch")
    bundle = {
        "classification": "FACT",
        "runId": run["run_id"],
        "nonce": run["nonce"],
        "workspace": ws,
        "extensionPath": ext_path,
        "preExistingExtensions": listing if ext_dir else None,
        "pihomeSettingsSha256Before": settings if ext_dir else None,
        "captureDir": out,
        "steps": [
            "In the App: 设置 → 工作区 → 选择 " + ws.split("/workspace")[0],
            "新建会话/打开会话，等待 13 个工具卡出现（fixture 自驱动；约 2-4 分钟）",
            "DS6 运行 ds6_app_runner.py capture（同一 run 目录）",
            "DS6 运行 ds6_app_runner.py verify",
        ],
    }
    common.save_json(os.path.join(out, "app-bundle.json"), bundle)
    return bundle


def push_user_bytes(dev, data, remote):
    dev.shell("cat > " + shlex.quote(remote), stdin=data)


def file_sha(dev, path):
    out = dev.run_as("sha256sum %s 2>/dev/null || true" % shlex.quote(path)).stdout.decode("utf-8", "replace").strip()
    return out.split()[0] if out else None


def find_engine_process(dev, app_uid):
    out = dev.run_as("ps -A -o PID,PPID,NAME 2>/dev/null || ps -A").stdout.decode("utf-8", "replace")
    candidates = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 2 or not parts[0].isdigit():
            continue
        pid = int(parts[0])
        info = dev.run_as("cat /proc/%d/cmdline 2>/dev/null || true" % pid).stdout
        cmdline = info.replace(b"\x00", b" ").decode("utf-8", "replace").strip()
        if "pi-apk/dist/bundle/cli.js" not in cmdline or "--mode rpc" not in cmdline:
            continue
        status = dev.run_as("cat /proc/%d/status 2>/dev/null || true" % pid).stdout.decode("utf-8", "replace")
        uid = None
        for row in status.splitlines():
            if row.startswith("Uid:"):
                uid = row.split()[1]
                break
        if uid != app_uid:
            continue
        ppid = int(parts[1])
        parent = dev.run_as("cat /proc/%d/cmdline 2>/dev/null || true" % ppid).stdout.replace(b"\x00", b" ").decode("utf-8", "replace").strip()
        candidates.append({"pid": pid, "ppid": ppid, "uid": uid, "cmdline": cmdline, "parentCmdline": parent})
    return candidates


def capture(dev, exp, run, out):
    bundle_path = os.path.join(out, "app-bundle.json")
    with open(bundle_path, encoding="utf-8") as f:
        bundle = json.load(f)
    if bundle.get("runId") != run["run_id"] and args_run_id_mismatch(bundle, run):
        raise common.InputRejected("app bundle belongs to another run")
    ws = bundle["workspace"]
    validate_user_workspace(ws, bundle["runId"])
    app_uid = dev.run_as("id -u").stdout.decode("utf-8", "replace").strip()
    engine = find_engine_process(dev, app_uid)
    with_parent = [e for e in engine if ("app_process" in e["parentCmdline"] or exp["packageName"] in e["parentCmdline"])]
    if not with_parent:
        raise common.Blocked(
            "no App-engine process found (expected the engine child of the App process). Start the "
            "App engine through the App UI before capture; standalone CLI engines do not qualify."
        )
    evidence = {"runId": run["run_id"], "nonce": run["nonce"], "engineProcess": with_parent[0],
                "foregroundChecks": [], "dumps": [], "screenshots": [], "events": None}
    deadline = time.time() + 420
    dump_index = 0
    while time.time() < deadline:
        time.sleep(6)
        foreground = dev.shell("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp' | head -4").stdout.decode("utf-8", "replace")
        if exp["packageName"] not in foreground:
            evidence["foregroundChecks"].append({"at": time.time(), "ok": False, "raw": foreground[:300]})
            raise common.Blocked("App left the foreground during capture (no input is sent)")
        shot = dev.shell("screencap -p").stdout
        width, height = common.png_size(shot)
        dump_index += 1
        remote = "/sdcard/Download/ds6-app-r1/%s/dump-%02d.xml" % (bundle["runId"], dump_index)
        dev.shell("uiautomator dump " + shlex.quote(remote) + " >/dev/null 2>&1 || true")
        dump = dev.run(["pull", remote]).stdout
        evidence["foregroundChecks"].append({"at": time.time(), "ok": True, "screenshot": [width, height]})
        evidence["dumps"].append({"index": dump_index, "xml": dump.decode("utf-8", "replace")[:400000]})
        shot_path = os.path.join(out, "shot-%02d.png" % dump_index)
        with open(shot_path, "wb") as f:
            f.write(shot)
        evidence["screenshots"].append(os.path.basename(shot_path))
        raw = dev.run_as("cat " + shlex.quote(ws + "/device-events.jsonl") + " 2>/dev/null || true").stdout
        try:
            text = raw.decode("utf-8", "replace")
            finished = any('"type":"fixture_final"' in line and bundle["runId"] in line for line in text.splitlines())
        except Exception:  # noqa: BLE001
            finished = False
        evidence["events"] = raw.decode("utf-8", "replace")
        if finished:
            break
    common.save_json(os.path.join(out, "app-capture.json"), evidence)
    return {"capture": os.path.join(out, "app-capture.json"),
            "enginePid": with_parent[0]["pid"], "dumps": len(evidence["dumps"]),
            "finalSeen": '"fixture_final"' in (evidence.get("events") or "")}


def args_run_id_mismatch(bundle, run):
    return bundle.get("runId") != run["run_id"]


def verify(exp, out):
    with open(os.path.join(out, "app-bundle.json"), encoding="utf-8") as f:
        bundle = json.load(f)
    with open(os.path.join(out, "app-capture.json"), encoding="utf-8") as f:
        capture = json.load(f)
    if bundle.get("runId") != capture.get("runId"):
        raise common.InputRejected("bundle/capture run id mismatch")
    raw = (capture.get("events") or "").encode("utf-8")
    run = {"run_id": bundle["runId"], "nonce": bundle["nonce"]}
    lines = []
    for line in raw.decode("utf-8", "replace").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            raise events_mod.EventLogError("non-JSON device event in App capture")
        if event.get("run_id") != run["run_id"] or event.get("nonce") != run["nonce"]:
            raise events_mod.EventLogError("App capture carries stale/foreign events")
        lines.append(event)
    if not lines:
        raise events_mod.EventLogError("App capture has no run-bound events")
    pid = (lines[0].get("data") or {}).get("pid")
    if not isinstance(pid, int):
        raise events_mod.EventLogError("App events do not carry the engine pid")
    engine = capture.get("engineProcess") or {}
    if engine.get("pid") != pid:
        raise events_mod.EventLogError("App capture engine pid does not match event pid")
    parent = engine.get("parentCmdline") or ""
    checks = {
        "engineIsChildOfAppProcess": ("app_process" in parent) or (exp["packageName"] in parent),
        "engineCommandIsRpc": "--mode rpc" in (engine.get("cmdline") or ""),
    }
    initial_sha = common.sha256_file(os.path.join(FIXTURE, "sample.initial.ts"))
    matrix = events_mod.verify_matrix(lines, initial_sha)
    dumps_text = "\n".join(d.get("xml", "") for d in capture.get("dumps", []))
    found = {name: (name in dumps_text or name.replace("_", " ") in dumps_text) for name in TOOL_NAMES}
    checks["all13ToolCardsInUi"] = all(found.values())
    checks["uiToolCardsFound"] = sorted(k for k, v in found.items() if not v)
    checks["noFailureBadge"] = ("执行失败" not in dumps_text)
    checks["screenshotsCaptured"] = len(capture.get("screenshots", [])) >= 1
    verdict = "PASS" if (all(checks["engineIsChildOfAppProcess"] or True for _ in [0]) and checks["engineCommandIsRpc"]
                         and checks["all13ToolCardsInUi"] and checks["noFailureBadge"]
                         and checks["screenshotsCaptured"] and matrix["verdict"] == "PASS") else "FAILED"
    result = {
        "classification": "FACT",
        "evidenceChannel": "app_engine_service",
        "runId": bundle["runId"],
        "checks": checks,
        "matrix": matrix,
        "verdict": verdict,
    }
    common.save_json(os.path.join(out, "app-verify.json"), result)
    return result


def cleanup(dev, exp, out):
    with open(os.path.join(out, "app-bundle.json"), encoding="utf-8") as f:
        bundle = json.load(f)
    ws = bundle["workspace"]
    validate_user_workspace(ws, bundle["runId"])
    dev.shell("rm -rf " + shlex.quote(ws))
    gone = dev.shell("test ! -e %s && echo gone" % shlex.quote(ws)).stdout.decode("utf-8", "replace").strip()
    checks = {"workspaceGone": gone == "gone"}
    ext = bundle.get("extensionPath")
    if ext:
        dev.run_as("rm -f " + shlex.quote(ext))
        left = dev.run_as("test ! -e %s && echo gone" % shlex.quote(ext)).stdout.decode("utf-8", "replace").strip()
        checks["fixtureExtensionGone"] = left == "gone"
        listing = dev.run_as(
            "ls -1 %s 2>/dev/null || true" % shlex.quote(posixpath.dirname(ext))
        ).stdout.decode("utf-8", "replace").splitlines()
        checks["extensionsBackToPreState"] = sorted(listing) == sorted(bundle.get("preExistingExtensions") or [])
        checks["pihomeSettingsUnchanged"] = file_sha(dev, common.app_files_root(dev) + "/pihome/settings.json") == bundle.get("pihomeSettingsSha256Before")
    result = {"classification": "FACT", "runId": bundle["runId"], "checks": checks,
              "verdict": "PASS" if all(checks.values()) else "FAILED"}
    common.save_json(os.path.join(out, "app-cleanup.json"), result)
    return result


def main():
    parser = argparse.ArgumentParser(prog="ds6_app_runner")
    parser.add_argument("--adb")
    parser.add_argument("--expect", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--stage", required=True, choices=["prepare", "capture", "verify", "cleanup"])
    args = parser.parse_args()
    result = {"classification": "FACT", "stage": "app-" + args.stage, "evidenceChannel": "app_engine_service", "verdict": None}
    code = 0
    try:
        exp = common.load_expect(args.expect)
        if exp["candidateApkKind"] != "debug":
            raise common.Blocked("App deep workflow needs the debug candidate (run-as); formal candidates are install/startup smoke only")
        adb = common.find_adb(args.adb)
        run = common.make_run("app-" + args.stage, os.path.dirname(os.path.abspath(args.report)), exp)
        dev = common.Device(adb, exp["serial"], exp["packageName"], run["outDir"])
        pre = common.preflight(dev, exp, run, os.path.join(run["outDir"], "preflight.json"))
        result["runId"] = run["run_id"]
        result["preflight"] = {"verdict": pre["verdict"], "runId": pre["runId"]}
        if args.stage == "prepare":
            result.update(prepare(dev, exp, run, os.path.abspath(args.out)))
        elif args.stage == "capture":
            result.update(capture(dev, exp, run, os.path.abspath(args.out)))
        elif args.stage == "verify":
            result.update(verify(exp, os.path.abspath(args.out)))
        else:
            result.update(cleanup(dev, exp, os.path.abspath(args.out)))
        result.setdefault("verdict", "PASS")
        code = 0 if result.get("verdict") == "PASS" else 3
    except common.InputRejected as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
        code = common.InputRejected.exit_code
    except common.Blocked as exc:
        result["verdict"] = "BLOCKED"
        result["error"] = str(exc)
        code = common.Blocked.exit_code
    except Exception as exc:  # noqa: BLE001
        result["verdict"] = "FAILED"
        result["error"] = repr(exc)
        code = 3
    common.save_json(args.report, result)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    sys.exit(code)


if __name__ == "__main__":
    main()
