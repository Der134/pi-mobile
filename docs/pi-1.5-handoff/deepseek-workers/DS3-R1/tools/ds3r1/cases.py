"""A/B device cases with explicit state machine, exit codes and visual pause.

Exit codes: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.
A phase may pause for visual review; the run state is saved and the next
invocation resumes from the next phase only after the screenshot sha is approved.

Condition rules pinned by this file:
  - B "direct" variant: six up-swipes then send large without returning to the
    bottom and without looking for the future large final beforehand;
  - B "bottom" variant: same but return to the bottom first (independent control);
  - no COMPLETE_OFFSCREEN status: an offscreen target must be scrolled to and
    found, otherwise the case is UNKNOWN_TERMINAL/FAILED with a non-zero exit.
"""
from __future__ import annotations

import json
import os
import time

from . import layout as L
from .device import (DeviceError, GateBlocked, LatchFailed, SendNotObserved,
                     VisualReviewPaused)
from .expectations import new_cards, verify_round
from .transport import now_iso

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_USAGE = 2
EXIT_PAUSED = 3
EXIT_BLOCKED = 4

STATUS_PASS = "PASS"
STATUS_FAILED = "FAILED"
STATUS_BLOCKED = "BLOCKED"
STATUS_PAUSED = "PAUSED_FOR_VISUAL_REVIEW"


def _ms_now():
    return int(time.time() * 1000)


