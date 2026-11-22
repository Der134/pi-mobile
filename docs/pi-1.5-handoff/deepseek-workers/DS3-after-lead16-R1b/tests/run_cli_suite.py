"""DS3-R1 cross-process CLI suite (file-backed scripted transport; never device evidence).

Every case runs the real CLI entry (python -m ds3r1.cli_lifecycle ... --fake-world <spec>)
in separate OS processes, including the visual-review pause/approve resumes.  The fake
world is the sealed scripted transport; results are marked SIMULATED by the script.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TREE = ROOT / "work"
TOOLS = TREE / "tools"
PY = sys.executable
CHECKS = ROOT / "checks-prep"
LOGS = CHECKS / "cli-logs"
APK = b"FAKE-APK-DEFAULT"   # FakeWorld default apk_content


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
        "fixtureRequestLog": str(root / "fixture" / "requests.jsonl"),
    }
    cfg.update(over)
    for key in ("evidenceRoot", "gateStateRoot"):
        Path(cfg[key]).mkdir(parents=True, exist_ok=True)
    Path(cfg["fixtureRequestLog"]).parent.mkdir(parents=True, exist_ok=True)
    Path(cfg["fixtureRequestLog"]).touch()
    return cfg


def write_world(path: Path, opts: dict):
    spec = {"kind": "ds3r1-fake-world", "opts": opts, "state": None}
    path.write_text(json.dumps(spec, indent=1, sort_keys=True), encoding="utf8")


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
    stem = "%s-%s-%d" % (case, "resume" if resume else "fresh", int(time.time() * 1000) % 100000)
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


def drive(case, tag, name, world_opts, config_over=None, max_pauses=6):
    base = CHECKS / "cli" / name
    if base.exists():
        import shutil
        shutil.rmtree(base)
    root = base
    cfg = base_config(root, **(config_over or {}))
    cfg_path = root / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = root / "world.json"
    write_world(world_path, world_opts)
    invocations = []
    world_sends_after = []
    result = run_cli(case, tag, cfg_path, world_path)
    invocations.append(result)
    world_sends_after.append(len((read_world(world_path).get("state") or {}).get("sends") or []))
    pauses = 0
    while result.get("status") == "PAUSED_FOR_VISUAL_REVIEW" and pauses < max_pauses:
        pauses += 1
        pending = ((result.get("payload") or {}).get("pendingVisual") or {})
        sha256 = pending.get("sha256")
        if not sha256:
            break
        result = run_cli(case, tag, cfg_path, world_path, resume=True, approve=sha256)
        invocations.append(result)
        world_sends_after.append(len((read_world(world_path).get("state") or {}).get("sends") or []))
    verdict = {
        "name": name, "case": case, "tag": tag, "root": str(base),
        "invocations": invocations, "pauses": pauses,
        "worldSendsAfterInvocation": world_sends_after,
        "finalStatus": result.get("status"), "finalExit": result.get("exit"),
        "evidenceClass": ((result.get("payload") or {}).get("result") or {}).get("evidenceClass"),
        "resultPath": str(Path(cfg["evidenceRoot"]) / "RESULT.json"),
        "cfg": cfg, "worldPath": str(world_path),
    }
    if Path(verdict["resultPath"]).exists():
        verdict["runState"] = json.loads(Path(verdict["resultPath"]).read_text(encoding="utf8"))
    verdict["worldState"] = read_world(world_path).get("state") or {}
    return verdict


def load_sends(cfg):
    path = Path(cfg["gateStateRoot"]) / "sends.json"
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else {}


def check(name, ok, expected, actual):
    return {"name": name, "pass": bool(ok), "expected": expected, "actual": actual}


def screenshots_bound(run_state, round_ids):
    entries = run_state.get("screenshots") or {}
    problems = []
    for tag, entry in entries.items():
        binding = entry.get("runBinding") or {}
        if binding.get("roundId") not in round_ids:
            problems.append("%s: roundId %r not in %r" % (tag, binding.get("roundId"), round_ids))
        if not binding.get("apkSha256"):
            problems.append("%s: no APK binding" % tag)
        if binding.get("identitySha256") != (run_state.get("identity") or {}).get("identitySha256"):
            problems.append("%s: run identity binding differs" % tag)
    return problems, sorted(entries)


# ------------------------------------------------------------------ positive cases
def case_d():
    v = drive("case-d", "CLI-D", "case-d-positive", {})
    state = v.get("runState") or {}
    rounds = state.get("rounds") or {}
    ids = sorted(rounds)
    sends = load_sends(v["cfg"])
    legacy = (state.get("sends") or {}).get("success") or {}
    rs = [k for k, x in rounds.items() if x.get("mode") == "success"]
    bindings = state.get("bindings") or {}
    ids_round1 = set((bindings.get(ids[0]) or {}).get("toolIds") or [])
    ids_round2 = set((bindings.get(ids[1]) or {}).get("toolIds") or [])
    shot_problems, shot_tags = screenshots_bound(state, set(ids))
    world_sends = len(v["worldState"].get("sends") or [])
    checks = [
        check("final-status-pass", v["finalStatus"] == "PASS" and v["finalExit"] == 0,
              {"status": "PASS", "exit": 0}, {"status": v["finalStatus"], "exit": v["finalExit"]}),
        check("two-pauses-approved", v["pauses"] == 2, 2, v["pauses"]),
        check("two-logical-rounds", len(ids) == 2 and ids == ["case-d-success-r01", "case-d-success-r02"],
              ["case-d-success-r01", "case-d-success-r02"], ids),
        check("distinct-case-ids", [rounds[i].get("caseId") for i in ids]
              == ["CLI-D-case-d-success-r01", "CLI-D-case-d-success-r02"],
              ["CLI-D-case-d-success-r01", "CLI-D-case-d-success-r02"],
              [rounds[i].get("caseId") for i in ids]),
        check("persisted-sends-two",
              sorted(sends) == sorted([rounds[i].get("caseId") for i in ids]) and len(sends) == 2,
              sorted([rounds[i].get("caseId") for i in ids]), sorted(sends)),
        check("mode-record-not-overwritten", legacy.get("roundId") == ids[0],
              ids[0], legacy.get("roundId")),
        check("world-model-sends-two", world_sends == 2, 2, world_sends),
        check("no-resend-on-resume",
              v["worldSendsAfterInvocation"] == [1, 2, 2],
              [1, 2, 2], v["worldSendsAfterInvocation"]),
        check("tool-ids-disjoint", bool(ids_round1) and not (ids_round1 & ids_round2),
              "disjoint", {"round1": sorted(ids_round1), "round2": sorted(ids_round2)}),
        check("screenshots-bound", not shot_problems, [], {"tags": shot_tags, "problems": shot_problems}),
        check("verdicts-pass", all((state.get("verdicts") or {}).get(i, {}).get("status") == "PASS"
                                   for i in ids), "both PASS",
              {i: (state.get("verdicts") or {}).get(i, {}).get("status") for i in ids}),
    ]
    return v, checks


def case_e():
    v = drive("case-e", "CLI-E", "case-e-positive", {})
    state = v.get("runState") or {}
    rounds = state.get("rounds") or {}
    ids = sorted(rounds)
    bindings = state.get("bindings") or {}
    ids1 = set((bindings.get(ids[0]) or {}).get("toolIds") or []) if len(ids) > 0 else set()
    ids2 = set((bindings.get(ids[1]) or {}).get("toolIds") or []) if len(ids) > 1 else set()
    before = state.get("engineBefore") or {}
    after = state.get("engineAfter") or {}
    stopped = state.get("engineStopped") or {}
    started = state.get("engineStarted") or {}
    shot_problems, shot_tags = screenshots_bound(state, set(ids))
    checks = [
        check("final-status-pass", v["finalStatus"] == "PASS" and v["finalExit"] == 0,
              {"status": "PASS", "exit": 0}, {"status": v["finalStatus"], "exit": v["finalExit"]}),
        check("one-pause-approved", v["pauses"] == 1, 1, v["pauses"]),
        check("two-logical-rounds", len(ids) == 2, 2, ids),
        check("engine-before-known", bool(before.get("pid")), True, before.get("pid")),
        check("engine-stopped-process-gone",
              (stopped.get("process") or {}).get("engine") is None,
              None, (stopped.get("process") or {}).get("engine")),
        check("engine-new-pid", bool(after.get("pid")) and after.get("pid") != before.get("pid"),
              "different pid", {"before": before.get("pid"), "after": after.get("pid")}),
        check("engine-new-start-identity",
              bool(after.get("startTime")) and after.get("startTime") != before.get("startTime"),
              "different startTime", {"before": before.get("startTime"), "after": after.get("startTime")}),
        check("started-process-matches",
              ((started.get("process") or {}).get("engine") or {}).get("pid") == after.get("pid"),
              after.get("pid"), ((started.get("process") or {}).get("engine") or {}).get("pid")),
        check("tool-ids-disjoint", bool(ids1) and not (ids1 & ids2),
              "disjoint", {"round1": sorted(ids1), "round2": sorted(ids2)}),
        check("screenshots-bound", not shot_problems, [], {"tags": shot_tags, "problems": shot_problems}),
        check("verdicts-pass", all((state.get("verdicts") or {}).get(i, {}).get("status") == "PASS"
                                   for i in ids), "both PASS",
              {i: (state.get("verdicts") or {}).get(i, {}).get("status") for i in ids}),
    ]
    return v, checks


def case_c():
    v = drive("case-c", "CLI-C", "case-c-positive", {})
    state = v.get("runState") or {}
    rounds = state.get("rounds") or {}
    ids = sorted(rounds)
    fixture_rows = []
    log = Path(v["cfg"]["fixtureRequestLog"])
    if log.exists():
        fixture_rows = [json.loads(line) for line in log.read_text(encoding="utf8").splitlines() if line.strip()]
    disconnect = state.get("disconnect") or {}
    round_two = state.get("roundTwo") or {}
    shot_problems, shot_tags = screenshots_bound(state, set(ids))
    forbidden = {"body", "request", "response", "messages", "content", "authorization"}
    body_leaks = [key for row in fixture_rows for key in forbidden if key in row]
    checks = [
        check("final-status-pass", v["finalStatus"] == "PASS" and v["finalExit"] == 0,
              {"status": "PASS", "exit": 0}, {"status": v["finalStatus"], "exit": v["finalExit"]}),
        check("two-pauses-approved", v["pauses"] == 2, 2, v["pauses"]),
        check("two-logical-rounds",
              ids == ["case-c-interrupt-r01", "case-c-success-r01"], 
              ["case-c-interrupt-r01", "case-c-success-r01"], ids),
        check("interrupt-metadata",
              disconnect.get("deliberateDisconnect") is True
              and disconnect.get("responseEndsDone") is False
              and isinstance(disconnect.get("responseBytes"), int)
              and len(str(disconnect.get("responseSha256") or "")) == 64,
              "deliberateDisconnect/endsDone/bytes/sha bound", disconnect),
        check("fixture-rows-no-bodies", not body_leaks, [], body_leaks),
        check("fixture-rows-controlled", len(fixture_rows) == 2, 2, len(fixture_rows)),
        check("round-two-ids-disjoint", round_two.get("idsDisjoint") is True, True,
              round_two.get("idsDisjoint")),
        check("interrupt-cards-preserved", round_two.get("oldInterruptCardsKept") is True, True,
              round_two.get("oldInterruptCardsKept")),
        check("screenshots-bound", not shot_problems, [], {"tags": shot_tags, "problems": shot_problems}),
        check("verdicts-pass", all((state.get("verdicts") or {}).get(i, {}).get("status") == "PASS"
                                   for i in ids), "both PASS",
              {i: (state.get("verdicts") or {}).get(i, {}).get("status") for i in ids}),
    ]
    return v, checks


# ------------------------------------------------------------------ negative cases
def neg_pause_without_approval(case="case-c", tag="CLI-N1", name="neg-pause-without-approval"):
    base = CHECKS / "cli" / name
    if base.exists():
        import shutil
        shutil.rmtree(base)
    cfg = base_config(base)
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, {})
    first = run_cli(case, tag, cfg_path, world_path)
    sha_pending = ((first.get("payload") or {}).get("pendingVisual") or {}).get("sha256")
    sends_before = len((read_world(world_path).get("state") or {}).get("sends") or [])
    no_approve = run_cli(case, tag, cfg_path, world_path, resume=True)
    stale = run_cli(case, tag, cfg_path, world_path, resume=True, approve="0" * 64)
    sends_after = len((read_world(world_path).get("state") or {}).get("sends") or [])
    return {"name": name, "first": first, "noApprove": no_approve, "staleSha": stale,
            "checks": [
                check("pause-without-approval-stays-paused",
                      no_approve.get("status") == "PAUSED_FOR_VISUAL_REVIEW"
                      and no_approve.get("exit") == 3,
                      {"status": "PAUSED_FOR_VISUAL_REVIEW", "exit": 3},
                      {"status": no_approve.get("status"), "exit": no_approve.get("exit")}),
                check("stale-sha-blocked", stale.get("status") == "BLOCKED" and stale.get("exit") == 4,
                      {"status": "BLOCKED", "exit": 4},
                      {"status": stale.get("status"), "exit": stale.get("exit")}),
                check("no-extra-model-send", sends_before == sends_after, sends_before, sends_after),
                check("pending-sha-recorded", bool(sha_pending), True, bool(sha_pending)),
            ]}


def neg_apk_change_at_resume():
    base = CHECKS / "cli" / "neg-apk-change"
    if base.exists():
        import shutil
        shutil.rmtree(base)
    cfg = base_config(base)
    cfg_path = base / "config.json"
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding="utf8")
    world_path = base / "world.json"
    write_world(world_path, {})
    first = run_cli("case-d", "CLI-N2", cfg_path, world_path)
    sha_pending = ((first.get("payload") or {}).get("pendingVisual") or {}).get("sha256")
    patch_world_state(world_path, lambda state: state.__setitem__(
        "apk_content", base64.b64encode(b"DIFFERENT-APK-AFTER-PAUSE").decode("ascii")))
    resumed = run_cli("case-d", "CLI-N2", cfg_path, world_path, resume=True, approve=sha_pending)
    sends = len((read_world(world_path).get("state") or {}).get("sends") or [])
    return {"name": "neg-apk-change-at-resume", "first": first, "resumed": resumed,
            "checks": [
                check("apk-change-blocked", resumed.get("status") == "BLOCKED"
                      and resumed.get("exit") == 4,
                      {"status": "BLOCKED", "exit": 4},
                      {"status": resumed.get("status"), "exit": resumed.get("exit")}),
                check("no-model-send-after-block", sends == 1, 1, sends),
            ]}


def neg_case_c_world(name, world_opts, expect_status, expect_exit):
    v = drive("case-c", "CLI-" + name[-4:], name, world_opts, max_pauses=6)
    return {"name": name, "drive": v, "checks": [
        check(name + "-status", v["finalStatus"] == expect_status and v["finalExit"] == expect_exit,
              {"status": expect_status, "exit": expect_exit},
              {"status": v["finalStatus"], "exit": v["finalExit"]}),
    ]}


def neg_case_e_world(name, world_opts, expect_status, expect_exit):
    v = drive("case-e", "CLI-" + name[-4:], name, world_opts, max_pauses=1)
    return {"name": name, "drive": v, "checks": [
        check(name + "-status", v["finalStatus"] == expect_status and v["finalExit"] == expect_exit,
              {"status": expect_status, "exit": expect_exit},
              {"status": v["finalStatus"], "exit": v["finalExit"]}),
    ]}


# ------------------------------------------------------------------ in-process contract checks
def contract_checks(d_run, c_run):
    sys.path.insert(0, str(TOOLS))
    import shutil
    import types
    from ds3r1 import layout as L
    from ds3r1.lifecycle_extra import CaseD
    from ds3r1.device import Device, GateBlocked
    from ds3r1.expectations import verify_round
    from ds3r1.fakeworld import FakeWorld
    from ds3r1.transport import ScriptedTransport
    from ds3r1.state import StateStore, sha256_bytes

    checks = []
    d_state = d_run.get("runState") or {}
    d_cfg = d_run.get("cfg") or {}
    # duplicate same-round send is still refused (round identity gate + sealed gates)
    case = object.__new__(CaseD)
    case.tag = "CLI-D"
    case.case_type = "case-d"
    case.variant = None
    case.transport_kind = "fake-world"
    case.run_state = json.loads(json.dumps(d_state))
    case.run_state["plannedRound"] = None
    case._save = lambda: None
    case.device = type("D", (), {})()
    case.device.state = StateStore(d_cfg["gateStateRoot"])
    try:
        case._require_round("case-d-success-r01")
        replay = "ok"
    except GateBlocked as exc:
        replay = "BLOCKED: " + "; ".join(exc.reasons)
    checks.append(check("persisted-round-replay-ok", replay == "ok", "ok", replay))
    tampered = json.loads(json.dumps(d_state))
    tampered["rounds"]["case-d-success-r02"]["roundId"] = "case-d-success-r99"
    case.run_state = tampered
    try:
        case._require_round("case-d-success-r02")
        wrong_round = "accepted"
    except GateBlocked as exc:
        wrong_round = "BLOCKED"
    checks.append(check("wrong-round-rejected", wrong_round == "BLOCKED", "BLOCKED", wrong_round))
    stale = json.loads(json.dumps(d_state))
    stale["rounds"]["case-d-success-r02"]["caseId"] = "CLI-D-case-d-success-r99"
    case.run_state = stale
    try:
        case._require_round("case-d-success-r02")
        old_nonce = "accepted"
    except GateBlocked:
        old_nonce = "BLOCKED"
    checks.append(check("stale-case-id-rejected", old_nonce == "BLOCKED", "BLOCKED", old_nonce))

    sends_path = Path(d_cfg["gateStateRoot"]) / "sends.json"
    saved = json.loads(sends_path.read_text(encoding="utf8"))
    store = StateStore(d_cfg["gateStateRoot"])
    try:
        store.record_send("CLI-D-case-d-success-r01", {"probe": True})
        duplicate = "accepted"
    except RuntimeError as exc:
        duplicate = "refused" if "already sent" in str(exc) else "other"
    checks.append(check("state-store-duplicate-refused", duplicate == "refused", "refused", duplicate))
    for case_id, entry in saved.items():
        store.record_send(case_id, entry) if False else None
    checks.append(check("persisted-entries-unchanged",
                        json.loads(sends_path.read_text(encoding="utf8")) == saved, True, True))

    # a round with a missing card, a failed session binding, or an unexecuted later round
    # must never be accepted
    def _card(label, output=None):
        return L.Card(label, "success", "success", 1.0,
                      output or ("FINAL-%s [Image: original 1x1]" % label), "c-" + label)

    def _snap(cards):
        return types.SimpleNamespace(cards=cards, stop_visible=False,
                                     find_assistant_final=lambda text: [],
                                     card_hashes=lambda: {c.sha for c in cards})
    verdict = verify_round("success", _snap([_card("A"), _card("B")]), [], None)
    checks.append(check("missing-card-rejected", not verdict.ok, "not PASS", verdict.status))
    verdict = verify_round("success", _snap([_card(x) for x in "ABC"]), [],
                           {"error": "session file read failed"})
    checks.append(check("session-binding-error-rejected", not verdict.ok, "not PASS",
                        {"status": verdict.status, "reasons": verdict.reasons[:2]}))
    removed = json.loads(json.dumps(d_state))
    removed["rounds"].pop("case-d-success-r02", None)
    case.run_state = removed
    try:
        case._require_round("case-d-success-r02")
        unexecuted = "accepted"
    except GateBlocked:
        unexecuted = "blocked"
    checks.append(check("unexecuted-round-rejected", unexecuted == "blocked", "blocked",
                        unexecuted))

    # HOME must be preceded immediately by an exact foreground check; a foreign window
    # aborts with zero input (no HOME key, no tap).
    home_root = CHECKS / "contract-home"
    if home_root.exists():
        shutil.rmtree(home_root)
    home_cfg = base_config(home_root)
    world = FakeWorld(home_cfg)
    transport = ScriptedTransport(world.handler)
    device = Device(home_cfg, transport=transport, transport_kind="scripted-test")
    home_case = CaseD(home_cfg, device, tag="HOME-GATE")
    home_case.d_preflight()
    home_case.d_reset()
    home_case.d_success()
    home_case.d_prebg()
    taps_before = len(world.tap_calls)
    calls_before = len(transport.calls)
    world.focus_variant = "lockscreen"
    try:
        home_case.d_background()
        home_outcome = "accepted"
    except GateBlocked:
        home_outcome = "blocked"
    home_taps = len(world.tap_calls) - taps_before
    home_calls = len(transport.calls) - calls_before
    checks.append(check("home-before-input-foreground-blocked",
                        home_outcome == "blocked" and home_taps == 0,
                        {"outcome": "blocked", "taps": 0},
                        {"outcome": home_outcome, "taps": home_taps,
                         "toolCalls": home_calls}))

    # screenshot approval is bound to APK + round (tamper the binding)
    dev = object.__new__(Device)
    dev.cfg = d_cfg
    dev.installed_apk_verified = d_cfg["apkSha256"]
    dev.state = StateStore(d_cfg["gateStateRoot"])
    pending_path = Path(d_cfg["gateStateRoot"]) / "pending-visual.json"
    if pending_path.exists():
        pending = json.loads(pending_path.read_text(encoding="utf8"))
        binding = dict(pending.get("runBinding") or {})
        binding["roundId"] = "another-round"
        try:
            dev.approve_visual(pending["sha256"], binding, commit=False)
            foreign = "accepted"
        except Exception:  # noqa: BLE001
            foreign = "blocked"
        checks.append(check("foreign-round-screenshot-blocked", foreign == "blocked",
                            "blocked", foreign))
    return checks


def main():
    CHECKS.mkdir(parents=True, exist_ok=True)
    reports = {}
    vd, cd = case_d()
    reports["case-d"] = {"drive": vd, "checks": cd}
    ve, ce = case_e()
    reports["case-e"] = {"drive": ve, "checks": ce}
    vc, cc = case_c()
    reports["case-c"] = {"drive": vc, "checks": cc}
    reports["neg-pause-without-approval"] = neg_pause_without_approval()
    reports["neg-apk-change-at-resume"] = neg_apk_change_at_resume()
    reports["neg-case-c-metadata-missing"] = neg_case_c_world(
        "neg-c-metadata-missing", {"fixture_metadata": "missing"}, "BLOCKED", 4)
    reports["neg-case-c-metadata-wrong"] = neg_case_c_world(
        "neg-c-metadata-wrong", {"fixture_metadata": "wrong"}, "BLOCKED", 4)
    reports["neg-case-c-stable-timeout"] = neg_case_c_world(
        "neg-c-stable-timeout", {"never_finish": True}, "FAILED", 1)
    reports["neg-case-c-missing-image"] = neg_case_c_world(
        "neg-c-missing-image", {"include_images": False}, "FAILED", 1)
    reports["neg-case-e-ps-fail"] = neg_case_e_world(
        "neg-e-ps-fail", {"ps_mode": "fail"}, "BLOCKED", 4)
    reports["neg-case-e-process-leaks"] = neg_case_e_world(
        "neg-e-process-leaks", {"engine_stop_leaves_process": True}, "FAILED", 1)
    reports["neg-case-e-same-pid"] = neg_case_e_world(
        "neg-e-same-pid", {"engine_restart_same_pid": True}, "FAILED", 1)
    reports["contract-in-process"] = {"checks": contract_checks(vd, vc)}
    all_checks = []
    for key, report in reports.items():
        all_checks.extend(report.get("checks") or [])
    summary = {"checks": len(all_checks),
               "passed": sum(1 for item in all_checks if item["pass"]),
               "failed": [item["name"] for item in all_checks if not item["pass"]]}
    out = CHECKS / "cli-suite.json"
    out.write_text(json.dumps({"summary": summary, "reports": reports}, indent=1,
                              ensure_ascii=False), encoding="utf8")
    def status_of(report):
        place = report.get("drive") or report
        return {"status": place.get("finalStatus"), "exit": place.get("finalExit")}

    print(json.dumps({"out": str(out), "summary": summary,
                      "statuses": {k: status_of(v) for k, v in reports.items()
                                   if k != "contract-in-process"}},
                     ensure_ascii=False))
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
