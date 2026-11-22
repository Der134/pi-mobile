"""Additive DS3 lifecycle cases: server disconnect, background/resume, old generation.

Prepared by DS3-after-lead16 on top of the sealed DS3 direct script archive
(SHA256 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd).
These cases reuse the sealed CaseRunner gates (identity/resume/install/APK/PNG/empty
session/draft protection) and the sealed Device/layout/session-probe primitives.
They are NOT device-verified by their author: DS6 runs them on the frozen debug
package and reports the real exit code, screenshots and RESULT.json.

Exit codes follow cases.py: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.
"""
from __future__ import annotations

import json
import time

from . import layout as L
from .cases import (CaseRunner, FixtureLog, STATUS_BLOCKED, STATUS_FAILED,
                    STATUS_PASS, TRANSPORT_KIND_DEVICE)
from .device import (DeviceError, GateBlocked, MAIN_ACTIVITY, SendNotObserved,
                     SessionBindingError)
from .expectations import new_cards, verify_round
from .session_probe import SessionProbeError
from .transport import now_iso


def _now_ms():
    return int(time.time() * 1000)


class ExtraCase(CaseRunner):
    """Shared helpers for the additive lifecycle cases."""

    def _reset_empty_session(self, tag):
        snap = self._reset_to_chat(tag)
        if snap.cards:
            raise GateBlocked(["reset left %d existing tool cards; this case requires a fresh "
                               "conversation and will not reuse an old one" % len(snap.cards)])
        if snap.stop_visible:
            raise GateBlocked(["a run is active right after reset"])
        return snap

    def _process_snapshot(self, tag):
        """Record the app/pi process view from adb without sending any app input."""
        try:
            text = self.device._adb(tag + "-ps", ["shell", "ps", "-A"], allow_fail=True).text()
        except Exception as exc:  # noqa: BLE001 - evidence only
            return {"known": False, "reason": repr(exc)}
        lines = [line.strip() for line in text.splitlines()
                 if self.device.package in line or "libnode" in line or "node" in line]
        rec = {"known": True, "at": now_iso(), "packageMatches": lines[:20],
               "rawBytes": len(text)}
        self.device._write(tag + "-ps.json", rec)
        return rec

    def _ime(self, tag):
        try:
            return self.device._adb(tag + "-ime",
                                    ["shell", "settings", "get", "secure",
                                     "default_input_method"], allow_fail=True).text().strip()
        except Exception:  # noqa: BLE001 - evidence only
            return None

    def _stable_snapshot(self, tag, timeout):
        """Poll until the run is not running and two consecutive dumps agree."""
        previous = None
        deadline = time.time() + timeout
        history = []
        while time.time() < deadline:
            snap = self.device.snapshot(tag + "-poll")
            history.append({"cards": sorted(snap.card_hashes()),
                            "stopVisible": snap.stop_visible,
                            "at": now_iso()})
            if not snap.stop_visible and previous is not None and \
                    snap.card_hashes() == previous.card_hashes() and \
                    snap.page() == "chat":
                return snap, history
            previous = snap
            self.device.sleep(float(self.cfg.get("pollSeconds", 5)))
        last = self.device.snapshot(tag + "-last")
        self.run_state.setdefault("terminalTimeouts", []).append(
            {"tag": tag, "polls": len(history)})
        return last, history