class FixtureLog:
    """Read the staging fixture's request log to bind this round's request/mode."""

    def __init__(self, path):
        self.path = path

    def rows(self):
        if not self.path or not os.path.exists(self.path):
            return []
        out = []
        with open(self.path, encoding="utf8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except Exception:  # noqa: BLE001
                    continue
        return out

    def mode_of(self, row):
        if row.get("mode") in ("success", "error", "abort", "large", "interrupt"):
            return row["mode"]
        body = row.get("body") or {}
        for msg in body.get("messages") or []:
            content = msg.get("content") if isinstance(msg, dict) else None
            raw = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
            m = __import__("re").search(r"C1R2 (success|error|abort|large|interrupt)", raw)
            if m:
                return m.group(1)
        return None

    def baseline(self):
        return len(self.rows())

    def require_round(self, mode, baseline, sent_ms, skew_ms=3000):
        rows = self.rows()
        new = rows[baseline:]
        if len(rows) < baseline:
            return {"ok": False, "reason": "fixture log shrank (restarted?)"}
        for i, row in enumerate(new):
            at = row.get("at")
            if at is not None and at < sent_ms - skew_ms:
                continue
            if self.mode_of(row) == mode:
                return {"ok": True, "index": baseline + i, "serial": row.get("serial"),
                        "newRows": len(new)}
        return {"ok": False, "reason": "no new fixture request with mode %r after send" % mode,
                "newRows": len(new)}


class CaseRunner:
    phases = ()

    def __init__(self, name, config, device, tag):
        self.name = name
        self.cfg = config
        self.device = device
        self.tag = tag
        self.run_state = device.state.load_run_state() or {"name": name, "tag": tag,
                                                           "phaseIndex": 0, "phases": [],
                                                           "screenshots": {}, "sends": {},
                                                           "pendingVisual": None,
                                                           "startedAt": now_iso()}
        self.fixture = FixtureLog(config.get("fixtureRequestLog"))
        self.device.evidence = config["evidenceRoot"]

    # ---------------- runner core ----------------
    def _save(self):
        self.device.state.save_run_state(self.run_state)

    def _record_phase(self, name, status, detail=None, error=None):
        row = {"name": name, "status": status, "at": now_iso()}
        if detail is not None:
            row["detail"] = detail
        if error is not None:
            row["error"] = error
        self.run_state["phases"].append(row)
        return row

    def _finish(self, status):
        self.run_state["finalStatus"] = status
        self.run_state["finishedAt"] = now_iso()
        self.run_state["exitCode"] = {STATUS_PASS: EXIT_PASS, STATUS_FAILED: EXIT_FAIL,
                                      STATUS_BLOCKED: EXIT_BLOCKED,
                                      STATUS_PAUSED: EXIT_PAUSED}[status]
        self._save()
        with open(os.path.join(self.device.evidence, "RESULT.json"), "w",
                  encoding="utf8", newline="\n") as f:
            json.dump(self.run_state, f, indent=1, ensure_ascii=False)
        return {"status": status, "exitCode": self.run_state["exitCode"],
                "result": self.run_state, "evidence": self.device.evidence}

    def execute(self, visual_approval=None):
        pending = self.run_state.get("pendingVisual")
        if pending is not None:
            if not visual_approval:
                return {"status": STATUS_PAUSED, "exitCode": EXIT_PAUSED,
                        "pendingVisual": pending, "evidence": self.device.evidence}
            self.device.approve_visual(visual_approval)
            self.run_state["screenshots"][pending["tag"]] = pending
            self.run_state["pendingVisual"] = None
            idx = self.run_state.get("pausedPhaseIndex")
            if idx is not None:
                self.run_state["phaseIndex"] = idx + 1
            self._save()
        while True:
            index = self.run_state["phaseIndex"]
            if index >= len(self.phases):
                return self._finish(STATUS_PASS)
            name, fn = self.phases[index]
            try:
                detail = fn()
            except VisualReviewPaused as exc:
                self.run_state["pendingVisual"] = exc.entry
                self.run_state["pausedPhaseIndex"] = index
                self._save()
                return {"status": STATUS_PAUSED, "exitCode": EXIT_PAUSED,
                        "pendingVisual": exc.entry, "evidence": self.device.evidence}
            except GateBlocked as exc:
                self._record_phase(name, STATUS_BLOCKED, error="; ".join(exc.reasons))
                return self._finish(STATUS_BLOCKED)
            except LatchFailed as exc:
                self._record_phase(name, STATUS_BLOCKED, error="; ".join(exc.reasons))
                return self._finish(STATUS_BLOCKED)
            except (DeviceError, SendNotObserved, RuntimeError, KeyError) as exc:
                self._record_phase(name, STATUS_FAILED, error="%s: %s" % (type(exc).__name__, exc))
                return self._finish(STATUS_FAILED)
            status = detail.get("status", STATUS_PASS) if isinstance(detail, dict) else STATUS_PASS
            self._record_phase(name, status, detail=detail)
            if status != STATUS_PASS:
                return self._finish(STATUS_FAILED)
            self.run_state["phaseIndex"] = index + 1
            self._save()

    # ---------------- shared steps ----------------
    def _preflight(self, tag):
        pre = self.device.preflight(tag + "-preflight")
        sess = self.device.session.latest()
        if sess.get("provider") != self.cfg["fakeProvider"] or sess.get("modelId") != self.cfg["fakeModel"]:
            raise GateBlocked(["App session reports provider/model %r/%r, expected %r/%r"
                               % (sess.get("provider"), sess.get("modelId"),
                                  self.cfg["fakeProvider"], self.cfg["fakeModel"])])
        self.run_state["preflight"] = pre
        self.run_state["sessionInitial"] = {"path": sess["path"], "sha256": sess["sha256"],
                                            "provider": sess["provider"], "modelId": sess["modelId"],
                                            "userCount": len(sess["users"])}
        self.run_state["imeBaseline"] = pre["ime"]
        self._save()
        return {"apkSha256": pre["apkSha256"], "model": sess["modelId"], "provider": sess["provider"],
                "ime": pre["ime"]}

    def _reset_to_chat(self, tag):
        self.device.reset_app(tag + "-reset")
        self.device.tap_nav(tag + "-nav-chat", L.CHAT_NAV)
        snap = self.device.snapshot(tag + "-baseline")
        if snap.page() != "chat":
            raise DeviceError("after reset the page is %r, not chat" % snap.page())
        if snap.stop_visible:
            raise DeviceError("a run is active right after reset")
        if snap.composer_text != "":
            raise DeviceError("composer is not empty after reset: %r" % snap.composer_text)
        return snap

    def _resolve_offscreen(self, tag, expected_text, baseline_cards, mode, session_binding):
        """Actually scroll to the bottom and look for the round target."""
        attempts = []
        snap = self.device.snapshot(tag + "-initial")
        verdict = verify_round(mode, snap, baseline_cards, session_binding)
        if verdict.ok:
            return snap, verdict, attempts
        max_scrolls = int(self.cfg.get("offscreenMaxScrolls", 10))
        for i in range(max_scrolls):
            moved = self.device.scroll("%s-scroll-%02d" % (tag, i), "down")
            attempts.append({"i": i, "changed": moved["changed"],
                             "backToBottomVisible": moved["backToBottomVisible"]})
            snap = moved["snapshot"]
            session_binding = session_binding or self._bind(tag, mode)
            verdict = verify_round(mode, snap, baseline_cards, session_binding)
            if verdict.ok:
                return snap, verdict, attempts
            if not moved["changed"] and not moved["backToBottomVisible"]:
                break
        return snap, verdict, attempts

    def _bind(self, tag, mode):
        send = self.run_state.get("sends", {}).get(mode)
        if not send:
            return None
        try:
            return self.device.session.bind_round(send["prompt"], send["sentAtMs"],
                                                  send["baselineUserCount"])
        except RuntimeError as exc:
            return {"error": str(exc)}

    def _terminal(self, tag, mode, baseline_cards, timeout, require_final=True):
        def done(snap):
            if snap.stop_visible:
                return False
            cards = new_cards(snap, baseline_cards)
            return len(cards) == 3 and (not require_final or bool(snap.find_assistant_final(
                {"success": "C1 final success", "error": "C1 final error",
                 "large": "C1 final large"}.get(mode, ""))))
        snap, history = self.device.poll_until(tag, done, timeout=timeout)
        if snap is None:
            last = history[-1] if history else {}
            if last.get("stopVisible"):
                raise DeviceError("%s: STILL_RUNNING after %.0fs (%d polls)" % (tag, timeout, len(history)))
            snap = self.device.snapshot(tag + "-last")
            self.run_state.setdefault("terminalTimeouts", []).append({"tag": tag, "polls": len(history)})
        return snap

    def _send_mode(self, tag, mode, prompt):
        self.device.tap_composer(tag + "-focus")
        self.device.clear_composer(tag + "-clear")
        self.device.type_text(tag + "-type", prompt)
        baseline = self.device.snapshot(tag + "-pre-send")
        case_id = "%s-%s" % (self.tag, mode)
        fixture_baseline = self.fixture.baseline()
        send = self.device.send(case_id, prompt, mode, tag)
        fixture_check = None
        if self.cfg.get("fixtureRequestLog"):
            fixture_check = self.fixture.require_round(mode, fixture_baseline, send["sentAtMs"])
            if not fixture_check.get("ok"):
                raise DeviceError("this round was not observed in the fixture request log: %r"
                                  % fixture_check)
        record = {"prompt": prompt, "mode": mode, "sentAtMs": send["sentAtMs"],
                  "caseId": case_id, "prepareId": send["prepareId"],
                  "baselineCardHashes": send["baselineCardHashes"],
                  "baselineUserCount": send["baselineUserCount"],
                  "fixtureRequest": fixture_check, "gate": "allowed",
                  "snapshotSha256": send["snapshotSha256"]}
        self.run_state.setdefault("sends", {})[mode] = record
        self._save()
        return record

    def _accept(self, tag, mode, record, timeout, resolution=True):
        baseline = record["baselineCardHashes"]
        snap = self._terminal(tag + "-terminal", mode, baseline, timeout=timeout)
        session_binding = self._bind(tag, mode)
        if resolution:
            snap, verdict, scroll_attempts = self._resolve_offscreen(tag, None, baseline, mode, session_binding)
        else:
            scroll_attempts = []
            verdict = verify_round(mode, snap, baseline, session_binding)
        self.run_state.setdefault("verdicts", {})[mode] = {
            "status": verdict.status, "ok": verdict.ok, "checks": verdict.checks,
            "reasons": verdict.reasons, "scrollAttempts": scroll_attempts,
            "sessionBinding": None if session_binding is None else {
                "toolIds": [t.get("id") for t in session_binding.get("toolCalls", [])],
                "assistantTexts": session_binding.get("assistantTexts"),
                "error": session_binding.get("error")}}
        self._save()
        if not verdict.ok:
            raise DeviceError("%s acceptance failed: %s reasons=%r"
                              % (mode, verdict.status, verdict.reasons))
        return {"verdict": verdict.status, "checks": verdict.checks,
                "scrollAttempts": scroll_attempts}


class CaseA(CaseRunner):
    """A: new session, send large, accept complete terminal (no offscreen guess)."""

    def __init__(self, config, device, tag=None):
        super().__init__("A-new-session-large", config, device,
                         tag or "A-" + time.strftime("%Y%m%d-%H%M%S"))
        self.phases = (("A1-preflight", self.a_preflight),
                       ("A2-reset-new-session", self.a_reset),
                       ("A3-send-large", self.a_send),
                       ("A4-observe-terminal", self.a_observe),
                       ("A5-screenshot", self.a_screenshot),
                       ("A6-accept", self.a_accept),
                       ("A7-evidence", self.a_evidence))

    def a_preflight(self):
        return self._preflight("A1")

    def a_reset(self):
        snap = self._reset_to_chat("A2")
        if snap.cards:
            raise GateBlocked(["reset left %d existing tool cards; A requires a fresh session "
                               "and this script will not reuse an old conversation" % len(snap.cards)])
        self.run_state["baselineA"] = {"cardHashes": sorted(snap.card_hashes()),
                                       "userIdleCount": len(self.device.session.latest()["users"])}
        self._save()
        return {"page": snap.page(), "cards": 0, "composerEmpty": True}

    def a_send(self):
        self._send_mode("A3", "large", self.cfg.get("promptLarge", "C1R2 large"))
        return {"sent": True, "mode": "large"}

    def a_observe(self):
        record = self.run_state["sends"]["large"]
        snap = self._terminal("A4", "large", record["baselineCardHashes"],
                              timeout=float(self.cfg.get("largeTimeoutSeconds", 240)))
        self.run_state["terminalSnapshotA"] = snap.to_dict()
        self._save()
        return {"cards": len(new_cards(snap, record["baselineCardHashes"])),
                "stopVisible": snap.stop_visible}

    def a_screenshot(self):
        if "A-terminal" in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self.device.screenshot("A-terminal")
        raise AssertionError("unreachable")

    def a_accept(self):
        record = self.run_state["sends"]["large"]
        return self._accept("A5", "large", record, timeout=10)

    def a_evidence(self):
        mem = self.device.meminfo("A7-mem")
        kb = self.device.keyboard_state("A7-keyboard")
        self.run_state["evidence"] = {"memory": mem, "keyboard": kb}
        self._save()
        return {"memoryPssKb": mem.get("totalPssKb"), "keyboard": kb}


class CaseB(CaseRunner):
    """B: abort -> in-app engine stop/start -> success -> error -> six up-swipes ->
    large (variant direct or bottom)."""

    def __init__(self, config, device, tag=None, variant="direct"):
        if variant not in ("direct", "bottom"):
            raise ValueError("variant must be direct or bottom")
        super().__init__("B-cancel-lifecycle", config, device,
                         tag or "B-%s-%s" % (variant, time.strftime("%Y%m%d-%H%M%S")))
        self.variant = variant
        self.run_state["variant"] = variant
        self.phases = (("B1-preflight", self.b_preflight),
                       ("B2-reset", self.b_reset),
                       ("B3-send-abort", self.b_abort_send),
                       ("B4-tap-stop", self.b_tap_stop),
                       ("B5-observe-abort", self.b_abort_observe),
                       ("B6-screenshot-abort", self.b_abort_screenshot),
                       ("B7-accept-abort", self.b_abort_accept),
                       ("B8-engine-cycle", self.b_engine_cycle),
                       ("B9-send-success", self.b_success_send),
                       ("B10-accept-success", self.b_success_accept),
                       ("B11-send-error", self.b_error_send),
                       ("B12-accept-error", self.b_error_accept),
                       ("B13-six-scroll-ups", self.b_scroll_ups),
                       ("B14-variant-return", self.b_variant_return),
                       ("B15-send-large", self.b_large_send),
                       ("B16-observe-large", self.b_large_observe),
                       ("B17-screenshot-large", self.b_large_screenshot),
                       ("B18-accept-large", self.b_large_accept),
                       ("B19-evidence", self.b_evidence))

    def b_preflight(self):
        return self._preflight("B1")

    def b_reset(self):
        snap = self._reset_to_chat("B2")
        self.run_state["baselineB"] = sorted(snap.card_hashes())
        self.run_state["keyboardBefore"] = self.device.keyboard_state("B2-keyboard")
        self._save()
        return {"existingCards": len(snap.cards), "composerEmpty": True}

    def b_abort_send(self):
        self._send_mode("B3", "abort", self.cfg.get("promptAbort", "C1R2 abort"))
        record = self.run_state["sends"]["abort"]
        snap, history = self.device.poll_until(
            "B3-partial",
            lambda s: s.stop_visible and len(new_cards(s, record["baselineCardHashes"])) >= 3,
            timeout=float(self.cfg.get("partialTimeoutSeconds", 90)))
        if snap is None:
            raise DeviceError("abort round did not reach three running partial cards")
        partials = [c.partials for c in new_cards(snap, record["baselineCardHashes"])]
        self.run_state["abortPartial"] = {"cards": len(partials), "partials": partials}
        self._save()
        return {"running": True, "newCards": len(partials), "partials": partials}

    def b_tap_stop(self):
        snap = self.device.snapshot("B4-before-stop")
        if not snap.stop_visible:
            raise DeviceError("stop button is not visible; refusing a blind action")
        self.device.tap_button("B4-tap-stop", L.STOP_BUTTON)
        return {"tapTarget": L.STOP_BUTTON}

    def b_abort_observe(self):
        snap, history = self.device.poll_until("B5-settle", lambda s: not s.stop_visible,
                                              timeout=float(self.cfg.get("abortSettleSeconds", 90)))
        if snap is None:
            raise DeviceError("abort round did not settle")
        self.run_state["abortTerminalSnapshot"] = snap.to_dict()
        self._save()
        return {"settled": True, "cards": len(snap.cards), "polls": len(history)}

    def b_abort_screenshot(self):
        if "B-abort-terminal" in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self.device.screenshot("B-abort-terminal")
        raise AssertionError("unreachable")

    def b_abort_accept(self):
        record = self.run_state["sends"]["abort"]
        snap = self.device.snapshot("B7-abort-accept")
        binding = self._bind("B7", "abort")
        verdict = verify_round("abort", snap, record["baselineCardHashes"], binding)
        self.run_state.setdefault("verdicts", {})["abort"] = verdict.to_dict()
        self._save()
        if not verdict.ok:
            raise DeviceError("abort acceptance failed: %s reasons=%r" % (verdict.status, verdict.reasons))
        return {"verdict": verdict.status, "checks": verdict.checks}

    def b_engine_cycle(self):
        self.device.tap_nav("B8-nav-engine", L.ENGINE_NAV)
        self.device.tap_engine_action("B8-stop", L.ENGINE_STOP)
        snap, _ = self.device.poll_until("B8-stopped",
                                         lambda s: any(L.ENGINE_STOPPED_TEXT in d for d in s.all_texts)
                                         or any(L.ENGINE_STOPPED_TEXT in d for d in s.message_descs),
                                         timeout=float(self.cfg.get("engineStopSeconds", 60)))
        if snap is None:
            raise DeviceError("engine did not report 引擎已停止")
        self.device.tap_engine_action("B8-start", L.ENGINE_START)
        snap, _ = self.device.poll_until("B8-started",
                                         lambda s: any(L.ENGINE_RUNNING_TEXT in d for d in s.all_texts)
                                         or any(L.ENGINE_RUNNING_TEXT in d for d in s.message_descs),
                                         timeout=float(self.cfg.get("engineStartSeconds", 90)))
        if snap is None:
            raise DeviceError("engine did not report 引擎运行中")
        self.device.tap_nav("B8-nav-chat", L.CHAT_NAV)
        snap = self.device.snapshot("B8-chat")
        if snap.page() != "chat" or snap.stop_visible:
            raise DeviceError("did not return to an idle chat page after engine restart")
        return {"stopped": True, "started": True, "page": snap.page()}

    def b_success_send(self):
        self._send_mode("B9", "success", self.cfg.get("promptSuccess", "C1R2 success"))
        return {"sent": True}

    def b_success_accept(self):
        record = self.run_state["sends"]["success"]
        return self._accept("B10", "success", record,
                            timeout=float(self.cfg.get("modeTimeoutSeconds", 150)))

    def b_error_send(self):
        self._send_mode("B11", "error", self.cfg.get("promptError", "C1R2 error"))
        return {"sent": True}

    def b_error_accept(self):
        record = self.run_state["sends"]["error"]
        return self._accept("B12", "error", record,
                            timeout=float(self.cfg.get("modeTimeoutSeconds", 150)))

    def b_scroll_ups(self):
        if self.run_state.get("scrollUps"):
            return self.run_state["scrollUps"]
        start = self.device.snapshot("B13-start")
        states = []
        for i in range(6):
            moved = self.device.scroll("B13-scroll-%02d" % i, "up")
            states.append({"i": i, "changed": moved["changed"],
                           "backToBottomVisible": moved["backToBottomVisible"],
                           "keyboard": self.device.keyboard_state("B13-kb-%02d" % i)})
            self.device.state.save_run_state(self.run_state)
        if not any(s["changed"] for s in states):
            raise DeviceError("six up-swipes did not change the visible content (collection failure)")
        end = self.device.snapshot("B13-end")
        info = {"scrolls": states, "backToBottomVisible": end.back_to_bottom_visible,
                "visibleCards": len(end.cards), "startCards": len(start.cards),
                "keyboardBefore": self.run_state.get("keyboardBefore"),
                "keyboardAfter": states[-1]["keyboard"]}
        self.run_state["scrollUps"] = info
        self._save()
        return info

    def b_variant_return(self):
        if self.variant == "direct":
            snap = self.device.snapshot("B14-direct")
            if not snap.back_to_bottom_visible:
                raise DeviceError("direct variant requires the scrolled-away state "
                                  "(back-to-bottom affordance absent) before sending large")
            return {"variant": "direct", "returnedToBottom": False,
                    "preSendFinalSearched": False}
        snap = self.device.snapshot("B14-bottom-pre")
        taps = 0
        while snap.back_to_bottom_visible and taps < 3:
            node = next((n for d, n in snap.clickable_views.items()
                         if d.startswith(L.BACK_TO_BOTTOM_PREFIX)), None)
            if node is None:
                raise DeviceError("back-to-bottom affordance reported but node not found")
            self.device.tap_node("B14-bottom-tap-%d" % taps, node, L.BACK_TO_BOTTOM_PREFIX)
            taps += 1
            snap = self.device.snapshot("B14-bottom-post-%d" % taps)
        if snap.back_to_bottom_visible:
            raise DeviceError("could not return to the bottom before sending large")
        return {"variant": "bottom", "returnedToBottom": True, "taps": taps,
                "preSendFinalSearched": False}

    def b_large_send(self):
        self._send_mode("B15", "large", self.cfg.get("promptLarge", "C1R2 large"))
        return {"sent": True, "variant": self.variant}

    def b_large_observe(self):
        record = self.run_state["sends"]["large"]
        snap = self._terminal("B16", "large", record["baselineCardHashes"],
                              timeout=float(self.cfg.get("largeTimeoutSeconds", 240)))
        self.run_state["largeTerminalSnapshot"] = snap.to_dict()
        self._save()
        return {"cards": len(new_cards(snap, record["baselineCardHashes"])),
                "stopVisible": snap.stop_visible}

    def b_large_screenshot(self):
        if "B-large-terminal" in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self.device.screenshot("B-large-terminal")
        raise AssertionError("unreachable")

    def b_large_accept(self):
        record = self.run_state["sends"]["large"]
        return self._accept("B18", "large", record, timeout=10)

    def b_evidence(self):
        mem = self.device.meminfo("B19-mem")
        ime_after = self.device._adb("B19-ime", ["shell", "settings", "get", "secure",
                                                 "default_input_method"]).text().strip()
        baseline = self.run_state.get("imeBaseline")
        if baseline is not None and ime_after != baseline:
            raise DeviceError("input method changed %r -> %r" % (baseline, ime_after))
        self.run_state["evidence"] = {"memory": mem, "imeAfter": ime_after, "imeUnchanged": True,
                                      "keyboard": self.device.keyboard_state("B19-keyboard")}
        self._save()
        return {"memoryPssKb": mem.get("totalPssKb"), "imeUnchanged": True}