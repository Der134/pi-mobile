"""Reproduce DS3-R1 red cases through real script methods against one tree.

Usage: python -B repro_reds.py --tree <root with tools/ds3r1> --out <json>

The tests use mocked device I/O only (no device, no network).  Each test reports
whether the defect was reproduced; 'defectReproduced' true means the script's own
real method returned the wrong (permissive) result on the exact leader red fixture.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True


def run(tree: Path):
    sys.path.insert(0, str(tree / "tools"))
    from ds3r1 import layout as L
    from ds3r1.device import Device, GateBlocked
    from ds3r1.expectations import verify_round
    from ds3r1 import lifecycle_extra as extra

    results = []

    def emit(name, defect, detail):
        results.append({"test": name, "defectReproduced": bool(defect), "detail": detail})

    # R1: CaseC.c_accept returns PASS for three still-running (terminal=None), image-less
    # cards while the session binding failed.
    cards = [L.Card(label, "interrupt", None, None, "partial-%s-3" % label, "raw-running-%s" % label)
             for label in "ABC"]
    snap = SimpleNamespace(cards=cards, stop_visible=False,
                           find_assistant_final=lambda text: [],
                           card_hashes=lambda: {c.sha for c in cards},
                           page=lambda: "chat")
    case = object.__new__(extra.CaseC)
    case.run_state = {"sends": {"interrupt": {"baselineCardHashes": [], "prompt": "C1R2 interrupt",
                                             "sentAtMs": 1,
                                             "fixtureRequest": {"ok": True, "index": 0}}},
                      "disconnectFixture": {"deliberateDisconnect": True, "serial": 1,
                                            "responseBytes": 100},
                      "screenshots": {}}
    case.device = SimpleNamespace(snapshot=lambda *a: snap)
    case._bind = lambda *a: {"error": "no bound session path recorded for this round"}
    case._save = lambda: None
    try:
        out = case.c_accept()
        emit("R1-case-c-accept-running-cards-binding-error", out.get("verdict") == "PASS",
             {"verdict": out.get("verdict"), "checks": out.get("checks")})
    except Exception as exc:  # noqa: BLE001
        emit("R1-case-c-accept-running-cards-binding-error", False,
             {"raised": type(exc).__name__, "error": str(exc)})

    # R2: D/E second success send is refused because the case id is tag+mode and the
    # sealed StateStore/send_blockers reject the duplicate.
    cfg = {"deviceSerial": "serial", "package": "own.debug", "apkSha256": "a" * 64,
           "fakeProvider": "probe-faux", "fakeModel": "model"}
    nodes = [{"class": "android.widget.EditText", "text": "C1R2 success"},
             {"class": "android.widget.Button", "content-desc": L.SEND_BUTTON,
              "interactions": ["CLICKABLE"]},
             {"class": "android.widget.Button", "content-desc": "probe-faux",
              "interactions": ["CLICKABLE"]}]
    prep = SimpleNamespace(prepare_id="prep", nonce="nonce", nodes=nodes, payload_sha="b" * 64,
                           raw_len=100)
    snap2 = L.Snapshot("prep", "nonce", nodes, "b" * 64, 100)
    for cls, method in ((extra.CaseD, "d_new_round"), (extra.CaseE, "e_round_two")):
        used = {"TAG-success": {"firstRound": "already recorded"}}
        dev = object.__new__(Device)
        dev.cfg, dev.serial, dev.package = cfg, "serial", "own.debug"
        dev.installed_apk_verified, dev._last_prepare = "a" * 64, prep
        dev.expected_provider_labels = ["probe-faux", "probe-faux \u00b7 model"]
        dev.state = SimpleNamespace(last_command=lambda: None, load_sends=lambda: used)
        dev._latch_blockers = dev._unfinished_session_blockers = lambda: []
        dev._adb = lambda *a, **k: SimpleNamespace(text=lambda: "package:/data/app/own.debug/base.apk")
        dev.prepare = lambda *a, **k: prep
        dev.snapshot = lambda *a: snap2
        dev.tap_composer = dev.clear_composer = dev.type_text = lambda *a: None

        def forbidden_probe(*a, **k):
            raise AssertionError("send path reached the local probe before blocking")

        dev.probe_current_state = forbidden_probe
        case = object.__new__(cls)
        case.tag, case.cfg, case.device = "TAG", cfg, dev
        case.fixture = SimpleNamespace(baseline=lambda: 0)
        case.case_type = "case-d" if cls is extra.CaseD else "case-e"
        case.variant, case.transport_kind, case.resume_mode = None, "scripted-test", False
        case.identity = {"identitySha256": "c" * 64}
        case._save = lambda: None
        case.run_state = {"session": {}, "sends": {"success": {"caseId": "TAG-success"}},
                          "rounds": {}, "roundCounter": {}}
        try:
            getattr(case, method)()
        except GateBlocked as exc:
            dup = "already used" in "; ".join(exc.reasons)
            emit("R2-%s-second-success-round" % cls.__name__, dup,
                 {"observed": "BLOCKED", "reasons": exc.reasons})
        except Exception as exc:  # noqa: BLE001
            # any other outcome means the duplicate-id gate did not fire: the second
            # logical round is no longer refused because of the tag+mode collision.
            emit("R2-%s-second-success-round" % cls.__name__, False,
                 {"observed": type(exc).__name__, "error": str(exc)})
        else:
            emit("R2-%s-second-success-round" % cls.__name__, False,
                 {"observed": "NOT_BLOCKED"})

    # R3/R4: verify_round passes a round whose real tool calls are wrong and whose cards
    # each carry all three FINAL markers.
    def card(label, generation, output=None):
        return L.Card(label, "success", "success", 1,
                      output or "FINAL-" + label + " [Image: original 1x1]",
                      generation + "-" + label)

    def snapshot(cards):
        return SimpleNamespace(cards=cards, stop_visible=False,
                               find_assistant_final=lambda text: [text],
                               card_hashes=lambda: {c.sha for c in cards})

    def binding(prefix, wrong=False):
        return {"toolCalls": [{"id": prefix + x,
                               "name": "wrong_tool" if wrong else "c1_multi",
                               "arguments": {"label": "WRONG" if wrong else x,
                                             "mode": "error" if wrong else "success"}}
                              for x in "ABC"],
                "assistantTexts": ["C1 final success"]}

    old = [card(x, "old") for x in "ABC"]
    verdict = verify_round("success", snapshot(old), [], binding("unrelated-", wrong=True))
    emit("R3-wrong-tool-name-and-arguments", bool(verdict.ok),
         {"status": verdict.status, "reasons": verdict.reasons})

    foreign = [card(x, "foreign", "FINAL-A FINAL-B FINAL-C [Image: original 1x1]") for x in "ABC"]
    verdict = verify_round("success", snapshot(foreign), [], binding("good-"))
    emit("R4-foreign-FINAL-on-every-card", bool(verdict.ok),
         {"status": verdict.status, "reasons": verdict.reasons})

    # R7: a card's model text differs from its own toolResult text but the FINAL marker
    # and image are present, so the old predicate passes an unbound card.
    tampered = [card(x, "tampered",
                     "FINAL-%s plus foreign tail [Image: original 1x1]" % x) for x in "ABC"]
    bound = binding("good-")
    bound["toolResults"] = [
        {"toolCallId": "good-" + x, "toolName": "c1_multi",
         "texts": ["FINAL-" + x, "[Image: original 1x1]"], "imageCount": 1}
        for x in "ABC"]
    verdict = verify_round("success", snapshot(tampered), [], bound)
    emit("R7-card-text-not-bound-to-tool-result", bool(verdict.ok),
         {"status": verdict.status, "reasons": verdict.reasons})

    # R8: a success round with no per-tool terminal results at all is still passed by the
    # old predicate; the DS3-R1 contract keeps it UNKNOWN (never PASS).
    clean = [card(x, "clean") for x in "ABC"]
    no_results = binding("good-")
    verdict = verify_round("success", snapshot(clean), [], no_results)
    emit("R8-missing-tool-results-kept-unknown", bool(verdict.ok),
         {"status": verdict.status, "reasons": verdict.reasons})

    # R5: E engine cycle passes on page text alone while the process identity is unknown.
    case = object.__new__(extra.CaseE)
    case.cfg, case.run_state, case._save = {}, {}, lambda: None
    chat = SimpleNamespace(page=lambda: "chat", stop_visible=False)
    case._process_snapshot = lambda *a: {"known": False, "reason": "ps unavailable"}

    def poll_status(tag, predicate, **kwargs):
        text = L.ENGINE_STOPPED_TEXT if "stopped" in tag else L.ENGINE_RUNNING_TEXT
        status = SimpleNamespace(all_texts=[text], message_descs=[],
                                 to_dict=lambda: {"page": "engine", "text": text})
        return (status, []) if predicate(status) else (None, [])

    case.device = SimpleNamespace(tap_nav=lambda *a: None, tap_engine_action=lambda *a: None,
                                  poll_until=poll_status, snapshot=lambda *a: chat)
    try:
        result = case.e_cycle()
        emit("R5-engine-cycle-with-unknown-process", result == {"stopped": True, "started": True},
             {"observed": result, "storedProcess": case.run_state.get("engineStarted", {}).get("process")})
    except Exception as exc:  # noqa: BLE001
        emit("R5-engine-cycle-with-unknown-process", False,
             {"raised": type(exc).__name__, "error": str(exc)})

    # R6: E round two passes with 7 cards (old 3 + new 3 + duplicate old A).
    new = [card(x, "new") for x in "ABC"]
    dup = snapshot(old + new + [old[0]])
    case = object.__new__(extra.CaseE)
    case.cfg = {}
    case.run_state = {"roundOne": {"hashes": [c.sha for c in old],
                                   "toolIds": ["old-" + x for x in "ABC"]},
                      "sends": {}}
    case._save = lambda: None
    case.case_type = "case-e"

    def fake_send(*args, **kwargs):
        record = {"roundId": "case-e-success-r02", "mode": "success",
                  "scenario": "case-e", "roundIndex": 2,
                  "baselineCardHashes": [c.sha for c in old],
                  "baselineCards": [c.to_dict() for c in old],
                  "caseId": "TAG-case-e-success-r02", "prompt": "C1R2 success",
                  "sentAtMs": 1, "session": {"path": "files/session.jsonl"}}
        case.run_state.setdefault("sends", {})["success"] = record
        return record

    case._send_mode = fake_send
    case._bind = lambda *a: binding("new-")
    case._terminal = lambda *a, **k: dup
    case.device = SimpleNamespace(snapshot=lambda *a: dup)
    try:
        result = case.e_round_two()
        emit("R6-round-two-with-duplicate-old-card",
             result.get("accepted", {}).get("verdict") == "PASS" and result.get("cardsNow") == 7,
             {"verdict": result.get("accepted", {}).get("verdict"),
              "cardsNow": result.get("cardsNow")})
    except Exception as exc:  # noqa: BLE001
        emit("R6-round-two-with-duplicate-old-card", False,
             {"raised": type(exc).__name__, "error": str(exc)})

    return {"tree": str(tree), "results": results,
            "defectsReproduced": sum(1 for r in results if r["defectReproduced"]),
            "testCount": len(results)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    report = run(Path(args.tree).resolve())
    text = json.dumps(report, indent=1, ensure_ascii=False)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n", encoding="utf8")
    print(json.dumps({"tree": report["tree"], "defectsReproduced": report["defectsReproduced"],
                      "testCount": report["testCount"],
                      "results": [{r["test"]: r["defectReproduced"]} for r in report["results"]]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