class CaseC(ExtraCase):
    """C: server-side stream truncation (fixture mode interrupt), terminal state only."""

    def __init__(self, config, device, tag=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        super().__init__("C-disconnect", config, device, tag, "case-c",
                         variant=None, resume=resume, transport_kind=transport_kind)
        self.phases = (("C1-preflight", self.c_preflight),
                       ("C2-reset-empty", self.c_reset),
                       ("C3-send-interrupt", self.c_send),
                       ("C4-observe-terminal", self.c_observe),
                       ("C5-screenshot", self.c_screenshot),
                       ("C6-accept-disconnect", self.c_accept),
                       ("C7-evidence", self.c_evidence))

    def c_preflight(self):
        return self._preflight("C1")

    def c_reset(self):
        snap = self._reset_empty_session("C2")
        self.run_state["baselineC"] = sorted(snap.card_hashes())
        self._save()
        return {"page": snap.page(), "cards": 0, "composerEmpty": True}

    def c_send(self):
        if not self.cfg.get("fixtureRequestLog"):
            raise GateBlocked(["case-c requires fixtureRequestLog so the server-side truncation "
                               "row (deliberateDisconnect) can be bound to this round"])
        self._send_mode("C3", "interrupt", self.cfg.get("promptInterrupt", "C1R2 interrupt"))
        record = self.run_state["sends"]["interrupt"]
        rows = self.fixture.rows()
        idx = None
        if record.get("fixtureRequest", {}).get("ok"):
            idx = record["fixtureRequest"].get("index")
        row = rows[idx] if idx is not None and idx < len(rows) else None
        self.run_state["disconnectFixture"] = {
            "deliberateDisconnect": bool(row.get("deliberateDisconnect")) if row else None,
            "serial": row.get("serial") if row else None,
            "responseBytes": len(row.get("response") or "") if row else None,
        }
        self._save()
        if row is None:
            raise SendNotObserved("the interrupt round was not observed in the fixture log")
        if not row.get("deliberateDisconnect"):
            raise DeviceError("fixture row is not marked deliberateDisconnect; refusing to call "
                              "this a server-side truncation round")
        return {"sent": True, "serial": row.get("serial"),
                "deliberateDisconnect": True}

    def c_observe(self):
        snap, history = self._stable_snapshot(
            "C4", timeout=float(self.cfg.get("disconnectSettleSeconds", 120)))
        self.run_state["disconnectTerminalSnapshot"] = snap.to_dict()
        self.run_state["disconnectHistory"] = history[-6:]
        self._save()
        if snap.stop_visible:
            raise DeviceError("interrupt round is still running after %.0fs"
                              % float(self.cfg.get("disconnectSettleSeconds", 120)))
        return {"settled": True, "cards": len(snap.cards), "polls": len(history)}

    def c_screenshot(self):
        if "C-disconnect-terminal" in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot("C-disconnect-terminal")

    def c_accept(self):
        record = self.run_state["sends"]["interrupt"]
        snap = self.device.snapshot("C6-accept")
        baseline = record["baselineCardHashes"]
        cards = new_cards(snap, baseline)
        binding = self._bind("C6", "interrupt")
        checks = []
        reasons = []

        def check(name, ok, detail=None):
            checks.append({"name": name, "ok": bool(ok), "detail": detail})
            if not ok:
                reasons.append(name)

        check("stop-button-absent", not snap.stop_visible, None)
        check("new-card-count", len(cards) == 3,
              {"count": len(cards), "labels": sorted((c.label or "?") for c in cards)})
        labels = sorted((c.label or "?") for c in cards)
        check("labels-ABC", labels == ["A", "B", "C"], labels)
        check("card-modes-interrupt", all((c.mode == "interrupt") for c in cards),
              {c.label: c.mode for c in cards})
        check("no-final-on-any-card", all(not c.finals for c in cards),
              {c.label: c.finals for c in cards})
        check("no-running-card", all(c.terminal is not None or not c.has_image for c in cards),
              {c.label: c.terminal for c in cards})
        expected_assistant = None
        check("no-assistant-final", not snap.find_assistant_final("C1 final"),
              None)
        check("fixture-deliberate-disconnect",
              bool((self.run_state.get("disconnectFixture") or {}).get("deliberateDisconnect")),
              self.run_state.get("disconnectFixture"))
        verdict = {"status": "PASS" if not reasons else "DISCONNECT_TERMINAL_INCOMPLETE",
                   "ok": not reasons, "checks": checks, "reasons": reasons,
                   "sessionBinding": None if binding is None else {
                       "path": binding.get("sessionPath") or binding.get("path"),
                       "sha256": binding.get("sessionSha256") or binding.get("sha256"),
                       "toolIds": [t.get("id") for t in (binding.get("toolCalls") or [])],
                       "error": binding.get("error")}}
        self.run_state.setdefault("verdicts", {})["interrupt"] = verdict
        self._save()
        if not verdict["ok"]:
            raise DeviceError("interrupt acceptance failed: %r" % (reasons,))
        return {"verdict": verdict["status"], "checks": checks}

    def c_evidence(self):
        mem = self.device.meminfo("C7-mem")
        keyboard = self.device.keyboard_state("C7-keyboard")
        ime_after = self._ime("C7")
        ime_baseline = self.run_state.get("imeBaseline")
        self.run_state["evidence"] = {"memory": mem, "keyboard": keyboard,
                                      "imeBefore": ime_baseline, "imeAfter": ime_after,
                                      "process": self._process_snapshot("C7")}
        self._save()
        if ime_baseline is not None and ime_after != ime_baseline:
            raise DeviceError("input method changed %r -> %r" % (ime_baseline, ime_after))
        return {"memoryPssKb": mem.get("totalPssKb"), "imeUnchanged": True}


class CaseD(ExtraCase):
    """D: background the app, bring it back, verify cards survive and a new round is clean."""

    def __init__(self, config, device, tag=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        super().__init__("D-background-resume", config, device, tag, "case-d",
                         variant=None, resume=resume, transport_kind=transport_kind)
        self.phases = (("D1-preflight", self.d_preflight),
                       ("D2-reset-empty", self.d_reset),
                       ("D3-success-round", self.d_success),
                       ("D4-note-prebg", self.d_prebg),
                       ("D5-background", self.d_background),
                       ("D6-foreground", self.d_foreground),
                       ("D7-screenshot-restored", self.d_screenshot),
                       ("D8-new-round", self.d_new_round),
                       ("D9-evidence", self.d_evidence))

    def d_preflight(self):
        return self._preflight("D1")

    def d_reset(self):
        snap = self._reset_empty_session("D2")
        self.run_state["baselineD"] = sorted(snap.card_hashes())
        self.run_state["imeBaseline"] = self.run_state.get("imeBaseline")
        self._save()
        return {"page": snap.page(), "cards": 0}

    def d_success(self):
        self._send_mode("D3", "success", self.cfg.get("promptSuccess", "C1R2 success"))
        record = self.run_state["sends"]["success"]
        return self._accept("D3", "success", record,
                            timeout=float(self.cfg.get("modeTimeoutSeconds", 150)))

    def d_prebg(self):
        snap = self.device.snapshot("D4-prebackground")
        self.run_state["preBackgroundCards"] = [c.to_dict() for c in snap.cards]
        self.run_state["preBackgroundHashes"] = sorted(snap.card_hashes())
        self.run_state["preBackgroundBinding"] = self._bind("D4", "success")
        self.run_state["preBackgroundProcess"] = self._process_snapshot("D4")
        self.run_state["preBackgroundAt"] = now_iso()
        self._save()
        if snap.stop_visible or snap.page() != "chat":
            raise DeviceError("chat page is not idle before backgrounding")
        return {"cards": len(snap.cards), "hashes": self.run_state["preBackgroundHashes"]}

    def d_background(self):
        self.device._adb("D5-home", ["shell", "input", "keyevent", "3"])
        self.device.sleep(float(self.cfg.get("backgroundSettleSeconds", 5)))
        current = self.device.focus("D5-focus")
        rec = {"foreground": current, "at": now_iso(),
               "process": self._process_snapshot("D5")}
        self.run_state["background"] = rec
        self._save()
        if current.get("package") == self.device.package:
            raise DeviceError("app is still the foreground package after HOME; "
                              "cannot prove a real background transition")
        return {"backgroundPackage": current.get("package")}

    def d_foreground(self):
        self.device._adb("D6-start", ["shell", "am", "start", "-n",
                                      self.device.package + "/" + MAIN_ACTIVITY])
        self.device.sleep(float(self.cfg.get("launchSettleSeconds", 3)))
        current = self.device.assert_foreground("D6-focus")
        pre_hashes = set(self.run_state.get("preBackgroundHashes") or [])
        deadline = time.time() + float(self.cfg.get("resumeUiSeconds", 60))
        snap = None
        while time.time() < deadline:
            snap = self.device.snapshot("D6-poll")
            if snap.page() == "chat" and not snap.stop_visible and \
                    pre_hashes.issubset(snap.card_hashes()):
                break
            self.device.sleep(float(self.cfg.get("pollSeconds", 5)))
        if snap is None:
            raise DeviceError("no snapshot after resuming the app")
        rec = {"foreground": current, "cards": len(snap.cards),
               "hashes": sorted(snap.card_hashes()),
               "preHashesSubset": pre_hashes.issubset(snap.card_hashes()),
               "duplicates": len(snap.cards) - len(set(snap.card_hashes())),
               "process": self._process_snapshot("D6")}
        self.run_state["resumed"] = rec
        self._save()
        if not rec["preHashesSubset"]:
            raise DeviceError("cards from before backgrounding are not present after resume; "
                              "no association across the background cycle")
        if rec["duplicates"] != 0:
            raise DeviceError("duplicate card hashes after resume: %d" % rec["duplicates"])
        return rec

    def d_screenshot(self):
        if "D-resumed" in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot("D-resumed")

    def d_new_round(self):
        self._send_mode("D8", "success", self.cfg.get("promptSuccess", "C1R2 success"))
        record = self.run_state["sends"]["success"]
        accepted = self._accept("D8", "success", record,
                                timeout=float(self.cfg.get("modeTimeoutSeconds", 150)))
        snap = self.device.snapshot("D8-after")
        old_hashes = set(self.run_state.get("preBackgroundHashes") or [])
        new_hashes = sorted(h for h in snap.card_hashes() if h not in old_hashes)
        binding = self._bind("D8", "success")
        old_binding = self.run_state.get("preBackgroundBinding") or {}
        old_ids = [t.get("id") for t in (old_binding.get("toolCalls") or [])]
        new_ids = [t.get("id") for t in ((binding or {}).get("toolCalls") or [])]
        rec = {"accepted": accepted, "oldCardCount": len(old_hashes),
               "newHashes": new_hashes, "oldIds": old_ids, "newIds": new_ids,
               "idsDisjoint": bool(old_ids) and bool(new_ids) and not (set(old_ids) & set(new_ids)),
               "cardsNow": len(snap.cards),
               "stopVisible": snap.stop_visible}
        self.run_state["newRound"] = rec
        self._save()
        if len(new_hashes) != 3:
            raise DeviceError("expected 3 new cards after resume, got %d" % len(new_hashes))
        if not rec["idsDisjoint"]:
            raise DeviceError("new round tool ids overlap the pre-background round: %r vs %r"
                              % (old_ids, new_ids))
        if rec["cardsNow"] < 6:
            raise DeviceError("old cards disappeared after the new round")
        return rec

    def d_evidence(self):
        mem = self.device.meminfo("D9-mem")
        keyboard = self.device.keyboard_state("D9-keyboard")
        ime_after = self._ime("D9")
        baseline = self.run_state.get("imeBaseline")
        self.run_state["evidence"] = {
            "memory": mem, "keyboard": keyboard, "imeBefore": baseline,
            "imeAfter": ime_after, "processAfter": self._process_snapshot("D9")}
        self._save()
        if baseline is not None and ime_after != baseline:
            raise DeviceError("input method changed %r -> %r" % (baseline, ime_after))
        return {"memoryPssKb": mem.get("totalPssKb"), "imeUnchanged": True}


class CaseE(ExtraCase):
    """E: old-generation isolation - new round tool ids must be disjoint from round 1."""

    def __init__(self, config, device, tag=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        super().__init__("E-old-generation", config, device, tag, "case-e",
                         variant=None, resume=resume, transport_kind=transport_kind)
        self.phases = (("E1-preflight", self.e_preflight),
                       ("E2-reset-empty", self.e_reset),
                       ("E3-round-one", self.e_round_one),
                       ("E4-engine-cycle", self.e_cycle),
                       ("E5-round-two", self.e_round_two),
                       ("E6-evidence", self.e_evidence))

    def e_preflight(self):
        return self._preflight("E1")

    def e_reset(self):
        snap = self._reset_empty_session("E2")
        self.run_state["baselineE"] = sorted(snap.card_hashes())
        self._save()
        return {"page": snap.page(), "cards": 0}

    def e_round_one(self):
        self._send_mode("E3", "success", self.cfg.get("promptSuccess", "C1R2 success"))
        record = self.run_state["sends"]["success"]
        accepted = self._accept("E3", "success", record,
                                timeout=float(self.cfg.get("modeTimeoutSeconds", 150)))
        binding = self._bind("E3", "success")
        snap = self.device.snapshot("E3-after")
        rec = {"accepted": accepted, "hashes": sorted(snap.card_hashes()),
               "toolIds": [t.get("id") for t in ((binding or {}).get("toolCalls") or [])],
               "process": self._process_snapshot("E3")}
        self.run_state["roundOne"] = rec
        self._save()
        return {"cards": len(rec["hashes"]), "toolIds": rec["toolIds"]}

    def e_cycle(self):
        self.device.tap_nav("E4-nav-engine", L.ENGINE_NAV)
        self.device.tap_engine_action("E4-stop", L.ENGINE_STOP)
        snap, _ = self.device.poll_until(
            "E4-stopped",
            lambda s: any(L.ENGINE_STOPPED_TEXT in d for d in s.all_texts)
            or any(L.ENGINE_STOPPED_TEXT in d for d in s.message_descs),
            timeout=float(self.cfg.get("engineStopSeconds", 60)))
        if snap is None:
            raise DeviceError("engine did not report the stopped text")
        self.run_state["engineStopped"] = {"snapshot": snap.to_dict(),
                                           "process": self._process_snapshot("E4-stopped")}
        self.device.tap_engine_action("E4-start", L.ENGINE_START)
        snap, _ = self.device.poll_until(
            "E4-started",
            lambda s: any(L.ENGINE_RUNNING_TEXT in d for d in s.all_texts)
            or any(L.ENGINE_RUNNING_TEXT in d for d in s.message_descs),
            timeout=float(self.cfg.get("engineStartSeconds", 90)))
        if snap is None:
            raise DeviceError("engine did not report the running text")
        self.run_state["engineStarted"] = {"snapshot": snap.to_dict(),
                                           "process": self._process_snapshot("E4-started")}
        self.device.tap_nav("E4-nav-chat", L.CHAT_NAV)
        snap = self.device.snapshot("E4-chat")
        if snap.page() != "chat" or snap.stop_visible:
            raise DeviceError("did not return to an idle chat page after engine restart")
        self._save()
        return {"stopped": True, "started": True}

    def e_round_two(self):
        self._send_mode("E5", "success", self.cfg.get("promptSuccess", "C1R2 success"))
        record = self.run_state["sends"]["success"]
        # the second round overwrote the send record for mode success; keep both explicitly
        accepted = self._accept("E5", "success", record,
                                timeout=float(self.cfg.get("modeTimeoutSeconds", 150)))
        binding = self._bind("E5", "success")
        snap = self.device.snapshot("E5-after")
        old = self.run_state.get("roundOne") or {}
        old_hashes = set(old.get("hashes") or [])
        new_hashes = sorted(h for h in snap.card_hashes() if h not in old_hashes)
        old_ids = [t for t in (old.get("toolIds") or []) if t]
        new_ids = [t.get("id") for t in ((binding or {}).get("toolCalls") or []) if t.get("id")]
        rec = {"accepted": accepted, "oldIds": old_ids, "newIds": new_ids,
               "idsDisjoint": bool(old_ids) and bool(new_ids) and not (set(old_ids) & set(new_ids)),
               "oldHashesStillPresent": old_hashes.issubset(snap.card_hashes()),
               "newHashes": new_hashes, "cardsNow": len(snap.cards),
               "stopVisible": snap.stop_visible}
        self.run_state["roundTwo"] = rec
        self._save()
        if len(new_hashes) != 3:
            raise DeviceError("expected 3 new cards for round 2, got %d" % len(new_hashes))
        if not rec["idsDisjoint"]:
            raise DeviceError("round-2 tool ids overlap round 1 (old generation frame risk): "
                              "%r vs %r" % (old_ids, new_ids))
        if not rec["oldHashesStillPresent"]:
            raise DeviceError("round-1 cards disappeared after the engine cycle / round 2")
        return rec

    def e_evidence(self):
        mem = self.device.meminfo("E6-mem")
        keyboard = self.device.keyboard_state("E6-keyboard")
        ime_after = self._ime("E6")
        baseline = self.run_state.get("imeBaseline")
        self.run_state["evidence"] = {"memory": mem, "keyboard": keyboard,
                                      "imeBefore": baseline, "imeAfter": ime_after,
                                      "process": self._process_snapshot("E6")}
        self._save()
        if baseline is not None and ime_after != baseline:
            raise DeviceError("input method changed %r -> %r" % (baseline, ime_after))
        return {"memoryPssKb": mem.get("totalPssKb"), "imeUnchanged": True}
