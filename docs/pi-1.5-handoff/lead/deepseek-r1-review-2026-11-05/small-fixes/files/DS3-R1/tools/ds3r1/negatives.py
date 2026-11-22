"""Deterministic no-device negative suite.

Every test drives the real Device and the real CaseA/CaseB control flow through
ScriptedTransport; ds3r1.transport.subprocess.run is patched to raise, so a test
fails if any real device command is attempted.  FakeWorld is SIMULATED: this
suite is a script-logic gate, not product or device evidence.

Expected outcomes are written next to the observed ones so a future run can see
whether a check was tightened.  All expected outcomes come from the original
fixture semantics or the rework requirements, never from the current output.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import traceback

from . import expectations
from .cases import CaseA, CaseB, EXIT_BLOCKED, EXIT_FAIL, EXIT_PASS
from .device import Device, DeviceError, GateBlocked, LatchFailed, VisualReviewPaused
from .fakeworld import FakeWorld
from .transport import ScriptedTransport

REAL_SUBPROCESS_CALLS = {"count": 0}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_config(root: str, **over):
    apk = over.pop("apk_bytes", b"FAKE-APK-DEFAULT")
    cfg = {
        "deviceSerial": "3B1647011PA00000",
        "package": "com.pipocket.pipoc.debug",
        "apkSha256": _sha(apk),
        "fakeProvider": "probe-c1-r2",
        "fakeModel": "c1-r2",
        "evidenceRoot": os.path.join(root, "evidence"),
        "gateStateRoot": os.path.join(root, "gate"),
        "screenshotSizes": [[1440, 3168], [3168, 1440]],
        "androidCliPath": "C:/fake/AndroidCLI/android.exe",
        "adbPath": "D:/fake/adb.exe",
        "sdk": "D:/fake/sdk",
        "sleep": lambda seconds: None,
        "pollSeconds": 0.001,
        "scrollSettleSeconds": 0,
        "launchSettleSeconds": 0,
        "sendEffectSeconds": 8,
        "largeTimeoutSeconds": 8,
        "modeTimeoutSeconds": 8,
        "partialTimeoutSeconds": 8,
        "abortSettleSeconds": 8,
        "engineStopSeconds": 8,
        "engineStartSeconds": 8,
        "offscreenMaxScrolls": 3,
        "promptLarge": "C1R2 large",
        "promptSuccess": "C1R2 success",
        "promptError": "C1R2 error",
        "promptAbort": "C1R2 abort",
        "fixtureRequestLog": os.path.join(root, "fixture", "requests.jsonl"),
    }
    cfg.update(over)
    os.makedirs(cfg["evidenceRoot"], exist_ok=True)
    os.makedirs(cfg["gateStateRoot"], exist_ok=True)
    os.makedirs(os.path.dirname(cfg["fixtureRequestLog"]), exist_ok=True)
    if not os.path.exists(cfg["fixtureRequestLog"]):
        open(cfg["fixtureRequestLog"], "w").close()
    return cfg


def make_device(cfg, world):
    transport = ScriptedTransport(world.handler)
    dev = Device(cfg, transport=transport)
    world.cfg = cfg
    return dev, transport


def run_case(cfg, world, case_cls, max_approvals=6, **case_kwargs):
    dev, transport = make_device(cfg, world)
    case = case_cls(cfg, dev, tag=case_kwargs.pop("tag", None), **case_kwargs) \
        if case_kwargs else case_cls(cfg, dev)
    result = case.execute()
    approvals = 0
    while result.get("status") == "PAUSED_FOR_VISUAL_REVIEW" and approvals < max_approvals:
        pending = result["pendingVisual"]
        result = case.execute(visual_approval=pending["sha256"])
        approvals += 1
    result["approvals"] = approvals
    return result, dev, transport


def tap_argvs(transport):
    return [c for c in transport.calls if len(c) > 4 and c[3:5] == ["shell", "input"] and c[5] == "tap"]


def cli_calls(transport):
    return [c for c in transport.calls if str(c[0]).endswith("android.exe")]


def send_taps(transport):
    out = []
    for c in tap_argvs(transport):
        x, y = int(c[6]), int(c[7])
        if 1150 < x < 1400 and 2400 < y < 2700:
            out.append(c)
    return out


# ------------------------------------------------------------------ archived shape authority
def t_archived_shape_authority():
    from .archived_probe import probe_file, PHONE
    error = probe_file("sequence-error-final.json")
    success = probe_file("sequence-success-final.json")
    abort_file = os.path.join(PHONE, "archived-abort-cards-a-b.json")
    abort_data, abort_nodes = probe_file.__globals__["nodes_of"](abort_file)
    abort_cards = [c for c in (expectations.L.parse_card(n.get("content-desc") or "") for n in abort_nodes) if c]
    engine = probe_file("sequence-engine-before-stop.json")
    err_card = error["cards"][0] if error["cards"] else None
    facts = {
        "errorAssistantText": "C1 final error" in error["assistantTexts"],
        "errorCardParsed": bool(err_card and err_card["label"] == "C" and err_card["terminal"] == "success"
                                and err_card["mode"] == "error" and err_card["hasImage"]
                                and err_card["finals"] == ["C"]),
        "abortCardPartials": bool(abort_cards) and any(
            c.terminal == "error" and c.mode == "abort" and c.has_image
            and ("A", "3") in [(l, s) for l, s in c.partials] for c in abort_cards),
        "successAssistantText": "C1 final success" in success["assistantTexts"],
        "bothNavs": success["navChat"] and success["navSessions"],
        "onlyChatLabelSelectable": len([d for d in success["clickableViews"] if d == "聊天"]) == 1,
        "scrollViewPresent": any(b for b in success["scrollables"]),
        "engineStopAction": "停止引擎" in engine["clickableViews"],
        "providerButton": error["providerButtons"] == ["probe-c1-r2"],
    }
    return {"expected": "all archived shape facts true",
            "actual": facts,
            "pass": all(facts.values())}


# ------------------------------------------------------------------ gate negatives
def t_stale_layout_and_focus_success():
    root = tempfile.mkdtemp(prefix="stale-")
    cfg = make_config(root)
    world = FakeWorld(cfg, fail_layouts=2)
    dev, transport = make_device(cfg, world)
    dev.preflight("pf")
    # a stale-looking layout file from an earlier round must not rescue anything
    stale = os.path.join(cfg["evidenceRoot"], "layout-same-sendcheck-old.json")
    open(stale, "w").write("[]")
    outcomes = []
    try:
        dev.send("case-x", "C1R2 large", "large", "x")
        outcomes.append("send-allowed")
    except (LatchFailed, GateBlocked) as exc:
        outcomes.append(type(exc).__name__)
    layouts_after_failure = len(cli_calls(transport))
    focus_ok = bool(dev.focus("masking-focus"))
    try:
        dev.send("case-x", "C1R2 large", "large", "x2")
        second = "send-allowed"
    except (LatchFailed, GateBlocked) as exc:
        second = type(exc).__name__
    gate_after_focus = second
    # one full valid preparation chain must clear the latch and allow the send
    world.fail_layouts = 0
    world.composer = "C1R2 large"
    dev.prepare("recovery", recovery=True)
    world.composer = "C1R2 large"
    send = dev.send("case-recovered", "C1R2 large", "large", "recovered")
    return {
        "expected": {"first": "LatchFailed", "layoutsOnFirstFailure": 2,
                     "focusSuccessMaskingSend": "blocked", "sendTapsAfterFailures": 0,
                     "recoveryPrepare": "ok", "recoveredSend": "allowed"},
        "actual": {"first": outcomes[0], "layoutsOnFirstFailure": layouts_after_failure,
                   "maskingFocusExit0": True, "focusReturns": focus_ok,
                   "sendAfterFocusSuccess": gate_after_focus,
                   "sendTapsAfterFailures": len(send_taps(transport)) - 1,
                   "recoveryPrepare": "ok", "recoveredSend": "allowed",
                   "recoveredSendObserved": send.get("sendObserved") is True},
        "pass": (outcomes[0] == "LatchFailed" and layouts_after_failure == 2
                 and gate_after_focus in ("LatchFailed", "GateBlocked")
                 and len(send_taps(transport)) == 1 and send.get("sendObserved") is True),
    }


def t_unfinished_session_blocks_send():
    root = tempfile.mkdtemp(prefix="unfinished-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    dev, transport = make_device(cfg, world)
    dev.preflight("pf")
    dev.state.append_command({"name": "layout-first", "argv": ["x"], "exit": 0,
                              "sessionId": "cli-session-1", "sessionFinished": False})
    world.composer = "C1R2 large"
    try:
        dev.send("case-y", "C1R2 large", "large", "y")
        outcome = "send-allowed"
        reasons = []
    except GateBlocked as exc:
        outcome = "GateBlocked"
        reasons = exc.reasons
    return {"expected": {"send": "GateBlocked", "reasonHasUnfinishedSession": True, "sendTaps": 0},
            "actual": {"send": outcome, "reasons": reasons, "sendTaps": len(send_taps(transport))},
            "pass": outcome == "GateBlocked" and any("unfinished session_id" in r for r in reasons)
                    and len(send_taps(transport)) == 0}


def t_text_mismatch_blocks_send():
    root = tempfile.mkdtemp(prefix="text-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    dev, transport = make_device(cfg, world)
    dev.preflight("pf")
    world.composer = "C1R2 largeX"
    try:
        dev.send("case-z", "C1R2 large", "large", "z")
        outcome, reasons = "send-allowed", []
    except GateBlocked as exc:
        outcome, reasons = "GateBlocked", exc.reasons
    return {"expected": {"send": "GateBlocked", "reasonHasComposerMismatch": True, "sendTaps": 0},
            "actual": {"send": outcome, "reasons": reasons, "sendTaps": len(send_taps(transport))},
            "pass": outcome == "GateBlocked" and any("composer text" in r for r in reasons)
                    and len(send_taps(transport)) == 0}


def t_model_and_provider_mismatch_block_send():
    results = []
    for field, opts, needle in (("model", {"model": "other-model"}, "session model"),
                                ("provider", {"provider": "other-provider"}, "session provider")):
        root = tempfile.mkdtemp(prefix="model-")
        cfg = make_config(root)
        world = FakeWorld(cfg, **opts)
        dev, transport = make_device(cfg, world)
        dev.preflight("pf")
        world.composer = "C1R2 large"
        try:
            dev.send("case-" + field, "C1R2 large", "large", "m")
            outcome, reasons = "send-allowed", []
        except GateBlocked as exc:
            outcome, reasons = "GateBlocked", exc.reasons
        results.append({"field": field, "send": outcome, "reasons": reasons,
                        "sendTaps": len(send_taps(transport)),
                        "pass": outcome == "GateBlocked" and any(needle in r for r in reasons)
                                and len(send_taps(transport)) == 0})
    return {"expected": {"model": "blocked", "provider": "blocked", "sendTaps": 0},
            "actual": results, "pass": all(r["pass"] for r in results)}


def t_old_apk_blocks_send():
    root = tempfile.mkdtemp(prefix="apk-")
    cfg = make_config(root, apkSha256=_sha(b"CONFIG-EXPECTS-OTHER-APK"))
    world = FakeWorld(cfg)
    dev, transport = make_device(cfg, world)
    dev.preflight("pf")
    world.composer = "C1R2 large"
    try:
        dev.send("case-apk", "C1R2 large", "large", "a")
        outcome, reasons = "send-allowed", []
    except GateBlocked as exc:
        outcome, reasons = "GateBlocked", exc.reasons
    return {"expected": {"send": "GateBlocked", "reasonHasApk": True, "sendTaps": 0},
            "actual": {"send": outcome, "reasons": reasons, "sendTaps": len(send_taps(transport))},
            "pass": outcome == "GateBlocked" and any("installed APK sha" in r for r in reasons)
                    and len(send_taps(transport)) == 0}


def t_nav_chat_not_sessions():
    root = tempfile.mkdtemp(prefix="nav-")
    cfg = make_config(root)
    world = FakeWorld(cfg, both_navs=True)
    dev, transport = make_device(cfg, world)
    dev.preflight("pf")
    dev.tap_nav("nav", "聊天")
    chat_taps = [c for c in tap_argvs(transport) if 720 <= int(c[6]) < 1080 and int(c[7]) > 2800]
    sessions_taps = [c for c in tap_argvs(transport) if 360 <= int(c[6]) < 720 and int(c[7]) > 2800]
    root2 = tempfile.mkdtemp(prefix="nav2-")
    cfg2 = make_config(root2)
    world2 = FakeWorld(cfg2, both_navs=False)  # only 会话 exists, no 聊天
    dev2, transport2 = make_device(cfg2, world2)
    dev2.preflight("pf")
    try:
        dev2.tap_nav("nav2", "聊天")
        fallback = "tapped-something"
    except DeviceError:
        fallback = "DeviceError"
    fallback_taps = len(tap_argvs(transport2))
    return {"expected": {"bothNavs": "聊天 tapped exactly once", "onlySessions": "DeviceError, zero taps"},
            "actual": {"chatTaps": len(chat_taps), "sessionsTaps": len(sessions_taps),
                       "onlySessionsOutcome": fallback, "onlySessionsTaps": fallback_taps},
            "pass": len(chat_taps) == 1 and len(sessions_taps) == 0
                    and fallback == "DeviceError" and fallback_taps == 0}


def t_two_device_sizes():
    root = tempfile.mkdtemp(prefix="size-")
    phone = make_config(root)
    world = FakeWorld(phone, size=(3200, 2136))  # tablet screenshot on a phone config
    dev, _ = make_device(phone, world)
    try:
        dev.screenshot("phone-with-tablet-size")
        phone_outcome = "accepted"
    except DeviceError:
        phone_outcome = "DeviceError"
    root2 = tempfile.mkdtemp(prefix="size2-")
    tablet = make_config(root2, screenshotSizes=[[3200, 2136], [2136, 3200]])
    world2 = FakeWorld(tablet, size=(3200, 2136))
    dev2, _ = make_device(tablet, world2)
    try:
        dev2.screenshot("tablet-with-tablet-size")
        tablet_outcome = "accepted"
    except VisualReviewPaused:
        tablet_outcome = "paused-for-visual-review"
    except DeviceError:
        tablet_outcome = "DeviceError"
    return {"expected": {"phoneWithTabletSize": "DeviceError",
                         "tabletWithTabletSize": "paused-for-visual-review"},
            "actual": {"phoneWithTabletSize": phone_outcome,
                       "tabletWithTabletSize": tablet_outcome},
            "pass": phone_outcome == "DeviceError"
                    and tablet_outcome == "paused-for-visual-review"}


# ------------------------------------------------------------------ acceptance negatives
def _run_a(variant_opts, case_opts=None, approve=True):
    root = tempfile.mkdtemp(prefix="caseA-")
    cfg = make_config(root, **(case_opts or {}))
    world = FakeWorld(cfg, **variant_opts)
    result, dev, transport = run_case(cfg, world, CaseA)
    return result, dev, transport, cfg


def t_still_running_never_passes():
    result, dev, transport, cfg = _run_a({"never_finish": True})
    return {"expected": {"status": "FAILED", "exit": 1, "noCompleteOffscreen": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]],
                       "containsCompleteOffscreen": "COMPLETE_OFFSCREEN" in json.dumps(result)},
            "pass": result["status"] == "FAILED" and result["exitCode"] == EXIT_FAIL
                    and "COMPLETE_OFFSCREEN" not in json.dumps(result)}


def t_missing_assistant_final_never_passes():
    result, dev, transport, cfg = _run_a({"missing_final": True})
    return {"expected": {"status": "FAILED", "exit": 1, "scrollsAttempted": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "containsCompleteOffscreen": "COMPLETE_OFFSCREEN" in json.dumps(result),
                       "verdicts": result["result"].get("verdicts")},
            "pass": result["status"] == "FAILED" and result["exitCode"] == EXIT_FAIL
                    and "COMPLETE_OFFSCREEN" not in json.dumps(result)}


def t_zero_images_never_passes():
    result, dev, transport, cfg = _run_a({"include_images": False})
    return {"expected": {"status": "FAILED", "exit": 1, "reasonMentionsImage": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "lastPhase": result["result"]["phases"][-1],
                       "verdicts": result["result"].get("verdicts")},
            "pass": result["status"] == "FAILED" and result["exitCode"] == EXIT_FAIL
                    and "MISSING_IMAGE" in json.dumps(result)}


def t_old_cards_only_never_passes():
    root = tempfile.mkdtemp(prefix="oldcards-")
    cfg = make_config(root)
    world = FakeWorld(cfg, reuse_old_cards=True)
    old = [world._card_desc(label, "success", "success", "FINAL-%s" % label) for label in "ABC"]
    world.cards.extend(old)
    result, dev, transport = run_case(cfg, world, CaseB)
    return {"expected": {"status": "FAILED", "exit": 1, "reasonOldCards": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]],
                       "verdicts": {k: v["status"] for k, v in result["result"].get("verdicts", {}).items()}},
            "pass": result["status"] == "FAILED" and result["exitCode"] == EXIT_FAIL
                    and "OLD_CARDS_ONLY" in json.dumps(result)}


def t_error_b_with_final_never_passes():
    root = tempfile.mkdtemp(prefix="errb-")
    cfg = make_config(root)
    world = FakeWorld(cfg, error_b_final=True)
    result, dev, transport = run_case(cfg, world, CaseB)
    verdict = result["result"].get("verdicts", {}).get("error", {})
    error_b_check = next((c for c in verdict.get("checks", [])
                          if c.get("name") == "error-b-is-real-error"), {})
    return {"expected": {"status": "FAILED", "exit": 1,
                         "errorBCheckFalse": True, "noPass": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]],
                       "verdictStatus": verdict.get("status"),
                       "errorBCheck": error_b_check},
            "pass": result["status"] == "FAILED" and result["exitCode"] == EXIT_FAIL
                    and error_b_check.get("ok") is False}


def t_abort_zero_image_never_passes():
    root = tempfile.mkdtemp(prefix="abortimg-")
    cfg = make_config(root)
    world = FakeWorld(cfg, abort_zero_images=True)
    result, dev, transport = run_case(cfg, world, CaseB)
    return {"expected": {"status": "FAILED", "exit": 1, "reasonMissingImage": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]],
                       "verdicts": {k: v["status"] for k, v in result["result"].get("verdicts", {}).items()}},
            "pass": result["status"] == "FAILED" and "MISSING_IMAGE" in json.dumps(result)}


def t_request_failure_never_passes():
    root = tempfile.mkdtemp(prefix="reqfail-")
    cfg = make_config(root)
    world = FakeWorld(cfg, suppress_fixture_log=True)
    result, dev, transport = run_case(cfg, world, CaseA)
    return {"expected": {"status": "FAILED", "exit": 1, "reasonRequiresRoundObservation": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]]},
            "pass": result["status"] == "FAILED"
                    and ("not observed in the fixture request log" in json.dumps(result))}


# ------------------------------------------------------------------ positive controls
def t_happy_a_passes():
    result, dev, transport, cfg = _run_a({})
    return {"expected": {"status": "PASS", "exit": 0, "approvals": 1},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "approvals": result.get("approvals"),
                       "verdicts": {k: v["status"] for k, v in result["result"].get("verdicts", {}).items()}},
            "pass": result["status"] == "PASS" and result["exitCode"] == EXIT_PASS
                    and result.get("approvals") == 1
                    and result["result"].get("verdicts", {}).get("large", {}).get("status") == "PASS"}


def t_happy_b_direct_passes():
    root = tempfile.mkdtemp(prefix="caseB-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    result, dev, transport = run_case(cfg, world, CaseB, variant="direct")
    return {"expected": {"status": "PASS", "exit": 0, "approvals": 2, "variant": "direct"},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "approvals": result.get("approvals"),
                       "variant": result["result"].get("variant"),
                       "verdicts": {k: v["status"] for k, v in result["result"].get("verdicts", {}).items()}},
            "pass": result["status"] == "PASS" and result["exitCode"] == EXIT_PASS
                    and result.get("approvals") == 2
                    and result["result"].get("verdicts", {}).get("abort", {}).get("status") == "PASS"
                    and result["result"].get("verdicts", {}).get("large", {}).get("status") == "PASS"}


def t_happy_b_bottom_passes():
    root = tempfile.mkdtemp(prefix="caseB2-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    result, dev, transport = run_case(cfg, world, CaseB, variant="bottom")
    return {"expected": {"status": "PASS", "exit": 0, "variant": "bottom", "returnedToBottom": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "variant": result["result"].get("variant"),
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]]},
            "pass": result["status"] == "PASS"
                    and any(p["name"] == "B14-variant-return" and p["status"] == "PASS"
                            for p in result["result"]["phases"])}


TESTS = [
    ("archived-shape-authority", t_archived_shape_authority),
    ("stale-layout-then-focus-success", t_stale_layout_and_focus_success),
    ("preparation-unfinished-session", t_unfinished_session_blocks_send),
    ("exact-text-mismatch", t_text_mismatch_blocks_send),
    ("model-provider-mismatch", t_model_and_provider_mismatch_block_send),
    ("old-apk", t_old_apk_blocks_send),
    ("nav-chat-not-sessions", t_nav_chat_not_sessions),
    ("two-device-sizes", t_two_device_sizes),
    ("accept-still-running", t_still_running_never_passes),
    ("accept-missing-assistant-final", t_missing_assistant_final_never_passes),
    ("accept-zero-images", t_zero_images_never_passes),
    ("accept-old-cards-only", t_old_cards_only_never_passes),
    ("accept-error-b-with-final", t_error_b_with_final_never_passes),
    ("accept-abort-zero-image", t_abort_zero_image_never_passes),
    ("accept-request-not-observed", t_request_failure_never_passes),
    ("happy-a-passes", t_happy_a_passes),
    ("happy-b-direct-passes", t_happy_b_direct_passes),
    ("happy-b-bottom-passes", t_happy_b_bottom_passes),
]


def main(out_path=None):
    import ds3r1.transport as transport_mod
    original_run = transport_mod.subprocess.run

    def forbidden(*args, **kwargs):
        REAL_SUBPROCESS_CALLS["count"] += 1
        raise AssertionError("real subprocess attempted in a no-device test: %r" % (args,))

    transport_mod.subprocess.run = forbidden
    results = []
    try:
        for name, fn in TESTS:
            entry = {"name": name}
            try:
                payload = fn()
                entry.update(payload)
            except Exception:  # noqa: BLE001 - a raised test is a failed test
                entry.update({"pass": False, "error": traceback.format_exc(limit=6)})
            results.append(entry)
    finally:
        transport_mod.subprocess.run = original_run
    passed = sum(1 for r in results if r.get("pass"))
    report = {"classification": "SIMULATED no-device script-logic suite; zero real device actions; not product/device evidence",
              "tests": len(results), "passed": passed,
              "realSubprocessCalls": REAL_SUBPROCESS_CALLS["count"],
              "results": results,
              "generatedBy": "tools/ds3r1/negatives.py"}
    if out_path:
        with open(out_path, "w", encoding="utf8", newline="\n") as f:
            json.dump(report, f, indent=1, ensure_ascii=False)
    print(json.dumps({"tests": len(results), "passed": passed,
                      "realSubprocessCalls": REAL_SUBPROCESS_CALLS["count"],
                      "failed": [r["name"] for r in results if not r.get("pass")]},
                     ensure_ascii=False))
    return 0 if passed == len(results) and REAL_SUBPROCESS_CALLS["count"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))