#!/usr/bin/env python3
"""DS6-R1 standalone CLI channel probe (NOT App/page evidence).

This launches the fixed pi engine through a run-as shell with the fixture extension and
verifies the 13 lens tools from real events. It is deliberately labelled
evidenceChannel=standalone_cli_not_app: it can never fill an App or page final-state row,
which requires the App EngineService workflow in APP-WORKFLOW.md and ds6_app_evidence.py.

Every stage runs its own preflight; the workspace and the process are bound to a run id and
verified before any kill or delete.
"""
import argparse
import json
import os
import shlex
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds6_common as common
import ds6_events as events_mod
import ds6_pid as pid_mod
import ds6_workspace as workspace_mod

FIXTURE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture")
PUSH_FILES = ("sample.ts", "sample.initial.ts", "package.json", "tsconfig.json")


def push_file(dev, local, remote):
    with open(local, "rb") as f:
        data = f.read()
    dev.run_as("cat > " + shlex.quote(remote), stdin=data)


def prepare_workspace(dev, paths, run):
    ws = workspace_mod.create_workspace(dev, paths["files"], run)
    for name in PUSH_FILES:
        push_file(dev, os.path.join(FIXTURE_DIR, name), ws + "/" + name)
    fixture = "fresh-faux.ts" if run["stage"].startswith("fresh") else "matrix-faux.ts"
    push_file(dev, os.path.join(FIXTURE_DIR, fixture), ws + "/" + fixture)
    with open(os.path.join(FIXTURE_DIR, "sample.initial.ts"), "rb") as f:
        initial_sha = common.sha256_bytes(f.read())
    return ws, initial_sha


def launch(dev, paths, run, workspace, fixture, stage_env, app_uid, timeout):
    events_path = workspace + "/device-events.jsonl"
    boundary = events_mod.event_log_size(dev, events_path)
    out_path = workspace + "/engine-out.jsonl"
    err_path = workspace + "/engine-err.log"
    pid_path = workspace + "/engine.pid"
    env = {
        "HOME": paths["files"],
        "PI_CODING_AGENT_DIR": workspace + "/pihome",
        "PI_LENS_HOME": workspace + "/pihome/pi-lens-state",
        "PIPOCKET_LENS_PACKAGE_ROOT": paths["lensRoot"] + "/npm/node_modules/pi-lens",
        "PIPOCKET_LENS_TOOLS_DIR": paths["lensTools"],
        "PI_LENS_DISABLE_TOOL_INSTALL": "1",
        "DS6_RUN_ID": run["run_id"],
        "DS6_RUN_NONCE": run["nonce"],
        "DS6_PROJECT_ROOT": workspace,
        "TMPDIR": paths["files"],
    }
    env.update(stage_env)
    envs = " ".join(k + "=" + shlex.quote(v) for k, v in env.items())
    command = (
        "cd " + shlex.quote(workspace)
        + " && echo $$ > " + shlex.quote(pid_path)
        + " && exec env " + envs
        + " " + shlex.quote(paths["native"]) + " " + shlex.quote(paths["cli"])
        + " --mode rpc --no-session --offline --approve"
        + " --extension " + shlex.quote(paths["lensIndex"])
        + " --extension " + shlex.quote(workspace + "/" + fixture)
        + " < /dev/null > " + shlex.quote(out_path)
        + " 2> " + shlex.quote(err_path)
    )
    dev.run_as("sh -c " + shlex.quote(command) + " > /dev/null 2>&1 &", timeout=30)
    deadline = time.time() + timeout
    collected = None
    while time.time() < deadline:
        time.sleep(6)
        try:
            collected = events_mod.collect_events(
                dev, events_path, boundary, run, expected_nonce=run["nonce"]
            )
        except common.Blocked:
            collected = None
            continue
        types = {e.get("type") for e in collected["events"]}
        if "fixture_final" in types:
            break
        if {"blocked", "error"} & types:
            break
    if collected is None:
        raise common.Blocked("engine produced no run-bound events within %ss" % timeout)
    pid_text = dev.run_as("cat " + shlex.quote(pid_path) + " 2>/dev/null || true").stdout.decode(
        "utf-8", "replace"
    ).strip()
    pid = int(pid_text) if pid_text.isdigit() else None
    identity = None
    if pid is not None:
        try:
            identity = pid_mod.record_identity(dev, workspace, run, pid, app_uid, workspace)
        except common.Blocked as exc:
            identity = {"error": str(exc), "pid": pid}
    kill = pid_mod.verified_kill(dev, workspace, run, app_uid)
    stdout_tail = dev.run_as("tail -c 4000 " + shlex.quote(out_path) + " 2>/dev/null || true").stdout.decode(
        "utf-8", "replace"
    )
    stderr_tail = dev.run_as("tail -c 4000 " + shlex.quote(err_path) + " 2>/dev/null || true").stdout.decode(
        "utf-8", "replace"
    )
    return {
        "boundary": boundary,
        "events": collected,
        "identity": identity,
        "kill": kill,
        "stdoutTail": stdout_tail,
        "stderrTail": stderr_tail,
        "eventCount": len(collected["events"]),
    }


