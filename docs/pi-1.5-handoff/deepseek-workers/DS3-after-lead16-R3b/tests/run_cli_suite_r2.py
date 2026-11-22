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
        "fixtureFollowupSeconds": 5.0,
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


def check(name, ok, expected, actual, phase="original"):
    return {"name": name, "pass": bool(ok), "expected": expected, "actual": actual,
            "phase": phase}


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
    # the follow-up request is a second HTTP request sent only after the tools ran; model
    # that delay so the bounded wait in K3 is exercised, not assumed instantaneous.
    v = drive("case-c-tools", "CLI-CT", "case-c-tools", {"followup_delay_ms": 250})
    state = v.get("runState") or {}
    rounds = state.get("rounds") or {}
    ids = sorted(rounds)
    bindings = state.get("bindings") or {}
    ids1 = set((bindings.get(ids[0]) or {}).get("toolIds") or []) if ids else set()
    ids2 = set((bindings.get(ids[1]) or {}).get("toolIds") or []) if len(ids) > 1 else set()
    round_two = state.get("roundTwo") or {}
    shot_problems, shot_tags = screenshots_bound(state, set(ids))
    verdicts = state.get("verdicts") or {}
    # R3: the real two-request contract is visible in the persisted metadata and in the
    # bounded wait the case performed before it required the follow-up row.
    meta = state.get("disconnectTools") or {}
    tool_req = meta.get("toolRequest") or {}
    follow = meta.get("followup") or {}
    first_serial, follow_serial = tool_req.get("serial"), follow.get("serial")
    row_ids = sorted(str(x) for x in (follow.get("toolIds") or []))
    real_ids = sorted(str(x) for x in ids1)
    k3_detail = None
    for phase in state.get("phases") or []:
        if phase.get("name") == "K3-send-interrupt-tools":
            k3_detail = phase.get("detail") or {}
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
        check("request-contract-two-serials",
              isinstance(first_serial, int) and first_serial > 0
              and follow_serial == first_serial + 1
              and follow.get("fixtureIndex") == tool_req.get("fixtureIndex", -1) + 1,
              "tool request+follow-up are two consecutive HTTP request serials",
              {"toolRequestSerial": first_serial, "followupSerial": follow_serial,
               "toolIndex": tool_req.get("fixtureIndex"),
               "followupIndex": follow.get("fixtureIndex")}, phase="R3-added"),
        check("followup-toolIds-match-session",
              bool(row_ids) and row_ids == real_ids,
              sorted(str(x) for x in ids1), row_ids, phase="R3-added"),
        check("followup-waited-bounded",
              isinstance(k3_detail, dict) and k3_detail.get("waitedPolls", 0) >= 1
              and k3_detail.get("rows") == 2
              and isinstance(tool_req.get("at"), int)
              and isinstance(follow.get("at"), int)
              and follow["at"] - tool_req["at"] >= 200,
              {"rows": 2, "waitedPollsAtLeast": 1, "followupDelayAtLeastMs": 200},
              {"rows": (k3_detail or {}).get("rows"),
               "waitedPolls": (k3_detail or {}).get("waitedPolls"),
               "arrivalDeltaMs": (follow.get("at") - tool_req.get("at")
                                  if isinstance(tool_req.get("at"), int)
                                  and isinstance(follow.get("at"), int) else None)},
              phase="R3-added"),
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


def _run_driver(cfg_path, world_path, tag, boundary, fault=None):
    driver = ROOT / "tests" / "phase_crash_driver.py"
    env = dict(os.environ)
    env["PYTHONPATH"] = str(TOOLS)
    argv = [PY, "-X", "utf8", "-B", str(driver), str(cfg_path), str(world_path), tag,
            boundary]
    if fault:
        argv.append(fault)
    proc = subprocess.run(argv, cwd=str(TOOLS), env=env, capture_output=True, text=True,
                          encoding="utf8", errors="replace", timeout=240)
    marker = None
    for line in reversed((proc.stdout or "").strip().splitlines()):
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if payload.get("status") == "DRIVER-STOPPED-AFTER-SEND":
            marker = payload
            break
    return {"boundary": boundary, "fault": fault, "argv": argv, "cwd": str(TOOLS),
            "exit": proc.returncode, "marker": marker,
            "stdoutLog": (proc.stdout or "")[-2500:], "stderrLog": (proc.stderr or "")[-1500:]}


