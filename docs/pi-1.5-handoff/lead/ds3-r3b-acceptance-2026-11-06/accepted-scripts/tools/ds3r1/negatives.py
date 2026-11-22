"""Deterministic no-device suite for DS3-R2 (18 original + identity/resume/session groups).

Every test drives the real Device and the real CaseA/CaseB control flow through
ScriptedTransport; ds3r1.transport.subprocess.run is patched to raise, so a test
fails if any real device command is attempted.  FakeWorld is SIMULATED: this
suite is a script-logic gate, not product or device evidence.

Expected outcomes come from the original fixture semantics, the DS3-R2 task
contract (run identity, resume re-verification, current session/branch binding,
exact mCurrentFocus) or from the archived shapes; they are never copied from the
current output.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import traceback

from . import expectations
from .cases import (CaseA, CaseB, EXIT_BLOCKED, EXIT_FAIL, EXIT_PASS, EXIT_PAUSED,
                    STATUS_BLOCKED, STATUS_FAILED, STATUS_PAUSED, STATUS_PASS)
from .device import (Device, DeviceError, GateBlocked, LatchFailed, SessionBindingError,
                     SessionProbeError, VisualReviewPaused)
from .fakeworld import FakeWorld
from .identity import RunIdentityError
from .session_probe import SessionProbe
from .transport import RunResult, ScriptedTransport

REAL_SUBPROCESS_CALLS = {"count": 0}
TRANSPORT_KIND = "scripted-test"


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
    dev = Device(cfg, transport=transport, transport_kind=TRANSPORT_KIND)
    world.cfg = cfg
    return dev, transport


def tap_argvs(transport):
    return [c for c in transport.calls if len(c) > 4 and c[3:5] == ["shell", "input"] and c[5] == "tap"]


def input_commands(transport):
    out = []
    for call in transport.calls:
        joined = " ".join(call)
        if "shell input " in joined or ("shell" in call and "input" in call):
            out.append(call)
        elif "am force-stop" in joined or "am start" in joined:
            out.append(call)
    return out


def all_send_taps(transport):
    return [c for c in tap_argvs(transport)
            if 1150 < int(c[6]) < 1400 and 2400 < int(c[7]) < 2700]


def send_taps(transport):
    """Model sends only; local /probe-state taps remain in all_send_taps/calls."""
    out, local = [], False
    for call in transport.calls:
        if len(call) > 5 and call[3:6] == ["shell", "input", "text"]:
            local = str(call[6]).startswith("/probe-state%s")
        if (len(call) > 7 and call[3:6] == ["shell", "input", "tap"]
                and 1150 < int(call[6]) < 1400 and 2400 < int(call[7]) < 2700):
            if not local:
                out.append(call)
            local = False
    return out


def cli_calls(transport):
    return [c for c in transport.calls if str(c[0]).endswith("android.exe")]


def _run(cfg, world, case_cls, tag, variant=None, resume=False, visual_approval=None,
         max_approvals=6):
    dev, transport = make_device(cfg, world)
    kwargs = {"tag": tag, "resume": resume, "transport_kind": TRANSPORT_KIND}
    if variant is not None:
        kwargs["variant"] = variant
    try:
        case = case_cls(cfg, dev, **kwargs)
    except RunIdentityError as exc:
        return ({"status": STATUS_BLOCKED, "exitCode": EXIT_BLOCKED, "reasons": exc.reasons,
                 "errorClass": "RunIdentityError"}, dev, transport, None)
    result = case.execute(visual_approval=visual_approval)
    approvals = 1 if visual_approval else 0
    while result.get("status") == STATUS_PAUSED and approvals < max_approvals:
        result = case.execute(visual_approval=result["pendingVisual"]["sha256"])
        approvals += 1
    result = dict(result)
    result["approvals"] = approvals
    return result, dev, transport, case


def run_case(cfg, world, case_cls, tag="TEST", variant=None, max_approvals=6):
    return _run(cfg, world, case_cls, tag, variant=variant, max_approvals=max_approvals)


def run_to_pause(cfg, world, case_cls, tag, variant=None):
    dev, transport = make_device(cfg, world)
    kwargs = {"tag": tag, "transport_kind": TRANSPORT_KIND}
    if variant is not None:
        kwargs["variant"] = variant
    case = case_cls(cfg, dev, **kwargs)
    result = case.execute()
    return result, dev, transport, case


def resume_from_pause(cfg, world, case_cls, tag, visual_approval, variant=None,
                      max_approvals=6):
    return _run(cfg, world, case_cls, tag, variant=variant, resume=True,
                visual_approval=visual_approval, max_approvals=max_approvals)


def _make_branch_session(active_provider, active_model, stale_provider, stale_model,
                         prompt_prefix="C1R2"):
    """File-order last model_change is on a dead branch; active chain model differs."""
    rows = [{"type": "session", "version": 3, "id": "sess-branch",
             "timestamp": "2026-11-05T04:46:59.161Z", "cwd": "/data/data/x/files"}]
    rows.append({"type": "model_change", "id": "m1", "parentId": None,
                 "timestamp": "2026-11-05T04:46:59.614Z",
                 "provider": active_provider, "modelId": active_model})
    rows.append({"type": "message", "id": "u1", "parentId": "m1",
                 "timestamp": "2026-11-05T04:48:24.009Z",
                 "message": {"role": "user", "timestamp": 1793854104001,
                             "content": [{"type": "text", "text": prompt_prefix + " one"}]}})
    rows.append({"type": "message", "id": "a1", "parentId": "u1",
                 "timestamp": "2026-11-05T04:48:24.209Z",
                 "message": {"role": "assistant", "timestamp": 1793854104209,
                             "content": [{"type": "text", "text": "C1 prefix one"}]}})
    rows.append({"type": "model_change", "id": "m2", "parentId": "m1",
                 "timestamp": "2026-11-05T04:49:00.000Z",
                 "provider": stale_provider, "modelId": stale_model})
    rows.append({"type": "message", "id": "u2", "parentId": "m2",
                 "timestamp": "2026-11-05T04:49:01.000Z",
                 "message": {"role": "user", "timestamp": 1793854141000,
                             "content": [{"type": "text", "text": prompt_prefix + " dead-branch"}]}})
    rows.append({"type": "message", "id": "u3", "parentId": "a1",
                 "timestamp": "2026-11-05T04:50:00.000Z",
                 "message": {"role": "user", "timestamp": 1793854200000,
                             "content": [{"type": "text", "text": prompt_prefix + " active"}]}})
    return ("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n").encode("utf8")


def _stub_probe(package, raw_by_path):
    """SessionProbe with a fake run_adb built only from a path->bytes mapping."""
    def run_adb(name, tail, timeout=60):
        joined = " ".join(str(x) for x in tail)
        if name == "session-cat":
            path = tail[-1]
            if path in raw_by_path:
                return RunResult(tail, 0, raw_by_path[path])
            return RunResult(tail, 1, b"", b"missing")
        if name == "session-list":
            paths = sorted(raw_by_path)
            return RunResult(tail, 0, ("\n".join(paths) + ("\n" if paths else "")).encode())
        if name == "session-hashes":
            lines = sorted("%s  %s" % (_sha(raw), path) for path, raw in raw_by_path.items())
            return RunResult(tail, 0, ("\n".join(lines) + ("\n" if lines else "")).encode())
        return RunResult(tail, 1, b"", b"unsupported %s" % name)
    return SessionProbe(run_adb, package)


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

    def attempt(label, opts, needle):
        root = tempfile.mkdtemp(prefix="model-")
        cfg = make_config(root)
        world = FakeWorld(cfg, **opts)
        dev, transport = make_device(cfg, world)
        dev.preflight("pf")
        world.composer = "C1R2 large"
        try:
            send = dev.send("case-" + label, "C1R2 large", "large", "m")
            outcome, reasons = "send-allowed", []
            binding = send.get("session")
        except GateBlocked as exc:
            outcome, reasons, binding = "GateBlocked", exc.reasons, None
        except SessionBindingError as exc:
            outcome, reasons, binding = "SessionBindingError", [str(exc)], None
        results.append({"case": label, "send": outcome, "reasons": reasons,
                        "sendTaps": len(send_taps(transport)),
                        "binding": None if binding is None else binding.get("provider"),
                        "blockedBeforeTap": outcome in ("GateBlocked",)
                                               and len(send_taps(transport)) == 0,
                        "needle": needle,
                        "needleSeen": any(needle in r for r in reasons)})

    attempt("provider-visible-mismatch", {"provider": "probe-other-provider"}, "visible provider chip")
    attempt("model-wide-chip-mismatch", {"model": "other-model", "chip_wide": True}, "visible provider chip")
    attempt("model-narrow-only", {"model": "other-model"}, "App current model/provider")
    expect = {
        "providerVisibleBlocked": True,
        "modelWideChipBlocked": True,
        "modelNarrowNotVisibleBlocksBeforeModelSend": True,
    }
    actual = {
        "providerVisibleBlocked": results[0]["blockedBeforeTap"] and results[0]["needleSeen"],
        "modelWideChipBlocked": results[1]["blockedBeforeTap"] and results[1]["needleSeen"],
        "modelNarrowNotVisibleBlocksBeforeModelSend": results[2]["blockedBeforeTap"] and results[2]["needleSeen"],
    }
    return {"expected": expect, "actual": {"checks": actual, "attempts": results},
            "pass": all(actual.values())}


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
    world2 = FakeWorld(cfg2, both_navs=False)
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
    run_binding = {"identitySha256": "x", "caseType": "case-a", "variant": None, "tag": "t",
                   "phaseIndex": 0, "deviceSerial": "s", "package": "p", "transport": TRANSPORT_KIND}
    root = tempfile.mkdtemp(prefix="size-")
    phone = make_config(root)
    world = FakeWorld(phone, size=(3200, 2136))
    dev, _ = make_device(phone, world)
    try:
        dev.screenshot("phone-with-tablet-size", run_binding)
        phone_outcome = "accepted"
    except DeviceError:
        phone_outcome = "DeviceError"
    root2 = tempfile.mkdtemp(prefix="size2-")
    tablet = make_config(root2, screenshotSizes=[[3200, 2136], [2136, 3200]])
    world2 = FakeWorld(tablet, size=(3200, 2136))
    dev2, _ = make_device(tablet, world2)
    try:
        dev2.screenshot("tablet-with-tablet-size", run_binding)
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
def _run_a(variant_opts, case_opts=None, tag="ACC-A"):
    root = tempfile.mkdtemp(prefix="caseA-")
    cfg = make_config(root, **(case_opts or {}))
    world = FakeWorld(cfg, **variant_opts)
    result, dev, transport, case = run_case(cfg, world, CaseA, tag=tag)
    return result, dev, transport, cfg, case


def t_still_running_never_passes():
    result, dev, transport, cfg, case = _run_a({"never_finish": True})
    return {"expected": {"status": "FAILED", "exit": 1, "noCompleteOffscreen": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]],
                       "containsCompleteOffscreen": "COMPLETE_OFFSCREEN" in json.dumps(result)},
            "pass": result["status"] == "FAILED" and result["exitCode"] == EXIT_FAIL
                    and "COMPLETE_OFFSCREEN" not in json.dumps(result)}


def t_missing_assistant_final_never_passes():
    result, dev, transport, cfg, case = _run_a({"missing_final": True})
    return {"expected": {"status": "FAILED", "exit": 1, "scrollsAttempted": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "containsCompleteOffscreen": "COMPLETE_OFFSCREEN" in json.dumps(result),
                       "verdicts": result["result"].get("verdicts")},
            "pass": result["status"] == "FAILED" and result["exitCode"] == EXIT_FAIL
                    and "COMPLETE_OFFSCREEN" not in json.dumps(result)}


def t_zero_images_never_passes():
    result, dev, transport, cfg, case = _run_a({"include_images": False})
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
    result, dev, transport, case = run_case(cfg, world, CaseB, tag="ACC-OLDCARDS")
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
    result, dev, transport, case = run_case(cfg, world, CaseB, tag="ACC-ERRB")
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
    result, dev, transport, case = run_case(cfg, world, CaseB, tag="ACC-ABORTIMG")
    return {"expected": {"status": "FAILED", "exit": 1, "reasonMissingImage": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]],
                       "verdicts": {k: v["status"] for k, v in result["result"].get("verdicts", {}).items()}},
            "pass": result["status"] == "FAILED" and "MISSING_IMAGE" in json.dumps(result)}


def t_request_failure_never_passes():
    root = tempfile.mkdtemp(prefix="reqfail-")
    cfg = make_config(root)
    world = FakeWorld(cfg, suppress_fixture_log=True)
    result, dev, transport, case = run_case(cfg, world, CaseA, tag="ACC-REQFAIL")
    return {"expected": {"status": "FAILED", "exit": 1, "reasonRequiresRoundObservation": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]]},
            "pass": result["status"] == "FAILED"
                    and ("not observed in the fixture request log" in json.dumps(result))}


# ------------------------------------------------------------------ positive controls
def t_happy_a_passes():
    result, dev, transport, cfg, case = _run_a({}, tag="HAPPY-A")
    record = case.run_state["sends"]["large"]
    binding = record.get("session") or {}
    raw = case.device.session.read(binding["path"])
    snap_after = {binding["path"]: {"sha256": _sha(raw), "bytes": len(raw)}}
    bind_round = case._bind("check", "large")
    return {"expected": {"status": "PASS", "exit": 0, "approvals": 1,
                         "sessionBound": True, "oneSend": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "approvals": result.get("approvals"),
                       "boundPath": binding.get("path"),
                       "sessionFiles": sorted(snap_after),
                       "userEntryId": binding.get("userEntryId"),
                       "roundToolIds": [t.get("id") for t in (bind_round or {}).get("toolCalls", [])],
                       "userCount": binding.get("userCount"),
                       "sendTaps": len(send_taps(transport)),
                       "verdicts": {k: v["status"] for k, v in result["result"].get("verdicts", {}).items()}},
            "pass": result["status"] == "PASS" and result["exitCode"] == EXIT_PASS
                    and result.get("approvals") == 1
                    and bool(binding.get("path")) and binding.get("userCount") == 1
                    and binding.get("path") in snap_after
                    and len(binding.get("userEntryId") or "") > 0
                    and len([t for t in (bind_round or {}).get("toolCalls", [])]) == 3
                    and len(send_taps(transport)) == 1
                    and result["result"].get("verdicts", {}).get("large", {}).get("status") == "PASS"}


def t_happy_b_direct_passes():
    root = tempfile.mkdtemp(prefix="caseB-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    result, dev, transport, case = run_case(cfg, world, CaseB, tag="HAPPY-B1", variant="direct")
    return {"expected": {"status": "PASS", "exit": 0, "approvals": 2, "variant": "direct"},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "approvals": result.get("approvals"),
                       "variant": result["result"].get("variant"),
                       "sendTaps": len(send_taps(transport)),
                       "verdicts": {k: v["status"] for k, v in result["result"].get("verdicts", {}).items()}},
            "pass": result["status"] == "PASS" and result["exitCode"] == EXIT_PASS
                    and result.get("approvals") == 2
                    and result["result"].get("verdicts", {}).get("abort", {}).get("status") == "PASS"
                    and result["result"].get("verdicts", {}).get("large", {}).get("status") == "PASS"}


def t_happy_b_bottom_passes():
    root = tempfile.mkdtemp(prefix="caseB2-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    result, dev, transport, case = run_case(cfg, world, CaseB, tag="HAPPY-B2", variant="bottom")
    return {"expected": {"status": "PASS", "exit": 0, "variant": "bottom", "returnedToBottom": True},
            "actual": {"status": result["status"], "exit": result["exitCode"],
                       "variant": result["result"].get("variant"),
                       "approvals": result.get("approvals"),
                       "phases": [(p["name"], p["status"]) for p in result["result"]["phases"]]},
            "pass": result["status"] == "PASS"
                    and any(p["name"] == "B14-variant-return" and p["status"] == "PASS"
                            for p in result["result"]["phases"])}


# ================================================================== group A: run identity / state reuse
def _blocked(result):
    return result.get("status") == STATUS_BLOCKED and result.get("exitCode") == EXIT_BLOCKED


def t_state_completed_cross_identity_blocked():
    root = tempfile.mkdtemp(prefix="state-reuse-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    first, dev1, tr1, case1 = run_case(cfg, world, CaseA, tag="LEGITIMATE-FIRST-CASE")
    changed = dict(cfg)
    changed.update(deviceSerial="DIFFERENT-SERIAL",
                   apkSha256=_sha(b"DIFFERENT-APK"),
                   evidenceRoot=os.path.join(root, "evidence2"),
                   gateStateRoot=cfg["gateStateRoot"])
    world2 = FakeWorld(changed)
    second, dev2, tr2, case2 = run_case(changed, world2, CaseA, tag="NEW-CASE-NEW-DEVICE")
    saved = dev2.state.load_run_state() or {}
    return {"expected": {"first": "PASS", "second": "BLOCKED", "secondTransportCalls": 0,
                         "secondSends": 0, "savedTagUnchanged": True},
            "actual": {"first": first.get("status"), "second": second.get("status"),
                       "secondExit": second.get("exitCode"),
                       "secondReason": (second.get("reasons") or [])[:2],
                       "secondTransportCalls": len(tr2.calls),
                       "secondSends": len(world2.sends),
                       "savedTag": saved.get("tag")},
            "pass": first.get("status") == STATUS_PASS and _blocked(second)
                    and len(tr2.calls) == 0 and len(world2.sends) == 0
                    and saved.get("tag") == "LEGITIMATE-FIRST-CASE"}


def t_state_case_variant_swap_blocked():
    root = tempfile.mkdtemp(prefix="state-swap-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    a = run_case(cfg, world, CaseA, tag="SWAP-RUN")[0]
    b_attempt, dev_b, tr_b, _case_b = run_case(cfg, FakeWorld(cfg), CaseB, tag="SWAP-RUN")
    root2 = tempfile.mkdtemp(prefix="state-swap2-")
    cfg2 = make_config(root2)
    world2 = FakeWorld(cfg2)
    b = run_case(cfg2, world2, CaseB, tag="SWAP-B", variant="direct")[0]
    same_tag_bottom, dev_bb, tr_bb, _ = run_case(cfg2, FakeWorld(cfg2), CaseB,
                                                tag="SWAP-B", variant="bottom")
    tag_a, dev_a, tr_a, _ = run_case(cfg2, FakeWorld(cfg2), CaseA, tag="SWAP-B")
    return {"expected": {"completedA": "PASS", "caseSwapBlocked": True,
                         "variantSwapBlocked": True, "caseASwapBlocked": True,
                         "zeroCalls": True},
            "actual": {"completedA": a.get("status"),
                       "caseSwap": b_attempt.get("status"),
                       "caseSwapCalls": len(tr_b.calls),
                       "completedB": b.get("status"),
                       "variantSwap": same_tag_bottom.get("status"),
                       "variantSwapCalls": len(tr_bb.calls),
                       "caseASwap": tag_a.get("status"),
                       "caseASwapCalls": len(tr_a.calls)},
            "pass": a.get("status") == STATUS_PASS and b.get("status") == STATUS_PASS
                    and _blocked(b_attempt) and len(tr_b.calls) == 0
                    and _blocked(same_tag_bottom) and len(tr_bb.calls) == 0
                    and _blocked(tag_a) and len(tr_a.calls) == 0}


def t_state_config_fixture_change_blocked():
    root = tempfile.mkdtemp(prefix="state-cfg-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    first, dev1, tr1, case1 = run_case(cfg, world, CaseA, tag="CFG-RUN")
    changed = dict(cfg)
    changed["fakeProvider"] = "probe-other-provider"
    changed["evidenceRoot"] = os.path.join(root, "evidence2")
    second, dev2, tr2, _ = run_case(changed, FakeWorld(changed), CaseA, tag="CFG-RUN")
    root2 = tempfile.mkdtemp(prefix="state-fixture-")
    cfg2 = make_config(root2)
    seed = b'{"mode":"seed","serial":1}\n'
    open(cfg2["fixtureRequestLog"], "wb").write(seed)
    world2 = FakeWorld(cfg2)
    paused, dev3, tr3, case3 = run_to_pause(cfg2, world2, CaseA, "FIXTURE-RUN")
    sha = paused["pendingVisual"]["sha256"]
    data = open(cfg2["fixtureRequestLog"], "rb").read()
    open(cfg2["fixtureRequestLog"], "wb").write(b"PREPENDED" + data)
    resumed, dev4, tr4, case4 = resume_from_pause(cfg2, FakeWorld(cfg2), CaseA, "FIXTURE-RUN", sha)
    return {"expected": {"completed": "PASS", "configChangeBlocked": True,
                         "fixturePrefixChangeBlocked": True, "zeroCalls": True},
            "actual": {"completed": first.get("status"),
                       "configChange": second.get("status"), "configChangeCalls": len(tr2.calls),
                       "fixtureResume": resumed.get("status"),
                       "fixtureResumeExit": resumed.get("exitCode"),
                       "fixtureResumeReasons": (resumed.get("reasons") or [])[:2],
                       "fixtureResumeCalls": len(tr4.calls)},
            "pass": first.get("status") == STATUS_PASS and _blocked(second)
                    and len(tr2.calls) == 0 and _blocked(resumed)
                    and len(tr4.calls) == 0}


def t_state_terminal_failed_reuse_blocked():
    root = tempfile.mkdtemp(prefix="state-fail-")
    cfg = make_config(root)
    world = FakeWorld(cfg, missing_final=True)
    failed, dev1, tr1, case1 = run_case(cfg, world, CaseA, tag="FAILED-RUN")
    same_tag, dev2, tr2, _ = run_case(cfg, FakeWorld(cfg), CaseA, tag="FAILED-RUN")
    new_tag, dev3, tr3, _ = run_case(cfg, FakeWorld(cfg), CaseA, tag="NEW-TAG-AFTER-FAIL")
    saved = dev3.state.load_run_state() or {}
    return {"expected": {"failedStatus": "FAILED", "sameTagBlocked": True,
                         "newTagBlocked": True, "zeroCalls": True,
                         "savedStatusUnchanged": "FAILED"},
            "actual": {"failedStatus": failed.get("status"),
                       "sameTag": same_tag.get("status"), "sameTagCalls": len(tr2.calls),
                       "newTag": new_tag.get("status"), "newTagCalls": len(tr3.calls),
                       "savedStatus": saved.get("finalStatus")},
            "pass": failed.get("status") == STATUS_FAILED
                    and _blocked(same_tag) and len(tr2.calls) == 0
                    and _blocked(new_tag) and len(tr3.calls) == 0
                    and saved.get("finalStatus") == STATUS_FAILED}


def t_state_unfinished_new_run_blocked():
    root = tempfile.mkdtemp(prefix="state-unfinished-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "PAUSED-RUN")
    fresh, dev2, tr2, _ = run_case(cfg, FakeWorld(cfg), CaseA, tag="PAUSED-RUN")
    saved = dev2.state.load_run_state() or {}
    return {"expected": {"paused": "PAUSED_FOR_VISUAL_REVIEW", "freshSameIdentityBlocked": True,
                         "zeroCalls": True, "noAutoResume": True},
            "actual": {"paused": paused.get("status"),
                       "fresh": fresh.get("status"), "freshExit": fresh.get("exitCode"),
                       "freshCalls": len(tr2.calls),
                       "savedPending": bool(saved.get("pendingVisual"))},
            "pass": paused.get("status") == STATUS_PAUSED and _blocked(fresh)
                    and len(tr2.calls) == 0 and bool(saved.get("pendingVisual"))}


def t_resume_no_state_blocked():
    root = tempfile.mkdtemp(prefix="resume-none-")
    cfg = make_config(root)
    result, dev, transport, case = _run(cfg, FakeWorld(cfg), CaseA, "NO-STATE",
                                        resume=True, visual_approval="0" * 64)
    return {"expected": {"status": "BLOCKED", "exit": 4, "transportCalls": 0},
            "actual": {"status": result.get("status"), "exit": result.get("exitCode"),
                       "errorClass": result.get("errorClass"),
                       "transportCalls": len(transport.calls)},
            "pass": _blocked(result) and len(transport.calls) == 0
                    and result.get("errorClass") == "RunIdentityError"}


# ================================================================== group B: resume re-verification
def t_resume_same_run_positive():
    root = tempfile.mkdtemp(prefix="resume-ok-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "RESUME-OK")
    sha = paused["pendingVisual"]["sha256"]
    resumed, dev2, tr2, case2 = resume_from_pause(cfg, world, CaseA, "RESUME-OK", sha)
    total_send_taps = len(send_taps(tr1)) + len(send_taps(tr2))
    return {"expected": {"paused": "PAUSED_FOR_VISUAL_REVIEW", "resumed": "PASS",
                         "approvals": 1, "totalSendTaps": 1, "worldSends": 1},
            "actual": {"paused": paused.get("status"),
                       "resumed": resumed.get("status"), "exit": resumed.get("exitCode"),
                       "approvals": resumed.get("approvals"),
                       "resumeTransportCalls": len(tr2.calls),
                       "totalSendTaps": total_send_taps,
                       "worldSends": len(world.sends),
                       "evidenceClass": (resumed.get("result") or {}).get("evidenceClass"),
                       "verdicts": {k: v["status"] for k, v in (resumed.get("result") or {}).get("verdicts", {}).items()}},
            "pass": paused.get("status") == STATUS_PAUSED and resumed.get("status") == STATUS_PASS
                    and resumed.get("exitCode") == EXIT_PASS and resumed.get("approvals") == 1
                    and total_send_taps == 1 and len(world.sends) == 1
                    and (resumed.get("result") or {}).get("evidenceClass") == "SIMULATED"}


def t_resume_identity_diff_blocked():
    root = tempfile.mkdtemp(prefix="resume-diff-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "RESUME-DIFF")
    sha = paused["pendingVisual"]["sha256"]
    attempts = []
    for label, over, tag in (
            ("serial", {"deviceSerial": "DIFFERENT-SERIAL"}, "RESUME-DIFF"),
            ("apk", {"apkSha256": _sha(b"DIFFERENT-APK")}, "RESUME-DIFF"),
            ("tag", {}, "OTHER-TAG"),
            ("model", {"fakeModel": "other-model"}, "RESUME-DIFF"),
            ("provider", {"fakeProvider": "probe-other-provider"}, "RESUME-DIFF")):
        changed = dict(cfg)
        changed.update(over)
        changed["evidenceRoot"] = os.path.join(root, "evidence-" + label)
        result, dev, transport, case = resume_from_pause(changed, FakeWorld(changed), CaseA,
                                                         tag, sha)
        attempts.append({"case": label, "status": result.get("status"),
                         "errorClass": result.get("errorClass"),
                         "transportCalls": len(transport.calls)})
    return {"expected": {"allBlocked": True, "zeroCalls": True},
            "actual": attempts,
            "pass": all(a["status"] == STATUS_BLOCKED and a["transportCalls"] == 0
                        and a["errorClass"] == "RunIdentityError" for a in attempts)}


def t_resume_apk_replaced_blocked():
    root = tempfile.mkdtemp(prefix="resume-apk-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "RESUME-APK")
    sha = paused["pendingVisual"]["sha256"]
    cached = dev1.state.load_apk() or {}
    world.apk_content = b"DIFFERENT-INSTALLED-APK-AFTER-PAUSE"
    resumed, dev2, tr2, case2 = resume_from_pause(cfg, world, CaseA, "RESUME-APK", sha)
    inputs = input_commands(tr2)
    return {"expected": {"paused": "PAUSED_FOR_VISUAL_REVIEW", "resumed": "BLOCKED",
                         "reasonMentionsApk": True, "zeroAppInput": True},
            "actual": {"paused": paused.get("status"),
                       "resumed": resumed.get("status"), "exit": resumed.get("exitCode"),
                       "reason": (resumed.get("result", {}).get("phases") or [{}])[-1].get("error"),
                       "phase": (resumed.get("result", {}).get("phases") or [{}])[-1].get("name"),
                       "cachedApkSha256": cached.get("sha256"),
                       "expectedApkSha256": cfg["apkSha256"],
                       "appInputCommandsAfterPause": len(inputs)},
            "pass": paused.get("status") == STATUS_PAUSED and _blocked(resumed)
                    and "installed APK" in json.dumps(resumed)
                    and len(inputs) == 0}


def t_resume_apk_cache_not_trusted():
    root = tempfile.mkdtemp(prefix="resume-cache-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "RESUME-CACHE")
    sha = paused["pendingVisual"]["sha256"]
    cache_path = os.path.join(cfg["gateStateRoot"], "installed-apk.json")
    json.dump({"devicePath": "/data/app/x/base.apk", "sha256": cfg["apkSha256"],
               "expectedSha256": cfg["apkSha256"], "match": True, "package": cfg["package"],
               "serial": cfg["deviceSerial"]}, open(cache_path, "w", encoding="utf8"))
    cache_before_resume = json.load(open(cache_path, encoding="utf8")).get("sha256")
    world.apk_content = b"APK-CHANGED-BUT-CACHE-CLAIMS-EXPECTED"
    resumed, dev2, tr2, case2 = resume_from_pause(cfg, world, CaseA, "RESUME-CACHE", sha)
    inputs = input_commands(tr2)
    return {"expected": {"cacheRecordClaimsExpected": True, "resumed": "BLOCKED",
                         "cacheNotTrusted": True, "zeroAppInput": True},
            "actual": {"cacheRecordShaBeforeResume": cache_before_resume,
                       "cacheRecordShaAfterResume": json.load(open(cache_path, encoding="utf8")).get("sha256"),
                       "actualPulledApkSha256": _sha(b"APK-CHANGED-BUT-CACHE-CLAIMS-EXPECTED"),
                       "resumed": resumed.get("status"), "exit": resumed.get("exitCode"),
                       "appInputCommandsAfterPause": len(inputs)},
            "pass": _blocked(resumed) and len(inputs) == 0
                    and cache_before_resume == cfg["apkSha256"]
                    and json.load(open(cache_path, encoding="utf8")).get("sha256")
                    == _sha(b"APK-CHANGED-BUT-CACHE-CLAIMS-EXPECTED")}


def t_resume_foreground_package_blocked():
    root = tempfile.mkdtemp(prefix="resume-fg-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "RESUME-FG")
    sha = paused["pendingVisual"]["sha256"]
    attempts = []
    for variant in ("prefix-other", "suffix-other", "lockscreen"):
        world.focus_variant = variant
        resumed, dev, transport, case = resume_from_pause(cfg, world, CaseA, "RESUME-FG", sha,
                                                          max_approvals=1)
        attempts.append({"variant": variant, "status": resumed.get("status"),
                         "exit": resumed.get("exitCode"),
                         "appInputs": len(input_commands(transport)),
                         "reason": json.dumps((resumed.get("result") or {}).get("phases", [])[-1:])[:200]})
    return {"expected": {"allBlocked": True, "zeroAppInput": True},
            "actual": attempts,
            "pass": all(a["status"] == STATUS_BLOCKED and a["appInputs"] == 0 for a in attempts)}


def t_visual_approval_tampered_blocked():
    root = tempfile.mkdtemp(prefix="visual-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "VISUAL-RUN")
    pending = paused["pendingVisual"]
    sha = pending["sha256"]
    png_path = pending["path"]
    original = open(png_path, "rb").read()
    pending_path = os.path.join(cfg["gateStateRoot"], "pending-visual.json")
    original_pending = json.load(open(pending_path, encoding="utf8"))
    attempts = []

    def attempt(label, mutate=None, sha_arg=sha):
        if mutate:
            mutate()
        before = len(tr1.calls)
        result = case1.execute(visual_approval=sha_arg)
        attempts.append({"case": label, "status": result.get("status"),
                         "exit": result.get("exitCode"),
                         "transportCalls": len(tr1.calls) - before})
        json.dump(original_pending, open(pending_path, "w", encoding="utf8"))

    attempt("png-bytes-replaced",
            lambda: open(png_path, "wb").write(b"PNG-REPLACED-NOT-THE-APPROVED-IMAGE"))
    open(png_path, "wb").write(original)
    attempt("wrong-approval-sha", sha_arg="0" * 64)
    stale = dict(original_pending)
    stale["runBinding"] = dict(original_pending["runBinding"])
    stale["runBinding"]["phaseIndex"] = int(stale["runBinding"]["phaseIndex"]) + 1
    attempt("wrong-phase", lambda: json.dump(stale, open(pending_path, "w", encoding="utf8")))
    other = dict(original_pending)
    other["runBinding"] = dict(original_pending["runBinding"])
    other["runBinding"]["identitySha256"] = "0" * 64
    attempt("other-run-identity",
            lambda: json.dump(other, open(pending_path, "w", encoding="utf8")))
    return {"expected": {"allBlocked": True, "zeroTransportCalls": True},
            "actual": attempts,
            "pass": all(a["status"] == STATUS_BLOCKED and a["transportCalls"] == 0
                        for a in attempts)}


# ================================================================== group C: current session / branch
def t_session_visible_provider_mismatch_blocked():
    root = tempfile.mkdtemp(prefix="sess-chip-")
    cfg = make_config(root)
    world = FakeWorld(cfg, chip_provider="probe-other-provider")
    result, dev, transport, case = run_case(cfg, world, CaseA, tag="SESS-CHIP")
    return {"expected": {"status": "BLOCKED", "sendTaps": 0, "worldSends": 0},
            "actual": {"status": result.get("status"), "exit": result.get("exitCode"),
                       "reasons": json.dumps(result.get("result", {}).get("phases", [])[-1:])[:400],
                       "sendTaps": len(send_taps(transport)), "worldSends": len(world.sends)},
            "pass": _blocked(result) and len(send_taps(transport)) == 0 and len(world.sends) == 0}


def t_session_newest_decoy_not_used():
    root = tempfile.mkdtemp(prefix="sess-decoy-")
    cfg = make_config(root)
    decoy_path = ("files/pihome/sessions/--data-data-com.pipocket.pipoc.debug-files--/"
                  "9999-12-31T23-59-59-999Z_decoy.jsonl")
    decoy_raw = _make_branch_session("probe-other-provider", "other-model",
                                     "probe-c1-r2", "c1-r2")
    world = FakeWorld(cfg, other_sessions={decoy_path: decoy_raw.decode("utf8")})
    result, dev, transport, case = run_case(cfg, world, CaseA, tag="SESS-DECOY")
    binding = (case.run_state.get("sends", {}).get("large") or {}).get("session") or {}
    session_files = sorted(world.session_files())
    return {"expected": {"status": "PASS", "boundIsChangedFile": True,
                         "decoyNotBound": True, "decoyUntouched": True},
            "actual": {"status": result.get("status"), "exit": result.get("exitCode"),
                       "boundPath": binding.get("path"),
                       "currentSessionPath": world.session_path,
                       "decoyPath": decoy_path,
                       "sessionFiles": session_files,
                       "decoyStillPresent": decoy_path in (world.session_files() or {}),
                       "boundProvider": binding.get("provider"),
                       "boundModel": binding.get("modelId")},
            "pass": result.get("status") == STATUS_PASS
                    and binding.get("path") == world.session_path
                    and binding.get("path") != decoy_path
                    and binding.get("provider") == cfg["fakeProvider"]
                    and binding.get("modelId") == cfg["fakeModel"]
                    and decoy_path in session_files}


def t_unrelated_session_write_never_read():
    root = tempfile.mkdtemp(prefix="sess-concurrent-")
    cfg = make_config(root)
    other = "files/pihome/sessions/other/private.jsonl"
    world = FakeWorld(cfg, concurrent_session_on_send=(other, b"PRIVATE-UNRELATED-SESSION\n"))
    result, dev, transport, case = run_case(cfg, world, CaseA, tag="SESS-CONCURRENT")
    binding = case.run_state.get("sends", {}).get("large", {}).get("session", {})
    enumerations = [c for c in transport.calls if any("find files/pihome/sessions" in str(p) for p in c)]
    reads = [c for c in transport.calls if other in c]
    return {"expected": {"status": "PASS", "unrelatedReads": 0, "enumerations": 0,
                         "boundCurrentSessionOnly": True},
            "actual": {"status": result.get("status"), "unrelatedReads": len(reads),
                       "enumerations": len(enumerations), "boundPath": binding.get("path"),
                       "modelSends": len(world.sends), "localProbes": len(world.local_probes)},
            "pass": result.get("status") == STATUS_PASS and not reads and not enumerations
                    and binding.get("path") == world.session_path and len(world.sends) == 1}


def t_session_branch_model_change():
    probe = _stub_probe("com.pipocket.pipoc.debug", {})
    active = _make_branch_session("probe-c1-r2", "c1-r2",
                                  "probe-other-provider", "other-model")
    state = probe.parse(active)
    file_order_last = None
    for line in active.decode("utf8").splitlines():
        row = json.loads(line)
        if row.get("type") == "model_change":
            file_order_last = (row.get("provider"), row.get("modelId"))
    # negative: active branch provider is the other provider -> send gate must block
    root = tempfile.mkdtemp(prefix="sess-branch-")
    cfg = make_config(root)
    bad_raw = _make_branch_session("probe-other-provider", "other-model",
                                   "probe-c1-r2", "c1-r2")
    bad_state = probe.parse(bad_raw)
    bad_path = ("files/pihome/sessions/--data-data-com.pipocket.pipoc.debug-files--/"
                "9999-12-31T23-59-59-999Z_branch.jsonl")
    world = FakeWorld(cfg, other_sessions={bad_path: bad_raw.decode("utf8")})
    dev, transport = make_device(cfg, world)
    dev.preflight("pf")
    world.composer = "C1R2 large"
    binding = {"path": bad_path, "sha256": _sha(bad_raw), "bytes": len(bad_raw),
               "userCount": len(bad_state["users"]),
               "userEntryId": bad_state["users"][-1]["entryId"],
               "provider": bad_state["provider"], "modelId": bad_state["modelId"]}
    try:
        dev.send("case-branch", "C1R2 large", "large", "branch", bound_session=binding)
        blocked = False
        reasons = []
    except GateBlocked as exc:
        blocked = True
        reasons = exc.reasons
    return {"expected": {"activeBranchModelUsed": ("probe-c1-r2", "c1-r2"),
                         "fileOrderLastModelChange": ("probe-other-provider", "other-model"),
                         "activeOtherBranchBlocked": True, "sendTaps": 0},
            "actual": {"activeBranchModelUsed": (state["provider"], state["modelId"]),
                       "fileOrderLastModelChange": file_order_last,
                       "badBranchProvider": bad_state["provider"],
                       "blocked": blocked,
                       "reasons": reasons[:3],
                       "sendTaps": len(send_taps(transport))},
            "pass": (state["provider"], state["modelId"]) == ("probe-c1-r2", "c1-r2")
                    and file_order_last == ("probe-other-provider", "other-model")
                    and blocked and len(send_taps(transport)) == 0}


def t_session_resume_recheck_blocked():
    root = tempfile.mkdtemp(prefix="sess-resume-")
    cfg = make_config(root)
    world = FakeWorld(cfg)
    paused, dev1, tr1, case1 = run_to_pause(cfg, world, CaseA, "SESS-RESUME")
    sha = paused["pendingVisual"]["sha256"]
    world.session_users.append("C1R2 intruder")
    resumed, dev2, tr2, case2 = resume_from_pause(cfg, world, CaseA, "SESS-RESUME", sha)
    return {"expected": {"paused": "PAUSED_FOR_VISUAL_REVIEW", "resumed": "BLOCKED",
                         "reasonSession": True, "zeroModelSend": True, "localProbeMayRun": True},
            "actual": {"paused": paused.get("status"),
                       "resumed": resumed.get("status"), "exit": resumed.get("exitCode"),
                       "reason": (resumed.get("result", {}).get("phases") or [{}])[-1].get("error"),
                       "appInputs": len(input_commands(tr2)), "modelSendTaps": len(send_taps(tr2)),
                       "localProbeSends": len(world.local_probes) - 1},
            "pass": paused.get("status") == STATUS_PAUSED and _blocked(resumed)
                    and "bound session" in json.dumps(resumed)
                    and len(send_taps(tr2)) == 0 and len(world.sends) == 1}


def t_focus_exact_and_collisions():
    root = tempfile.mkdtemp(prefix="focus-ok-")
    cfg = make_config(root)
    dev, transport = make_device(cfg, FakeWorld(cfg))
    pre = dev.preflight("pf")
    exact_package = (dev._last_focus or {}).get("package")
    collisions = []
    for variant in ("prefix-other", "suffix-other", "lockscreen", "null", "unparsable", "multiple"):
        root2 = tempfile.mkdtemp(prefix="focus-bad-")
        cfg2 = make_config(root2)
        world2 = FakeWorld(cfg2, focus_variant=variant)
        dev2, tr2 = make_device(cfg2, world2)
        try:
            dev2.preflight("pf")
            outcome = "accepted"
        except DeviceError as exc:
            outcome = "DeviceError"
        collisions.append({"variant": variant, "outcome": outcome,
                           "appInputs": len(input_commands(tr2))})
    return {"expected": {"exactPackage": cfg["package"], "allCollisionsRejected": True,
                         "zeroAppInput": True},
            "actual": {"exactPackage": exact_package, "preflightOk": bool(pre),
                       "collisions": collisions},
            "pass": exact_package == cfg["package"
                    ] and all(c["outcome"] == "DeviceError" and c["appInputs"] == 0
                              for c in collisions)}


def t_current_session_without_hash_enumeration():
    root = tempfile.mkdtemp(prefix="sess-nohash-")
    cfg = make_config(root)
    world = FakeWorld(cfg, no_sha256sum=True)
    result, dev, transport, case = run_case(cfg, world, CaseA, tag="SESS-NOHASH")
    binding = (case.run_state.get("sends", {}).get("large") or {}).get("session") or {}
    enumerations = [c for c in transport.calls if any("find files/pihome/sessions" in str(p) for p in c)]
    return {"expected": {"status": "PASS", "snapshotMethod": "confirmed-current-file", "enumerations": 0},
            "actual": {"status": result.get("status"), "snapshotMethod": binding.get("snapshotMethod"),
                       "boundPath": binding.get("path"), "enumerations": len(enumerations)},
            "pass": result.get("status") == STATUS_PASS and not enumerations
                    and binding.get("snapshotMethod") == "confirmed-current-file"
                    and binding.get("path") == world.session_path}


# ------------------------------------------------------------------ suite driver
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
    ("state-completed-cross-identity-blocked", t_state_completed_cross_identity_blocked),
    ("state-case-variant-swap-blocked", t_state_case_variant_swap_blocked),
    ("state-config-fixture-change-blocked", t_state_config_fixture_change_blocked),
    ("state-terminal-failed-reuse-blocked", t_state_terminal_failed_reuse_blocked),
    ("state-unfinished-new-run-blocked", t_state_unfinished_new_run_blocked),
    ("resume-no-state-blocked", t_resume_no_state_blocked),
    ("resume-same-run-positive", t_resume_same_run_positive),
    ("resume-identity-diff-blocked", t_resume_identity_diff_blocked),
    ("resume-apk-replaced-blocked", t_resume_apk_replaced_blocked),
    ("resume-apk-cache-not-trusted", t_resume_apk_cache_not_trusted),
    ("resume-foreground-package-blocked", t_resume_foreground_package_blocked),
    ("visual-approval-tampered-blocked", t_visual_approval_tampered_blocked),
    ("session-visible-provider-mismatch-blocked", t_session_visible_provider_mismatch_blocked),
    ("session-newest-decoy-not-used", t_session_newest_decoy_not_used),
    ("unrelated-session-write-never-read", t_unrelated_session_write_never_read),
    ("session-branch-model-change", t_session_branch_model_change),
    ("session-resume-recheck-blocked", t_session_resume_recheck_blocked),
    ("focus-exact-and-collisions", t_focus_exact_and_collisions),
    ("current-session-without-hash-enumeration", t_current_session_without_hash_enumeration),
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
                entry.update({"pass": False, "error": traceback.format_exc(limit=8)})
            results.append(entry)
    finally:
        transport_mod.subprocess.run = original_run
    passed = sum(1 for r in results if r.get("pass"))
    report = {"classification": "SIMULATED no-device script-logic suite; zero real device actions; not product/device evidence",
              "tests": len(results), "passed": passed,
              "realSubprocessCalls": REAL_SUBPROCESS_CALLS["count"],
              "groups": {"original18": [r["name"] for r in results[:18]],
                         "runIdentity": [r["name"] for r in results[18:24]],
                         "resumeReverify": [r["name"] for r in results[24:30]],
                         "sessionBranchFocus": [r["name"] for r in results[30:]]},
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
    import sys
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
