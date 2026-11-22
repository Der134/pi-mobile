"""DS3-R2 controlled counterexamples through the real script entries.

Usage: python -B repro_r2.py --tree <root with tools/ds3r1> --kind r1b|r2 --out <json>

Each test reaches a named target gate through real methods (verify_* / CaseRunner
_terminal+_accept / CaseE.e_cycle / process identity).  'defect' means the gate accepted
an invalid sample; the expected outcome depends on which tree is under test (R1b has the
holes, R2 must reject).  Nothing here is device evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
import sys
import time
from pathlib import Path
from types import SimpleNamespace as S

sys.dont_write_bytecode = True


def load(tree: Path):
    sys.path.insert(0, str(tree / "tools"))
    from ds3r1 import layout as L
    from ds3r1 import expectations as E
    from ds3r1 import lifecycle_extra as extra
    from ds3r1 import negatives as N
    from ds3r1.device import Device, GateBlocked, DeviceError
    CaseD = extra.CaseD
    from ds3r1.fakeworld import FakeWorld
    from ds3r1.transport import ScriptedTransport
    return {"L": L, "E": E, "extra": extra, "N": N, "CaseD": CaseD,
            "Device": Device, "GateBlocked": GateBlocked,
            "DeviceError": DeviceError, "FakeWorld": FakeWorld,
            "ScriptedTransport": ScriptedTransport}


def emit(results, name, target_gate, rejected, status, reasons, defect_expected_on, detail=None):
    results.append({"test": name, "targetGate": target_gate, "rejected": bool(rejected),
                    "status": status, "reasons": list(reasons or [])[:8],
                    "defectExpectedOn": defect_expected_on, "detail": detail or {}})


def snapshot_of(L, cards, stop=False):
    return S(cards=cards, stop_visible=stop, page=lambda: "chat",
             find_assistant_final=lambda text: [],
             card_hashes=lambda: {c.sha for c in cards},
             to_dict=lambda: {"cards": [c.to_dict() for c in cards]})


def test_disconnect_unknown_to_pass(mod, kind, results):
    L, E = mod["L"], mod["E"]
    cards = [L.Card(None, None, "error", 1, "unrelated error " + x, "unrelated-" + x)
             for x in "ABC"]
    snap = snapshot_of(L, cards)
    binding = {"toolCalls": [{"id": "tool-" + x, "name": "c1_multi",
                              "arguments": {"label": "WRONG", "mode": "success"}}
                             for x in "ABC"],
               "toolResults": [], "roundId": "case-c-interrupt-r01"}
    disconnect = {"deliberateDisconnect": True, "responseEndsDone": False,
                  "responseBytes": 10, "responseSha256": "a" * 64}
    stable = {"consecutive": 3, "cardHashes": sorted(snap.card_hashes())}
    round_info = {"roundId": "case-c-interrupt-r01"}
    verifier = getattr(E, "verify_early_truncation", None) or E.verify_disconnect_round
    verdict = verifier(snap, [], binding, disconnect, stable, round_info=round_info)
    emit(results, "LEADER-DISCONNECT-UNKNOWN-TO-PASS", "verify_disconnect",
         not verdict.ok, verdict.status, verdict.reasons, ["r1b"],
         {"cards": len(cards), "arguments": "WRONG/success", "images": 0,
          "labels": "none"})
    # empty arguments variant: still cannot PASS in R2 (OPEN), the old gate PASSed
    binding_empty = {"toolCalls": [{"id": "tool-" + x, "name": "c1_multi", "arguments": {}}
                                   for x in "ABC"],
                     "toolResults": [], "roundId": "case-c-interrupt-r01"}
    verdict = verifier(snap, [], binding_empty, disconnect, stable, round_info=round_info)
    emit(results, "EMPTY-ARGS-NO-IMAGE-NOT-PASS", "verify_disconnect",
         not verdict.ok, verdict.status, verdict.reasons, ["r1b"], {})


def _engine_stage_mocks(mod, ps_mode="normal"):
    L = mod["L"]
    pkg = "own.debug"
    stage = {"engine": "old", "page": "chat"}

    def stat(pid, ppid, start):
        # fields: pid (comm) state ppid + 13 zeros + priority/nice/threads/itreal + start
        return "%d (proc) S %d %s %d" % (pid, ppid, " ".join(["0"] * 17), start)

    def adb(tag, tail, **kwargs):
        if ps_mode == "fail":
            return S(exit=1, timed_out=False, text=lambda: "")
        if tail[1] == "ps":
            text = ("PID PPID NAME ARGS\n"
                    "100 1 own.debug own.debug\n"
                    "200 1 libnode.so /data/data/own.debug/files/libnode.so cli.js\n")
            if stage["engine"] == "new":
                text += "201 100 libnode.so /data/data/own.debug/files/libnode.so cli.js\n"
        elif tail[-1].endswith("/cmdline"):
            text = pkg + "\x00"
        elif "/201/" in tail[-1]:
            text = stat(201, 100, 30)
        else:
            text = stat(100, 1, 10)
        return S(exit=0, timed_out=False, text=lambda: text)

    def screen(*args):
        text = L.ENGINE_STOPPED_TEXT if stage["engine"] == "stopped" else L.ENGINE_RUNNING_TEXT
        return S(page=lambda: stage["page"], stop_visible=False, all_texts=[text],
                 message_descs=[], to_dict=lambda: {"text": text})

    def nav(tag, label):
        stage["page"] = "engine" if label == L.ENGINE_NAV else "chat"

    def action(tag, label):
        stage["engine"] = "stopped" if label == L.ENGINE_STOP else "new"

    dev = S(package=pkg, _adb=adb, _write=lambda *a: None, snapshot=screen,
            tap_nav=nav, tap_engine_action=action, sleep=lambda *a: None)
    return dev


def test_e_cycle_old_pid_alive(mod, kind, results):
    extra = mod["extra"]
    dev = _engine_stage_mocks(mod)
    case = object.__new__(extra.CaseE)
    case.cfg = {"engineStopSeconds": 0.25, "processPollSeconds": 0.005,
                "engineStartSeconds": 0.25}
    case.device, case._save = dev, lambda: None
    case.run_state = {"engineBefore": {"pid": 200, "ppid": 100, "startTime": 20},
                      "roundOne": {"process": {"app": {"pid": 100}}}}
    try:
        result = case.e_cycle()
        rejected = False
        status = "ACCEPTED"
        reasons = [result]
    except (mod["GateBlocked"], mod["DeviceError"]) as exc:
        rejected = True
        status = type(exc).__name__
        reasons = getattr(exc, "reasons", [str(exc)])
    emit(results, "LEADER-E-CYCLE-OLD-PID-REPARENTED-ALIVE", "CaseE.e_cycle stop",
         rejected, status, reasons, ["r1b"],
         {"oldPid": 200, "psRowPpid": 1, "engineChild": None})


def test_e_cycle_ps_unknown(mod, kind, results):
    extra = mod["extra"]
    dev = _engine_stage_mocks(mod, ps_mode="fail")
    case = object.__new__(extra.CaseE)
    case.cfg = {"engineStopSeconds": 0.2, "processPollSeconds": 0.005}
    case.device, case._save = dev, lambda: None
    case.run_state = {"engineBefore": {"pid": 200, "ppid": 100, "startTime": 20},
                      "roundOne": {"process": {"app": {"pid": 100}}}}
    try:
        case.e_cycle()
        rejected, status, reasons = False, "ACCEPTED", []
    except (mod["GateBlocked"], mod["DeviceError"]) as exc:
        rejected, status = True, type(exc).__name__
        reasons = getattr(exc, "reasons", [str(exc)])
    emit(results, "E-CYCLE-PS-UNREADABLE-BLOCKED", "CaseE.e_cycle process identity",
         rejected, status, reasons, [], {})


def _scripted_case(mod, root: Path):
    N = mod["N"]
    cfg = N.make_config(str(root))
    world = mod["FakeWorld"](cfg)
    transport = mod["ScriptedTransport"](world.handler)
    dev = mod["Device"](cfg, transport=transport, transport_kind="scripted-test")
    return cfg, world, dev, transport


def test_same_phase_resend(mod, kind, results, root: Path):
    CaseD = mod["CaseD"]
    cfg, world, dev1, tr1 = _scripted_case(mod, root)
    case1 = CaseD(cfg, dev1, tag="RESUME-PHASE")
    case1.d_preflight()
    case1.d_reset()
    case1.run_state["phaseIndex"] = 2       # inside the D3 send phase
    case1._save()
    case1._send_mode("D3", "success", cfg["promptSuccess"])
    sends_first = len(world.sends)
    case2 = CaseD(cfg, mod["Device"](cfg, transport=mod["ScriptedTransport"](world.handler),
                                     transport_kind="scripted-test"),
                  tag="RESUME-PHASE", resume=True)
    caught = None
    try:
        result = case2.execute()
    except (mod["GateBlocked"], mod["DeviceError"]) as exc:
        result = None
        caught = "%s: %s" % (type(exc).__name__, str(exc)[:220])
    sends_total = len(world.sends)
    rounds = sorted(case2.run_state.get("rounds") or {})
    phase_index = case2.run_state.get("phaseIndex")
    pending = ((result or {}).get("pendingVisual") or {}) if isinstance(result, dict) else {}
    pending_round = (pending.get("runBinding") or {}).get("roundId")
    # A passing recovery must reach the SPECIFIC persisted progress boundary: the resume
    # adopts the already-sent round, advances to the D7 screenshot phase and pauses with
    # the bound pending image.  A swallowed exception or an arbitrary later error is not
    # progress and must never satisfy this gate.
    reached_pause = (isinstance(result, dict)
                     and result.get("status") == "PAUSED_FOR_VISUAL_REVIEW"
                     and result.get("exitCode") == 3
                     and phase_index == 6
                     and pending.get("tag") == "D-resumed-terminal"
                     and pending_round == "case-d-success-r01")
    rejected = (caught is None
                and sends_total == 1
                and rounds == ["case-d-success-r01"]
                and sends_first == 1
                and reached_pause)
    emit(results, "SAME-PHASE-RESUME-NO-RESEND", "CaseRunner._send_mode phase reuse",
         rejected, "sends=%d" % sends_total,
         ["rounds=%r" % (rounds,), "firstRunSends=%d" % sends_first,
          "status=%r" % ((result or {}).get("status") if isinstance(result, dict) else None,),
          "phaseIndex=%r" % (phase_index,),
          "pendingVisual=%r" % ({"tag": pending.get("tag"),
                                 "roundId": pending_round},),
          "exception=%r" % (caught,)],
         ["r1b"], {"phaseIndexRestoredAt": 2, "expectedPausePhaseIndex": 6})


def test_terminal_timeout_accept(mod, kind, results):
    CaseD, L = mod["CaseD"], mod["L"]
    cards = [L.Card(x, "success", "success", 1.0,
                    "FINAL-%s [Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]" % x, "c-" + x) for x in "ABC"]
    snap = snapshot_of(L, cards)
    snap.find_assistant_final = lambda text: [text] if text else []
    record = {"roundId": "case-d-success-r01", "mode": "success",
              "baselineCardHashes": [], "baselineCards": [], "scenario": "case-d",
              "caseId": "TAG-case-d-success-r01", "prepareId": "prep", "prompt": "p",
              "sentAtMs": 1, "session": {"path": "files/s.jsonl"}}
    case = object.__new__(CaseD)
    case.tag, case.case_type, case.variant = "TAG", "case-d", None
    case.transport_kind = "scripted-test"
    case.cfg = {"pollSeconds": 0.0, "fakeProvider": "probe-faux", "fakeModel": "model",
                "modeTimeoutSeconds": 0.01}
    case.identity = {"identitySha256": "c" * 64}
    case.run_state = {"phases": [], "phaseIndex": 3, "rounds": {"case-d-success-r01": record},
                      "plannedRound": {"roundId": "case-d-success-r01", "roundIndex": 1,
                                       "mode": "success", "sent": True},
                      "session": record["session"]}
    case._save = lambda: None
    device = S()
    device.poll_until = lambda *a, **k: (None, [{"stopVisible": False,
                                                 "cards": len(cards)}])
    device.snapshot = lambda *a, **k: snap
    device.sleep = lambda *a: None
    good_binding = {
        "toolCalls": [{"id": "good-" + x, "name": "c1_multi",
                       "arguments": {"label": x, "mode": "success"}} for x in "ABC"],
        "toolResults": [{"toolCallId": "good-" + x, "toolName": "c1_multi",
                         "texts": ["FINAL-" + x, "[Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]"],
                         "imageCount": 1} for x in "ABC"],
        "assistantTexts": ["C1 final success"],
        "sessionPath": "files/s.jsonl", "sessionSha256": "d" * 64,
        "roundId": "case-d-success-r01"}
    device.session = S(bind_round=lambda *a, **k: good_binding)
    device.scroll = lambda *a, **k: {"snapshot": snap}
    device.state = S(load_sends=lambda: {record["caseId"]: record})
    case.device = device
    try:
        out = case._accept("TIMEOUT", "success", record, timeout=0.01)
        rejected, status = False, "ACCEPTED"
        reasons = ["terminalTimeouts=%r" % ((case.run_state.get("terminalTimeouts") or []),),
                   "verdict=%r" % (out,)]
    except (mod["GateBlocked"], mod["DeviceError"]) as exc:
        rejected, status = True, type(exc).__name__
        reasons = getattr(exc, "reasons", [str(exc)])
    emit(results, "TERMINAL-TIMEOUT-NOT-ACCEPTED", "CaseRunner._terminal timeout",
         rejected, status, reasons, ["r1b"], {})


def test_reobserve_layer_swap(mod, kind, results):
    extra, L = mod["extra"], mod["L"]
    old_cards = [L.Card(None, None, "error", 1, "partial-X-3", "old-" + x) for x in "ABC"]
    new_cards = [L.Card(None, None, "error", 1, "other-X-3", "new-" + x) for x in "ABC"]
    snap = snapshot_of(L, new_cards)
    case = object.__new__(extra.CaseC)
    case.cfg = {"stablePolls": 1, "pollSeconds": 0.0}
    case.run_state = {"terminalObserved": {"interrupt": {
        "snapshot": {"cards": [c.to_dict() for c in old_cards]},
        "stable": {"consecutive": 3, "cardHashes": sorted(c.sha for c in old_cards)},
        "history": []}}, "screenshots": {}}
    case._save = lambda: None
    device = S(snapshot=lambda *a, **k: snap, sleep=lambda *a: None)
    case.device = device
    record = {"roundId": "case-c-interrupt-r01", "mode": "interrupt", "baselineCardHashes": []}
    try:
        case._reobserve("SWAP", record, "interrupt", 0.05, stored_key="interrupt")
        rejected, status = False, "ACCEPTED"
        reasons = ["(page changed but reobserve accepted it)"]
    except (mod["GateBlocked"], mod["DeviceError"]) as exc:
        rejected, status = True, type(exc).__name__
        reasons = getattr(exc, "reasons", [str(exc)])
    emit(results, "REOBSERVE-CARDHASHES-LAYER-SWAP", "ExtraCase._reobserve",
         rejected, status, reasons, ["r1b"], {"stored": 3, "current": 3,
                                              "cardSetChanged": True})


def _verdict_test(mod, name, gate, fn, expected_reject_status, results):
    E = mod["E"]
    try:
        verdict = fn()
        rejected = not verdict.ok
        status, reasons = verdict.status, verdict.reasons
    except Exception as exc:  # noqa: BLE001 - arbitrary exceptions are NOT a target rejection
        rejected, status, reasons = False, type(exc).__name__ + ": " + str(exc)[:180], []
    reached = status in expected_reject_status if rejected else False
    emit(results, name, gate, rejected and reached, status, reasons, [],
         {"expectedRejectStatus": list(expected_reject_status)})


def test_previously_fixed_gates(mod, kind, results):
    E, L = mod["E"], mod["L"]

    def card(label, output=None, terminal="success", mode="success"):
        return L.Card(label, mode, terminal, 1.0,
                      output or ("FINAL-%s [Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]" % label),
                      "fixed-" + label + "-" + str(terminal) + str(mode))

    def binding(prefix, wrong=False):
        return {"toolCalls": [{"id": prefix + x, "name": "wrong_tool" if wrong else "c1_multi",
                               "arguments": {"label": "WRONG" if wrong else x,
                                             "mode": "error" if wrong else "success"}}
                              for x in "ABC"],
                "toolResults": [{"toolCallId": prefix + x, "toolName": "c1_multi",
                                 "texts": ["FINAL-" + x, "[Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]"],
                                 "imageCount": 1} for x in "ABC"],
                "assistantTexts": ["C1 final success"]}

    def snap(cards, stop=False):
        s = snapshot_of(L, cards, stop)
        s.find_assistant_final = lambda text: [text] if text else []
        return s

    _verdict_test(mod, "FIXED-R1-RUNNING-CARDS-BINDING-ERROR", "verify_round",
                  lambda: E.verify_round("success",
                                         snap([card(x, terminal=None) for x in "ABC"]),
                                         [], {"error": "session read failed"}),
                  ("STILL_RUNNING", "BINDING_INCOMPLETE"), results)
    _verdict_test(mod, "FIXED-R3-WRONG-TOOL-NAME-ARGS", "verify_round",
                  lambda: E.verify_round("success", snap([card(x) for x in "ABC"]), [],
                                         binding("unrelated-", wrong=True)),
                  ("BINDING_INCOMPLETE", "WRONG_ROUND"), results)
    _verdict_test(mod, "FIXED-R4-FOREIGN-FINALS", "verify_round",
                  lambda: E.verify_round("success",
                                         snap([card(x, "FINAL-A FINAL-B FINAL-C "
                                                       "[Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]") for x in "ABC"]),
                                         [], binding("good-")),
                  ("MISSING_TOOL_TERMINAL", "BINDING_INCOMPLETE"), results)
    _verdict_test(mod, "FIXED-R7-CARD-TEXT-NOT-BOUND", "verify_round",
                  lambda: E.verify_round("success",
                                         snap([card(x, "FINAL-%s foreign tail "
                                                       "[Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]" % x)
                                               for x in "ABC"]),
                                         [], binding("good-")),
                  ("BINDING_INCOMPLETE", "MISSING_TOOL_TERMINAL"), results)
    _verdict_test(mod, "FIXED-R8-NO-TOOL-RESULTS", "verify_round",
                  lambda: E.verify_round("success", snap([card(x) for x in "ABC"]), [],
                                         {"toolCalls": binding("good-")["toolCalls"],
                                          "assistantTexts": ["C1 final success"]}),
                  ("BINDING_INCOMPLETE", "MISSING_TOOL_TERMINAL", "WRONG_ROUND"), results)
    old = [card(x) for x in "ABC"]
    dup = snap(old + [card(x, "FINAL-%s v2 [Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]" % x) for x in "ABC"] + [old[0]])
    _verdict_test(mod, "FIXED-R6-SEVEN-CARDS-DUPLICATE", "verify_round",
                  lambda: E.verify_round("success", dup, [], binding("good-")),
                  ("DUPLICATE_CARDS", "WRONG_CARDS"), results)


def test_tool_started_gate(mod, kind, results):
    """The tool-started stage: PASS only with the complete original evidence AND the real
    per-request contract (tool request and follow-up are two distinct HTTP requests).

    The old R2 sample reused one serial for both rows because FakeWorld did too; it is
    kept as the original misplaced counterexample and must be rejected under the same
    criteria, together with wrong-round/late-row/reversed/missing-follow-up samples.
    """
    E, L = mod["E"], mod["L"]
    if not hasattr(E, "verify_tool_started_truncation"):
        emit(results, "TOOL-STARTED-POSITIVE", "verify_tool_started_truncation",
             False, "MISSING_VERIFIER", ["R2 only"], [], {})
        return

    def card(label):
        return L.Card(label, "interrupt-tools", "success", 1.0,
                      "FINAL-%s [Image: original 4096x2048, displayed at 2000x1000. "
                      "Multiply coordinates by 2.05 to map to original image.]" % label,
                      "ts-" + label)

    cards = [card(x) for x in "ABC"]
    snap = snapshot_of(L, cards)
    round_id = "case-c-tools-interrupt-tools-r01"
    ids = ["t-" + x for x in "ABC"]
    binding = {"toolCalls": [{"id": "t-" + x, "name": "c1_multi",
                              "arguments": {"label": x, "mode": "interrupt-tools"}}
                             for x in "ABC"],
               "toolResults": [{"toolCallId": "t-" + x, "toolName": "c1_multi",
                                "texts": ["FINAL-" + x, "[Image: original 4096x2048, "
                                          "displayed at 2000x1000. Multiply coordinates by "
                                          "2.05 to map to original image.]"],
                                "imageCount": 1} for x in "ABC"],
               "roundId": round_id}
    stable = {"consecutive": 3, "cardHashes": sorted(snap.card_hashes())}

    def metadata(tool_serial=1, follow_serial=2, tool_ids=None, first_at=1000,
                 follow_at=1100, tool_index=0, follow_index=1):
        return {"toolRequest": {"serial": tool_serial, "fixtureIndex": tool_index,
                                "at": first_at, "mode": "interrupt-tools",
                                "followup": False, "responseEndsDone": True,
                                "deliberateDisconnect": False},
                "followup": {"serial": follow_serial, "fixtureIndex": follow_index,
                             "at": follow_at, "mode": "interrupt-tools",
                             "followup": True,
                             "toolIds": list(ids if tool_ids is None else tool_ids),
                             "deliberateDisconnect": True, "responseEndsDone": False,
                             "responseBytes": 900, "responseSha256": "b" * 64}}

    round_info = {"roundId": round_id, "caseId": "TAG-" + round_id, "sentAtMs": 990,
                  "fixtureRequest": {"serial": 1, "index": 0}}

    def run(name, sample, extra=None):
        try:
            verdict = E.verify_tool_started_truncation(snap, [], binding, sample, stable,
                                                       round_info=round_info)
            rejected, status, reasons = not verdict.ok, verdict.status, verdict.reasons
        except Exception as exc:  # noqa: BLE001 - arbitrary exceptions are not target rejections
            rejected, status, reasons = False, type(exc).__name__ + ": " + str(exc)[:160], []
        emit(results, name, "verify_tool_started_truncation", rejected, status, reasons,
             [], dict(extra or {}))

    # real contract: two different requests, consecutive serials, follow-up tool ids are
    # exactly this round's three real toolCall ids
    run("TOOL-STARTED-GATE-POSITIVE", metadata())
    # the original misplaced R2 sample (one serial reused for both rows) must be refused
    run("TOOL-STARTED-OLD-SAME-SERIAL-MISPLACED", metadata(follow_serial=1),
        {"note": "original misplaced counterexample: same serial for two rows"})
    # a late/foreign row with a serial that is not the next request
    run("TOOL-STARTED-WRONG-ROUND-ROW", metadata(follow_serial=7, tool_ids=[]),
        {"note": "not the immediately next request of this round"})
    # append order/time boundary reversed (late old row re-used as follow-up)
    run("TOOL-STARTED-REVERSED-ORDER", metadata(first_at=1200, follow_at=1100),
        {"note": "follow-up predates the tool request"})
    # follow-up row lists ids that are not this round's real toolCall ids
    run("TOOL-STARTED-WRONG-TOOL-IDS",
        metadata(tool_ids=["foreign-A", "foreign-B", "foreign-C"]),
        {"note": "derived toolIds must equal the session's real toolCall ids"})
    # missing image at the target gate
    no_image = [L.Card(x, "interrupt-tools", "success", 1.0, "FINAL-%s" % x, "ni-" + x)
                for x in "ABC"]
    try:
        verdict = E.verify_tool_started_truncation(snapshot_of(L, no_image), [], binding,
                                                   metadata(), stable, round_info=round_info)
        ok = (not verdict.ok) and verdict.status == "MISSING_IMAGE"
        emit(results, "TOOL-STARTED-GATE-MISSING-IMAGE", "verify_tool_started_truncation",
             ok, verdict.status, verdict.reasons, [], {})
    except Exception as exc:  # noqa: BLE001
        emit(results, "TOOL-STARTED-GATE-MISSING-IMAGE", "verify_tool_started_truncation",
             False, type(exc).__name__, [str(exc)[:160]], [], {})
    # wrong non-empty arguments at the target gate
    wrong = {"toolCalls": [{"id": "t-" + x, "name": "c1_multi",
                            "arguments": {"label": "WRONG", "mode": "success"}}
                           for x in "ABC"],
             "toolResults": binding["toolResults"], "roundId": round_id}
    try:
        verdict = E.verify_tool_started_truncation(snapshot_of(L, cards), [], wrong,
                                                   metadata(), stable, round_info=round_info)
        emit(results, "TOOL-STARTED-GATE-WRONG-ARGS", "verify_tool_started_truncation",
             not verdict.ok, verdict.status, verdict.reasons, [], {})
    except Exception as exc:  # noqa: BLE001
        emit(results, "TOOL-STARTED-GATE-WRONG-ARGS", "verify_tool_started_truncation",
             False, type(exc).__name__, [str(exc)[:160]], [], {})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--kind", required=True, choices=["r1b", "r2"])
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    output_parent = Path(args.out).resolve().parent
    output_parent.relative_to(Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]).resolve())
    tree = Path(args.tree).resolve()
    mod = load(tree)
    results = []
    test_disconnect_unknown_to_pass(mod, args.kind, results)
    test_e_cycle_old_pid_alive(mod, args.kind, results)
    test_e_cycle_ps_unknown(mod, args.kind, results)
    with tempfile.TemporaryDirectory(prefix="same-phase-", dir=output_parent) as owned:
        test_same_phase_resend(mod, args.kind, results, Path(owned))
    test_terminal_timeout_accept(mod, args.kind, results)
    test_reobserve_layer_swap(mod, args.kind, results)
    test_previously_fixed_gates(mod, args.kind, results)
    test_tool_started_gate(mod, args.kind, results)
    failures = []
    for item in results:
        expects_defect = args.kind in item["defectExpectedOn"]
        if expects_defect:
            ok = not item["rejected"]
        elif item["test"].endswith("-POSITIVE") or "GATE-POSITIVE" in item["test"]:
            ok = not item["rejected"]
        else:
            ok = item["rejected"]
        item["meetsExpectation"] = ok
        if not ok:
            failures.append(item["test"])
    defects = [r["test"] for r in results
               if not r["rejected"] and args.kind in r["defectExpectedOn"]]
    report = {"tree": str(tree), "kind": args.kind, "results": results,
              "tests": len(results),
              "meetsExpectation": len(results) - len(failures),
              "failures": failures, "defects": defects}
    Path(args.out).write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf8")
    print(json.dumps({"kind": args.kind, "tests": report["tests"],
                      "meetsExpectation": report["meetsExpectation"],
                      "failures": failures,
                      "defects":[r["test"] for r in results if not r["rejected"]
                                 and args.kind in r["defectExpectedOn"]]},
                     ensure_ascii=False))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