def _approve_through(case, tag, cfg_path, world_path, result, max_pauses=4):
    """Drive the visual-review pauses of a real CLI run; return invocations and final."""
    invocations = [result]
    pauses = 0
    while result.get("status") == "PAUSED_FOR_VISUAL_REVIEW" and pauses < max_pauses:
        pauses += 1
        pending = (result.get("payload") or {}).get("pendingVisual") or {}
        sha256 = pending.get("sha256")
        if not sha256:
            break
        result = run_cli(case, tag, cfg_path, world_path, resume=True, approve=sha256)
        invocations.append(result)
    return invocations, result


def driver_boundary(boundary, driver_fault=None, resume_tag="CLI-CRASH", full=True):
    """Recover a CaseD send phase after a named persisted boundary.

    committed : the send phase returned (round record + phase mapping persisted);
    held      : sends.json was persisted but the send effect was not observed in its
                window, so the round record/phase commit never happened.  This is the
                earlier adoption branch; both are constructed cross-process boundary
                simulations, never a real process kill.

    Test-only injection points (used by the negative gate tests):
      driver_fault : 'wrong_marker' or 'early_exit' makes the driver misbehave so the
                     gate must fail;
      resume_tag   : a foreign tag makes the resume identity gate reject the run.
    """
    suffix = ""
    if driver_fault:
        suffix += "-fault-" + driver_fault.replace("_", "-")
    if resume_tag != "CLI-CRASH":
        suffix += "-foreign-tag"
    name = ("neg-phase-crash-resume" if boundary == "committed"
            else "neg-phase-crash-early-adopt") + suffix
    base = CHECKS / "cli" / name
    if base.exists():
        shutil.rmtree(base)
    over = {"sendEffectSeconds": 0.4} if boundary == "held" else {}
    cfg = base_config(base, **over)
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, {"hold_send_effect": True} if boundary == "held" else {})
    driver = _run_driver(cfg_path, world_path, "CLI-CRASH", boundary, driver_fault)
    marker = driver.get("marker") or {}
    sends_after_driver = len((read_world(world_path).get("state") or {}).get("sends") or [])
    state_driver = load_json(Path(cfg["gateStateRoot"]) / "run-state.json")
    resumed = run_cli("case-d", resume_tag, cfg_path, world_path, resume=True)
    state = load_json(Path(cfg["gateStateRoot"]) / "run-state.json")
    sends = len((read_world(world_path).get("state") or {}).get("sends") or [])
    rounds = sorted(state.get("rounds") or {})
    round_record = (state.get("rounds") or {}).get("case-d-success-r01") or {}
    pending = ((resumed.get("payload") or {}).get("pendingVisual") or {})
    pending_round = (pending.get("runBinding") or {}).get("roundId")
    paused_ok = (resumed.get("status") == "PAUSED_FOR_VISUAL_REVIEW"
                 and resumed.get("exit") == 3
                 and state.get("phaseIndex") == 6
                 and pending.get("tag") == "D-resumed-terminal"
                 and pending_round == "case-d-success-r01")
    expected_gate = ("allowed" if boundary == "committed"
                     else "adopted-from-persisted-send")
    if full:
        invocations, final = _approve_through("case-d", "CLI-CRASH", cfg_path, world_path,
                                              resumed)
    else:
        invocations, final = [resumed], resumed
    final_state = load_json(Path(cfg["gateStateRoot"]) / "run-state.json")
    world_final = read_world(world_path).get("state") or {}
    final_sends = len(world_final.get("sends") or [])
    sends_by_case = {}
    for entry in final_state.get("sends", {}).values():
        case_id = entry.get("caseId")
        if case_id:
            sends_by_case[case_id] = sends_by_case.get(case_id, 0) + 1
    round_one_case = ((final_state.get("rounds") or {})
                      .get("case-d-success-r01") or {}).get("caseId")
    checks = [
        check("driver-exit-zero", driver["exit"] == 0, 0, driver["exit"],
              phase="R3-added"),
        check("driver-marker", marker.get("status") == "DRIVER-STOPPED-AFTER-SEND"
              and marker.get("boundary") == (
                  "round-persisted-phase-open" if boundary == "committed"
                  else "send-persisted-round-not-saved"),
              "DRIVER-STOPPED-AFTER-SEND at the requested boundary",
              {"status": marker.get("status"), "boundary": marker.get("boundary")},
              phase="R3-added"),
        check("driver-identity-consistent",
              marker.get("roundId") == "case-d-success-r01"
              and marker.get("caseId") == "CLI-CRASH-case-d-success-r01"
              and marker.get("phaseIndex") == 2
              and marker.get("sendPersistedForRound") is True,
              {"roundId": "case-d-success-r01",
               "caseId": "CLI-CRASH-case-d-success-r01", "phaseIndex": 2},
              {"roundId": marker.get("roundId"), "caseId": marker.get("caseId"),
               "phaseIndex": marker.get("phaseIndex"),
               "sendPersistedForRound": marker.get("sendPersistedForRound")},
              phase="R3-added"),
        check("driver-boundary-state",
              marker.get("sendsPersisted") == 1
              and marker.get("roundsPersisted") == (
                  1 if boundary == "committed" else 0),
              {"sendsPersisted": 1,
               "roundsPersisted": 1 if boundary == "committed" else 0},
              {"sendsPersisted": marker.get("sendsPersisted"),
               "roundsPersisted": marker.get("roundsPersisted"),
               "phaseRounds": marker.get("phaseRounds")}, phase="R3-added"),
        check("resume-reaches-specific-pause", paused_ok,
              {"status": "PAUSED_FOR_VISUAL_REVIEW", "exit": 3, "phaseIndex": 6,
               "pendingTag": "D-resumed-terminal",
               "pendingRound": "case-d-success-r01"},
              {"status": resumed.get("status"), "exit": resumed.get("exit"),
               "phaseIndex": state.get("phaseIndex"), "pendingTag": pending.get("tag"),
               "pendingRound": pending_round}, phase="R3-added"),
        check("round-recovered-at-boundary",
              round_record.get("gate") == expected_gate, expected_gate,
              round_record.get("gate"), phase="R3-added"),
        check("round-one-sent-exactly-once",
              bool(round_one_case) and sends_by_case.get(round_one_case) == 1,
              1, {round_one_case: sends_by_case.get(round_one_case)} if round_one_case
              else {}, phase="R3-added"),
        check("resume-session-source",
              (boundary == "held") == bool(state.get("resumeAdoptedSession")),
              {"adoptedFromPersistedSend": boundary == "held"},
              {"resumeAdoptedSession": state.get("resumeAdoptedSession")},
              phase="R3-added"),
    ]
    if full:
        checks.append(
            check("final-pass-after-approvals",
                  final.get("status") == "PASS" and final.get("exit") == 0,
                  {"status": "PASS", "exit": 0},
                  {"status": final.get("status"), "exit": final.get("exit"),
                   "invocations": [i.get("status") for i in invocations]},
                  phase="R3-added"))
    if boundary == "committed":
        # the four historical checks stay, with their original meaning
        checks = [
            check("driver-left-sent-record", sends_after_driver == 1, 1,
                  sends_after_driver),
            check("resume-no-resend", sends == 1, 1, sends),
            check("single-round-id", rounds == ["case-d-success-r01"],
                  ["case-d-success-r01"], rounds),
            check("phase-round-mapping-persisted",
                  (state.get("phaseRounds") or {}).get("2") == "case-d-success-r01",
                  "case-d-success-r01", (state.get("phaseRounds") or {}).get("2")),
        ] + checks
    return {"name": name, "boundary": boundary, "driverFault": driver_fault,
            "resumeTag": resume_tag, "full": full,
            "driver": driver, "driverMarker": marker, "resumed": resumed, "final": final,
            "finalSends": final_sends, "pauses": len(invocations) - 1,
            "r3AddedCheckCount": sum(1 for c in checks if c.get("phase") == "R3-added"),
            "checks": checks}


