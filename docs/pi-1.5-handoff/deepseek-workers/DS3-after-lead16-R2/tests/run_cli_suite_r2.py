"""DS3-R2 cross-process CLI suite (file-backed scripted transport; SIMULATED only)."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TREE = ROOT / "work"
TOOLS = TREE / "tools"
PY = sys.executable
CHECKS = ROOT / "checks"
LOGS = CHECKS / "cli-logs"
APK = b"FAKE-APK-DEFAULT"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def base_config(root: Path, **over):
    cfg = {
        "deviceSerial": "3B1647011PA00000",
        "package": "com.pipocket.pipoc.debug",
        "apkSha256": sha(APK),
        "fakeProvider": "probe-c1-r2",
        "fakeModel": "c1-r2",
        "evidenceRoot": str(root / "evidence"),
        "gateStateRoot": str(root / "gate"),
        "screenshotSizes": [[1440, 3168], [3168, 1440]],
        "androidCliPath": "C:/fake/AndroidCLI/android.exe",
        "adbPath": "D:/fake/adb.exe",
        "sdk": "D:/fake/sdk",
        "pollSeconds": 0.01,
        "scrollSettleSeconds": 0.0,
        "launchSettleSeconds": 0.0,
        "backgroundSettleSeconds": 0.0,
        "resumeUiSeconds": 20.0,
        "sendEffectSeconds": 8.0,
        "largeTimeoutSeconds": 20.0,
        "modeTimeoutSeconds": 20.0,
        "partialTimeoutSeconds": 20.0,
        "abortSettleSeconds": 20.0,
        "engineStopSeconds": 20.0,
        "engineStartSeconds": 20.0,
        "processPollSeconds": 0.01,
        "disconnectSettleSeconds": 20.0,
        "pauseReobserveSeconds": 20.0,
        "stablePolls": 3,
        "offscreenMaxScrolls": 3,
        "promptLarge": "C1R2 large",
        "promptSuccess": "C1R2 success",
        "promptError": "C1R2 error",
        "promptAbort": "C1R2 abort",
        "promptInterrupt": "C1R2 interrupt",
        "promptInterruptTools": "C1R2 interrupt-tools",
        "fixtureRequestLog": str(root / "fixture" / "requests.jsonl"),
    }
    cfg.update(over)
    for key in ("evidenceRoot", "gateStateRoot"):
        Path(cfg[key]).mkdir(parents=True, exist_ok=True)
    Path(cfg["fixtureRequestLog"]).parent.mkdir(parents=True, exist_ok=True)
    Path(cfg["fixtureRequestLog"]).touch()
    return cfg


def write_world(path: Path, opts: dict):
    path.write_text(json.dumps({"kind": "ds3r1-fake-world", "opts": opts, "state": None},
                               indent=1, sort_keys=True), encoding="utf8")


def read_world(path: Path):
    return json.loads(path.read_text(encoding="utf8"))


def patch_world_state(path: Path, mutate):
    spec = read_world(path)
    state = spec.get("state") or {}
    mutate(state)
    spec["state"] = state
    path.write_text(json.dumps(spec, indent=1, sort_keys=True), encoding="utf8")


def run_cli(case, tag, cfg_path, world_path, resume=False, approve=None, timeout=240):
    cmd = [PY, "-X", "utf8", "-B", "-m", "ds3r1.cli_lifecycle", case,
           "--config", str(cfg_path), "--tag", tag, "--fake-world", str(world_path)]
    if resume:
        cmd.append("--resume")
    if approve:
        cmd += ["--approve-visual", approve]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(TOOLS)
    started = time.strftime("%Y-%m-%dT%H:%M:%S")
    proc = subprocess.run(cmd, cwd=str(TOOLS), env=env, capture_output=True, text=True,
                          encoding="utf8", errors="replace", timeout=timeout)
    LOGS.mkdir(parents=True, exist_ok=True)
    stem = "%s-%s-%s" % (case, "resume" if resume else "fresh", int(time.time() * 1000) % 100000)
    (LOGS / (stem + ".stdout.log")).write_text(proc.stdout, encoding="utf8")
    (LOGS / (stem + ".stderr.log")).write_text(proc.stderr, encoding="utf8")
    payload = None
    for line in reversed(proc.stdout.strip().splitlines()):
        try:
            payload = json.loads(line)
            break
        except json.JSONDecodeError:
            continue
    return {"case": case, "resume": resume, "approve": approve, "argv": cmd,
            "cwd": str(TOOLS), "startedAt": started, "exit": proc.returncode,
            "status": (payload or {}).get("status"), "payload": payload,
            "stdoutLog": str(LOGS / (stem + ".stdout.log")),
            "stderrLog": str(LOGS / (stem + ".stderr.log")),
            "stderrTail": proc.stderr[-1500:]}


def drive(case, tag, name, world_opts, config_over=None, max_pauses=8):
    base = CHECKS / "cli" / name
    if base.exists():
        shutil.rmtree(base)
    cfg = base_config(base, **(config_over or {}))
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, world_opts)
    invocations = []
    sends = []
    result = run_cli(case, tag, cfg_path, world_path)
    invocations.append(result)
    sends.append(len((read_world(world_path).get("state") or {}).get("sends") or []))
    pauses = 0
    while result.get("status") == "PAUSED_FOR_VISUAL_REVIEW" and pauses < max_pauses:
        pauses += 1
        pending = ((result.get("payload") or {}).get("pendingVisual") or {})
        sha256 = pending.get("sha256")
        if not sha256:
            break
        result = run_cli(case, tag, cfg_path, world_path, resume=True, approve=sha256)
        invocations.append(result)
        sends.append(len((read_world(world_path).get("state") or {}).get("sends") or []))
    verdict = {"name": name, "case": case, "tag": tag, "root": str(base),
               "invocations": invocations, "pauses": pauses, "sends": sends,
               "finalStatus": result.get("status"), "finalExit": result.get("exit"),
               "evidenceClass": ((result.get("payload") or {}).get("result") or {})
               .get("evidenceClass"),
               "resultPath": str(Path(cfg["evidenceRoot"]) / "RESULT.json"),
               "cfg": cfg, "worldPath": str(world_path)}
    if Path(verdict["resultPath"]).exists():
        verdict["runState"] = json.loads(Path(verdict["resultPath"]).read_text(encoding="utf8"))
    verdict["worldState"] = read_world(world_path).get("state") or {}
    return verdict


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf8")) if Path(path).exists() else {}


def check(name, ok, expected, actual):
    return {"name": name, "pass": bool(ok), "expected": expected, "actual": actual}


def screenshots_bound(run_state, round_ids):
    problems = []
    entries = run_state.get("screenshots") or {}
    for tag, entry in entries.items():
        binding = entry.get("runBinding") or {}
        if binding.get("roundId") not in round_ids:
            problems.append("%s: roundId %r not in %r"
                            % (tag, binding.get("roundId"), sorted(round_ids)))
        if not binding.get("apkSha256"):
            problems.append("%s: no APK binding" % tag)
        if not binding.get("cardHashes"):
            problems.append("%s: no bound card state" % tag)
        expected_identity = (run_state.get("identity") or {}).get("identitySha256")
        if binding.get("identitySha256") != expected_identity:
            problems.append("%s: run identity binding differs" % tag)
    return problems, sorted(entries)


def case_c_early():
    v = drive("case-c", "CLI-C", "case-c-early", {})
    state = v.get("runState") or {}
    phases = {p.get("name"): p.get("status") for p in state.get("phases") or []}
    rounds = sorted(state.get("rounds") or {})
    verdicts = state.get("verdicts") or {}
    early_verdict = verdicts.get(rounds[0], {}) if rounds else {}
    open_detail = None
    for p in state.get("phases") or []:
        if p.get("name") == "C6-accept-early-open":
            open_detail = p.get("detail")
    checks = [
        check("early-stage-non-pass", v["finalStatus"] != "PASS" and v["finalExit"] != 0,
              {"status": "non-PASS"}, {"status": v["finalStatus"], "exit": v["finalExit"]}),
        check("early-phase-status-open",
              phases.get("C6-accept-early-open") == "OPEN_EARLY_TRUNCATION",
              "OPEN_EARLY_TRUNCATION", phases.get("C6-accept-early-open")),
        check("early-verdict-open",
              early_verdict.get("status") == "OPEN_EARLY_TRUNCATION",
              "OPEN_EARLY_TRUNCATION", early_verdict.get("status")),
        check("early-open-items", bool((open_detail or {}).get("openItems")),
              "tool_started/image_kept/cancel_recovery", open_detail),
        check("early-one-pause", v["pauses"] == 1, 1, v["pauses"]),
        check("early-no-final-pass-in-invocations",
              all(i.get("status") != "PASS" for i in v["invocations"]), True,
              [i.get("status") for i in v["invocations"]]),
    ]
    return v, checks


def case_c_tools():
    v = drive("case-c-tools", "CLI-CT", "case-c-tools", {})
    state = v.get("runState") or {}
    rounds = state.get("rounds") or {}
    ids = sorted(rounds)
    bindings = state.get("bindings") or {}
    ids1 = set((bindings.get(ids[0]) or {}).get("toolIds") or []) if ids else set()
    ids2 = set((bindings.get(ids[1]) or {}).get("toolIds") or []) if len(ids) > 1 else set()
    round_two = state.get("roundTwo") or {}
    shot_problems, shot_tags = screenshots_bound(state, set(ids))
    verdicts = state.get("verdicts") or {}
    checks = [
        check("final-status-pass", v["finalStatus"] == "PASS" and v["finalExit"] == 0,
              {"status": "PASS", "exit": 0}, {"status": v["finalStatus"], "exit": v["finalExit"]}),
        check("two-pauses", v["pauses"] == 2, 2, v["pauses"]),
        check("two-rounds", ids == ["case-c-tools-interrupt-tools-r01",
                                    "case-c-tools-success-r01"],
              ["case-c-tools-interrupt-tools-r01", "case-c-tools-success-r01"], ids),
        check("no-resend", v["sends"] == [1, 2, 2], [1, 2, 2], v["sends"]),
        check("tool-started-verdict-pass",
              verdicts.get(ids[0], {}).get("status") == "PASS", "PASS",
              verdicts.get(ids[0], {}).get("status")),
        check("round2-verdict-pass",
              verdicts.get(ids[1], {}).get("status") == "PASS" if len(ids) > 1 else False,
              "PASS", {i: verdicts.get(i, {}).get("status") for i in ids}),
        check("ids-disjoint", bool(ids1) and not (ids1 & ids2),
              "disjoint", {"round1": sorted(ids1), "round2": sorted(ids2)}),
        check("old-tool-started-cards-kept",
              round_two.get("oldToolStartedCardsKept") is True, True,
              round_two.get("oldToolStartedCardsKept")),
        check("screenshots-bound", not shot_problems, [], {"tags": shot_tags,
                                                           "problems": shot_problems}),
        check("simulated-label", state.get("evidenceClass") == "SIMULATED", "SIMULATED",
              state.get("evidenceClass")),
    ]
    return v, checks


def case_d():
    v = drive("case-d", "CLI-D", "case-d-positive", {})
    state = v.get("runState") or {}
    rounds = state.get("rounds") or {}
    ids = sorted(rounds)
    bindings = state.get("bindings") or {}
    ids1 = set((bindings.get(ids[0]) or {}).get("toolIds") or []) if ids else set()
    ids2 = set((bindings.get(ids[1]) or {}).get("toolIds") or []) if len(ids) > 1 else set()
    shot_problems, shot_tags = screenshots_bound(state, set(ids))
    checks = [
        check("final-status-pass", v["finalStatus"] == "PASS" and v["finalExit"] == 0,
              {"status": "PASS", "exit": 0}, {"status": v["finalStatus"], "exit": v["finalExit"]}),
        check("two-pauses", v["pauses"] == 2, 2, v["pauses"]),
        check("no-resend", v["sends"] == [1, 2, 2], [1, 2, 2], v["sends"]),
        check("rounds-independent", ids == ["case-d-success-r01", "case-d-success-r02"],
              ["case-d-success-r01", "case-d-success-r02"], ids),
        check("ids-disjoint", bool(ids1) and not (ids1 & ids2), "disjoint",
              {"round1": sorted(ids1), "round2": sorted(ids2)}),
        check("screenshots-bound", not shot_problems, [], {"tags": shot_tags,
                                                           "problems": shot_problems}),
        check("verdicts-pass", all((state.get("verdicts") or {}).get(i, {}).get("status")
                                   == "PASS" for i in ids), "both PASS",
              {i: (state.get("verdicts") or {}).get(i, {}).get("status") for i in ids}),
    ]
    return v, checks


def case_e():
    v = drive("case-e", "CLI-E", "case-e-positive", {})
    state = v.get("runState") or {}
    rounds = state.get("rounds") or {}
    ids = sorted(rounds)
    before = state.get("engineBefore") or {}
    after = state.get("engineAfter") or {}
    stopped = state.get("engineStopped") or {}
    started = state.get("engineStarted") or {}
    final_process = state.get("finalProcess") or {}
    watched = (stopped.get("process") or {}).get("watched") or {}
    shot_problems, shot_tags = screenshots_bound(state, set(ids))
    checks = [
        check("final-status-pass", v["finalStatus"] == "PASS" and v["finalExit"] == 0,
              {"status": "PASS", "exit": 0}, {"status": v["finalStatus"], "exit": v["finalExit"]}),
        check("one-pause", v["pauses"] == 1, 1, v["pauses"]),
        check("old-pid-dead-after-stop",
              not any(info.get("alive") for info in watched.values()), "all dead",
              {pid: info.get("alive") for pid, info in watched.items()}),
        check("engine-new-identity",
              before.get("pid") != after.get("pid")
              and before.get("startTime") != after.get("startTime"), "different pid+start",
              {"before": [before.get("pid"), before.get("startTime")],
               "after": [after.get("pid"), after.get("startTime")]}),
        check("started-process-matches",
              ((started.get("process") or {}).get("engine") or {}).get("pid")
              == after.get("pid"), after.get("pid"),
              ((started.get("process") or {}).get("engine") or {}).get("pid")),
        check("post-pause-identity-unchanged",
              (final_process.get("engine") or {}).get("startTime") == after.get("startTime")
              and (final_process.get("engine") or {}).get("pid") == after.get("pid"),
              "same pid+start", final_process.get("engine")),
        check("screenshots-bound", not shot_problems, [], {"tags": shot_tags,
                                                           "problems": shot_problems}),
        check("verdicts-pass", all((state.get("verdicts") or {}).get(i, {}).get("status")
                                   == "PASS" for i in ids), "both PASS",
              {i: (state.get("verdicts") or {}).get(i, {}).get("status") for i in ids}),
    ]
    return v, checks


def neg_pause_swap_cards():
    name = "neg-c-tools-swap-cards"
    base = CHECKS / "cli" / name
    if base.exists():
        shutil.rmtree(base)
    cfg = base_config(base)
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, {})
    first = run_cli("case-c-tools", "CLI-SWAP", cfg_path, world_path)
    pending = ((first.get("payload") or {}).get("pendingVisual") or {})
    sha256 = pending.get("sha256")
    swapped = []

    def mutate(state):
        cards = list(state.get("cards") or [])
        swapped.extend(cards[-3:])
        state["cards"] = cards[:-3] + [c.replace("6.0s", "9.9s") for c in cards[-3:]]
    patch_world_state(world_path, mutate)
    resumed = run_cli("case-c-tools", "CLI-SWAP", cfg_path, world_path, resume=True,
                      approve=sha256)
    return {"name": name, "first": first, "resumed": resumed, "checks": [
        check("swap-approval-blocked",
              resumed.get("status") == "BLOCKED" and resumed.get("exit") == 4,
              {"status": "BLOCKED", "exit": 4},
              {"status": resumed.get("status"), "exit": resumed.get("exit")}),
        check("no-progress-in-run", first.get("status") == "PAUSED_FOR_VISUAL_REVIEW",
              "PAUSED", first.get("status")),
    ]}


def neg_case_e_identity_change():
    name = "neg-e-identity-change"
    base = CHECKS / "cli" / name
    if base.exists():
        shutil.rmtree(base)
    cfg = base_config(base)
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, {})
    first = run_cli("case-e", "CLI-EID", cfg_path, world_path)
    pending = ((first.get("payload") or {}).get("pendingVisual") or {})
    sha256 = pending.get("sha256")

    def mutate(state):
        state["engine_start_ticks"] = int(state.get("engine_start_ticks") or 0) + 777
        state["engine_pid"] = int(state.get("engine_pid") or 0)   # same PID, new start
    patch_world_state(world_path, mutate)
    resumed = run_cli("case-e", "CLI-EID", cfg_path, world_path, resume=True,
                      approve=sha256)
    return {"name": name, "first": first, "resumed": resumed, "checks": [
        check("identity-change-rejected",
              resumed.get("status") in ("FAILED", "BLOCKED") and resumed.get("exit") in (1, 4),
              {"status": "FAILED/BLOCKED", "exit": "1/4"},
              {"status": resumed.get("status"), "exit": resumed.get("exit")}),
    ]}


def neg_case_c_tools_image(name, world_opts, expect_status, expect_exit):
    v = drive("case-c-tools", "CLI-" + name[-5:], name, world_opts, max_pauses=4)
    return {"name": name, "drive": v, "checks": [
        check(name + "-status", v["finalStatus"] == expect_status
              and v["finalExit"] == expect_exit,
              {"status": expect_status, "exit": expect_exit},
              {"status": v["finalStatus"], "exit": v["finalExit"]}),
    ]}


def driver_phase_crash():
    name = "neg-phase-crash-resume"
    base = CHECKS / "cli" / name
    if base.exists():
        shutil.rmtree(base)
    cfg = base_config(base)
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, {})
    driver = ROOT / "tests" / "phase_crash_driver.py"
    env = dict(os.environ)
    env["PYTHONPATH"] = str(TOOLS)
    proc = subprocess.run([PY, "-X", "utf8", "-B", str(driver), str(cfg_path),
                           str(world_path), "CLI-CRASH"], cwd=str(TOOLS), env=env,
                          capture_output=True, text=True, encoding="utf8",
                          errors="replace", timeout=180)
    sends_after_driver = len((read_world(world_path).get("state") or {}).get("sends") or [])
    resumed = run_cli("case-d", "CLI-CRASH", cfg_path, world_path, resume=True)
    state = load_json(Path(cfg["gateStateRoot"]) / "run-state.json")
    sends = len((read_world(world_path).get("state") or {}).get("sends") or [])
    rounds = sorted(state.get("rounds") or {})
    return {"name": name, "driverExit": proc.returncode,
            "driverStderr": proc.stderr[-800:], "resumed": resumed,
            "checks": [
                check("driver-left-sent-record", sends_after_driver == 1, 1,
                      sends_after_driver),
                check("resume-no-resend", sends == 1, 1, sends),
                check("single-round-id", rounds == ["case-d-success-r01"],
                      ["case-d-success-r01"], rounds),
                check("phase-round-mapping-persisted",
                      (state.get("phaseRounds") or {}).get("2") == "case-d-success-r01",
                      "case-d-success-r01",
                      (state.get("phaseRounds") or {}).get("2")),
            ]}


def main():
    CHECKS.mkdir(parents=True, exist_ok=True)
    reports = {}
    vc, cc = case_c_early()
    reports["case-c-early"] = {"drive": vc, "checks": cc}
    vct, cct = case_c_tools()
    reports["case-c-tools"] = {"drive": vct, "checks": cct}
    vd, cd = case_d()
    reports["case-d"] = {"drive": vd, "checks": cd}
    ve, ce = case_e()
    reports["case-e"] = {"drive": ve, "checks": ce}
    reports["neg-swap-cards"] = neg_pause_swap_cards()
    reports["neg-e-identity-change"] = neg_case_e_identity_change()
    reports["neg-c-tools-good"] = neg_case_c_tools_image("neg-c-tools-good", {}, "PASS", 0)
    reports["neg-c-tools-missing-image"] = neg_case_c_tools_image(
        "neg-c-tools-missing-image", {"include_images": False}, "FAILED", 1)
    reports["neg-c-tools-metadata-missing"] = neg_case_c_tools_image(
        "neg-c-tools-metadata-missing", {"fixture_metadata": "missing"}, "BLOCKED", 4)
    reports["neg-phase-crash-resume"] = driver_phase_crash()
    all_checks = []
    for report in reports.values():
        all_checks.extend(report.get("checks") or [])
    summary = {"checks": len(all_checks),
               "passed": sum(1 for item in all_checks if item["pass"]),
               "failed": [item["name"] for item in all_checks if not item["pass"]]}
    out = CHECKS / "cli-suite-r2.json"
    out.write_text(json.dumps({"summary": summary, "reports": reports}, indent=1,
                              ensure_ascii=False), encoding="utf8")
    print(json.dumps({"out": str(out), "summary": summary,
                      "statuses": {k: {"status": (v.get("drive") or v).get("finalStatus"),
                                       "exit": (v.get("drive") or v).get("finalExit")}
                                   for k, v in reports.items()}},
                     ensure_ascii=False))
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