def state_proof(dev, workspace):
    home = workspace + "/pihome"
    out = dev.run_as(
        "test -e %s && echo present || echo absent; find %s -type f 2>/dev/null | wc -l; find %s -type f 2>/dev/null | sort | sha256sum | cut -d' ' -f1"
        % (shlex.quote(home), shlex.quote(home), shlex.quote(home))
    ).stdout.decode("utf-8", "replace").strip().splitlines()
    return {
        "piHomePresent": bool(out) and out[0] == "present",
        "piHomeFileCount": int(out[1]) if len(out) > 1 and out[1].isdigit() else None,
        "piHomeTreeSha256": out[2] if len(out) > 2 else None,
    }


def main_impl(dev, exp, run, pre, argv):
    if exp["candidateApkKind"] != "debug":
        raise common.Blocked(
            "standalone CLI probe needs a debuggable candidate (run-as); formal candidates must use "
            "the App workflow and are reported separately"
        )
    paths = common.resolve_paths(dev, exp)
    app_uid = dev.run_as("id -u").stdout.decode("utf-8", "replace").strip()
    if not app_uid.isdigit():
        raise common.Blocked("cannot read app uid via run-as")
    workspace, initial_sha = prepare_workspace(dev, paths, run)
    result = {
        "evidenceChannel": "standalone_cli_not_app",
        "runId": run["run_id"],
        "workspace": workspace,
        "initialSampleSha256": initial_sha,
        "devicePaths": {k: paths[k] for k in ("cli", "lensIndex", "lensTools", "native", "nativeLibraryDir")},
        "runs": [],
    }
    try:
        if run["stage"] == "cli-matrix":
            launched = launch(dev, paths, run, workspace, "matrix-faux.ts", {}, app_uid, 420)
            verified = events_mod.verify_matrix(launched["events"]["events"], initial_sha)
            result.update(
                {
                    "launch": {k: launched[k] for k in ("boundary", "eventCount", "kill", "identity")},
                    "stderrTail": launched["stderrTail"],
                    "verification": verified,
                    "stateAfter": state_proof(dev, workspace),
                }
            )
            result["verdict"] = "PASS" if verified["verdict"] == "PASS" else "FAILED"
        elif run["stage"] == "cli-fresh":
            # One series, three independent run identities: A/B/C never reuse one run id.
            series = common.make_series(exp, run["outDir"], fixture="fresh", fresh=True)
            result["seriesId"] = series["seriesId"]
            runs = []
            for label, stage in (("A", "defer"), ("B", "observe"), ("C", "verify")):
                stage_run = common.new_stage_identity(series, label=label, fresh_stage=stage)
                state_before = state_proof(dev, workspace)
                launched = launch(
                    dev, paths, stage_run, workspace, "fresh-faux.ts",
                    {"DS6_FRESH_STAGE": stage}, app_uid, 420,
                )
                runs.append(
                    {
                        "label": label,
                        "runId": stage_run["run_id"],
                        "pid": launched["events"]["pid"],
                        "events": launched["events"]["events"],
                        "piLensHome": workspace + "/pihome/pi-lens-state",
                        "workspace": workspace,
                        "kill": launched["kill"],
                        "stateBefore": state_before,
                        "stateAfter": state_proof(dev, workspace),
                    }
                )
            verified = events_mod.verify_fresh(runs, initial_sha)
            result["runs"] = [
                {k: r[k] for k in ("label", "pid", "kill", "stateBefore", "stateAfter")} for r in runs
            ]
            result["verification"] = verified
            result["verdict"] = "PASS" if verified["verdict"] == "PASS" else "FAILED"
        else:
            raise common.InputRejected("unsupported stage %r" % run["stage"])
        return result
    finally:
        try:
            workspace_mod.cleanup_workspace(dev, workspace, paths["files"], run)
            result["workspaceCleanup"] = "confirmed-gone"
        except (common.Blocked, common.InputRejected) as exc:
            result["workspaceCleanup"] = "UNKNOWN: %s" % exc


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="ds6_cli_probe")
    parser.add_argument("--adb")
    parser.add_argument("--expect", required=True)
    parser.add_argument("--stage", required=True, choices=["cli-matrix", "cli-fresh"])
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    result = {"classification": "FACT", "stage": args.stage, "evidenceChannel": "standalone_cli_not_app", "verdict": None}
    code = 0
    try:
        exp = common.load_expect(args.expect)
        adb = common.find_adb(args.adb)
        run = common.make_run(args.stage, os.path.dirname(os.path.abspath(args.report)), exp)
        dev = common.Device(adb, exp["serial"], exp["packageName"], run["outDir"])
        pre = common.preflight(dev, exp, run, os.path.join(run["outDir"], "preflight.json"))
        result["runId"] = run["run_id"]
        result["preflight"] = {"verdict": pre["verdict"], "runId": pre["runId"]}
        result.update(main_impl(dev, exp, run, pre, []) or {})
        if result.get("verdict") is None:
            result["verdict"] = "FAILED"
            result["error"] = "stage returned no verdict"
        code = 0 if result.get("verdict") == "PASS" else 3
    except common.InputRejected as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
        code = common.InputRejected.exit_code
    except common.Blocked as exc:
        result["verdict"] = "BLOCKED"
        result["error"] = str(exc)
        code = common.Blocked.exit_code
    common.save_json(args.report, result)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    sys.exit(code)