def neg_followup_contract(name, world_opts, config_over=None):
    """A wrong/missing follow-up request row must be refused, not silently awaited."""
    v = drive("case-c-tools", "CLI-" + name[-4:], name, world_opts,
              config_over=config_over or {"fixtureFollowupSeconds": 0.6}, max_pauses=4)
    state = v.get("runState") or {}
    phases = {p.get("name"): p for p in state.get("phases") or []}
    k3 = phases.get("K3-send-interrupt-tools") or {}
    error = str(k3.get("error") or "")
    return {"name": name, "drive": v, "checks": [
        check(name + "-status", v["finalStatus"] == "BLOCKED" and v["finalExit"] == 4,
              {"status": "BLOCKED", "exit": 4},
              {"status": v["finalStatus"], "exit": v["finalExit"]}, phase="R3-added"),
        check(name + "-reason-names-followup",
              "follow-up" in error or "followup" in error.lower()
              or "serial" in error.lower(),
              "the refusal names the follow-up request contract", error[:300],
              phase="R3-added"),
        check(name + "-no-pass", v["finalStatus"] != "PASS", "non-PASS",
              v["finalStatus"], phase="R3-added"),
    ]}


def neg_gate_driver_failure_modes():
    """TEST-ONLY negative gates: a faulty driver must make the phase-crash gate FAIL.

    Faults are injected by the driver itself (wrong_marker / early_exit); the expected
    result is that the named gate check is false, i.e. the neg-phase gate cannot pass on
    a misbehaving driver.
    """
    out = {}
    checks = []
    for label, fault, expected_failed in (
            ("wrong-marker", "wrong_marker", "driver-marker"),
            ("early-exit", "early_exit", "driver-exit-zero")):
        report = driver_boundary("committed", driver_fault=fault, full=False)
        failed = sorted(item["name"] for item in report["checks"] if not item["pass"])
        out[label] = {"driverFault": fault, "report": report, "failedChecks": failed}
        checks.append(check("faulty-driver-" + label + "-gate-fails",
                            expected_failed in failed,
                            {"failedCheck": expected_failed}, failed,
                            phase="R3-added"))
        checks.append(check("faulty-driver-" + label + "-gate-not-pass",
                            bool(failed), "gate has at least one failure", failed,
                            phase="R3-added"))
    return {"name": "neg-gate-driver-failure-modes", "reports": out, "checks": checks}


def neg_gate_resume_foreign_tag():
    """Replay the leader's original FOREIGN-RUN counterexample as a named sample.

    Only the resume tag changes. The old four checks (send count / round id / phase
    mapping) all still pass, but the new gate must reject because the resume never
    reaches the expected PAUSED boundary.
    """
    name = "neg-gate-resume-foreign-tag"
    base = CHECKS / "cli" / name
    if base.exists():
        shutil.rmtree(base)
    cfg = base_config(base)
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, {})
    driver = _run_driver(cfg_path, world_path, "CLI-CRASH", "committed")
    marker = driver.get("marker") or {}
    sends_after_driver = len((read_world(world_path).get("state") or {}).get("sends") or [])
    resumed = run_cli("case-d", "FOREIGN-RUN", cfg_path, world_path, resume=True)
    state = load_json(Path(cfg["gateStateRoot"]) / "run-state.json")
    sends = len((read_world(world_path).get("state") or {}).get("sends") or [])
    rounds = sorted(state.get("rounds") or {})
    pending = ((resumed.get("payload") or {}).get("pendingVisual") or {})
    pending_round = (pending.get("runBinding") or {}).get("roundId")
    paused_ok = (resumed.get("status") == "PAUSED_FOR_VISUAL_REVIEW"
                 and resumed.get("exit") == 3
                 and state.get("phaseIndex") == 6
                 and pending.get("tag") == "D-resumed-terminal"
                 and pending_round == "case-d-success-r01")
    old_four = {
        "driver-left-sent-record": sends_after_driver == 1,
        "resume-no-resend": sends == 1,
        "single-round-id": rounds == ["case-d-success-r01"],
        "phase-round-mapping-persisted":
            (state.get("phaseRounds") or {}).get("2") == "case-d-success-r01",
    }
    sample = {
        "classification": "FACT: leader's original FOREIGN-RUN counterexample replayed "
                          "against the R3 gate; test-only, no device",
        "leaderObservation": "only the resume CLI tag was changed to FOREIGN-RUN: the new "
                             "process is BLOCKED/exit4 at the identity gate, phaseIndex "
                             "stays 2 and phases is empty, yet the old four checks all "
                             "passed",
        "argv": resumed.get("argv"), "status": resumed.get("status"),
        "exit": resumed.get("exit"), "phaseIndex": state.get("phaseIndex"),
        "phases": state.get("phases"), "driverMarker": marker,
        "oldFourChecks": old_four,
        "oldFourChecksWouldPass": all(old_four.values()),
        "newPauseGate": {"pass": paused_ok, "status": resumed.get("status"),
                         "exit": resumed.get("exit"),
                         "pendingTag": pending.get("tag"),
                         "pendingRound": pending_round},
    }
    sample_path = CHECKS / "leader-foreign-run-sample.json"
    sample_path.write_text(json.dumps(sample, indent=1, ensure_ascii=False),
                           encoding="utf8")
    return {"name": name, "samplePath": str(sample_path), "sample": sample, "checks": [
        check("foreign-tag-resume-blocked",
              resumed.get("status") == "BLOCKED" and resumed.get("exit") == 4,
              {"status": "BLOCKED", "exit": 4},
              {"status": resumed.get("status"), "exit": resumed.get("exit")},
              phase="R3-added"),
        check("old-four-checks-would-pass", all(old_four.values()), True, old_four,
              phase="R3-added"),
        check("new-pause-gate-rejects", paused_ok is False, False,
              {"pausedOk": paused_ok, "status": resumed.get("status")},
              phase="R3-added"),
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
    reports["neg-phase-crash-resume"] = driver_boundary("committed")
    reports["neg-phase-crash-early-adopt"] = driver_boundary("held")
    reports["neg-followup-missing"] = neg_followup_contract(
        "neg-followup-missing", {"omit_followup_row": True})
    reports["neg-followup-serial-skip"] = neg_followup_contract(
        "neg-followup-serial-skip", {"followup_serial_skip": True})
    reports["neg-followup-late-old"] = neg_followup_contract(
        "neg-followup-late-old", {"late_old_row": True})
    reports["neg-gate-driver-failure-modes"] = neg_gate_driver_failure_modes()
    reports["neg-gate-resume-foreign-tag"] = neg_gate_resume_foreign_tag()
    all_checks = []
    for report in reports.values():
        all_checks.extend(report.get("checks") or [])
    original = [item for item in all_checks if item.get("phase", "original") == "original"]
    added = [item for item in all_checks if item.get("phase") == "R3-added"]
    failed = [item["name"] for item in all_checks if not item["pass"]]

    def group(items):
        bad = [item["name"] for item in items if not item["pass"]]
        return {"checks": len(items), "passed": len(items) - len(bad), "failed": bad}

    summary = {"originalHistorical": group(original), "addedR3": group(added),
               "checks": len(all_checks),
               "passed": sum(1 for item in all_checks if item["pass"]),
               "failed": failed}
    out = CHECKS / "cli-suite-r3.json"
    out.write_text(json.dumps({"summary": summary, "reports": reports}, indent=1,
                              ensure_ascii=False), encoding="utf8")
    print(json.dumps({"out": str(out), "summary": summary,
                      "statuses": {k: {"status": (v.get("drive") or v).get("finalStatus"),
                                       "exit": (v.get("drive") or v).get("finalExit")}
                                   for k, v in reports.items()}},
                     ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
