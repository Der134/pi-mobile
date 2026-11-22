"""Additive DS3 lifecycle cases: server disconnect, background/resume, engine restart.

Prepared by DS3-after-lead16-R1b on top of the sealed DS3 direct script archive
(SHA256 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd) and its
additive lifecycle case file.  These cases reuse the sealed CaseRunner gates
(identity/resume/install/APK/PNG/empty session/draft protection) and the sealed
Device/layout/session-probe primitives.

DS3-R1 hardening in this file:
  - every logical round has its own persistent roundId (scenario+mode+index); the
    sealed duplicate gates (Device.send_blockers, StateStore.record_send) keep refusing
    a second send of the same round, while D/E's second success round no longer collides;
  - terminal observation must be *stable* for consecutive polls; a timeout raises and
    the last snapshot is never accepted as settled;
  - screenshots pause the run and are bound to APK + run + round + PNG sha256; approval
    re-checks the file and the run state, and the post-approval phase re-observes the
    page so a stale/foreign image cannot continue the run;
  - case-c consumes only derived faux metadata (deliberateDisconnect, responseBytes,
    responseSha256, responseEndsDone), never request/response bodies; card labels/images
    for a truncated stream stay protocol-UNKNOWN;
  - case-e proves the actual engine process identity through ps+/proc: the old pid must
    disappear on stop, the new process must have a new pid and new start identity, and an
    unreadable process table is BLOCKED rather than accepted from page text.

These cases are NOT device-verified by their author: DS6 runs them on the frozen debug
package and reports the real exit code, screenshots and RESULT.json.

Exit codes follow cases.py: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.
"""
from __future__ import annotations

import hashlib
import os
import time
from datetime import datetime

from . import layout as L
from . import process_identity
from .cases import (CaseRunner, STATUS_BLOCKED, STATUS_FAILED, STATUS_PASS,
                    TRANSPORT_KIND_DEVICE)
from .device import (DeviceError, GateBlocked, MAIN_ACTIVITY, SendNotObserved,
                     SessionBindingError)
from .expectations import (ASSISTANT_FINAL, INTERRUPT_CONTRACT, new_cards,
                           verify_early_truncation, verify_round,
                           verify_tool_started_truncation)
from .session_probe import SessionProbeError
from .transport import now_iso

DEFAULTS = {
    "pollSeconds": 5.0,
    "stablePolls": 3,
    "disconnectSettleSeconds": 120.0,
    "fixtureFollowupSeconds": 120.0,
    "modeTimeoutSeconds": 150.0,
    "resumeUiSeconds": 60.0,
    "backgroundSettleSeconds": 5.0,
    "launchSettleSeconds": 3.0,
    "engineStopSeconds": 60.0,
    "engineStartSeconds": 90.0,
    "processPollSeconds": 1.0,
    "pauseReobserveSeconds": 30.0,
}


def _ts(value):
    try:
        return datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def _sha_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


class ExtraCase(CaseRunner):
    """Shared helpers for the additive lifecycle cases."""

    # ---------------------------------------------------------------- config
    def _cfg(self, key):
        value = self.cfg.get(key)
        return DEFAULTS.get(key) if value is None else value

    def _reset_empty_session(self, tag):
        snap = self._reset_to_chat(tag)
        if snap.cards:
            raise GateBlocked(["reset left %d existing tool cards; this case requires a fresh "
                               "conversation and will not reuse an old one" % len(snap.cards)])
        if snap.stop_visible:
            raise GateBlocked(["a run is active right after reset"])
        return snap

    # ---------------------------------------------------------------- process identity
    def _process_snapshot(self, tag, watch_pids=()):
        """Record the App/engine process view; never claims known=True on failure.

        DS3-R2: watch_pids queries every named PID explicitly (ps row + /proc stat and
        cmdline) so a process that is still alive after its expected exit - even if it
        was reparented to PID 1 - is reported instead of being filtered away.
        """
        record = process_identity.snapshot(self.device, tag, self.device.package,
                                           watch_pids=watch_pids)
        self.device._write(tag + "-process.json", record)
        return record

    def _require_engine_identity(self, tag, phase):
        record = self._process_snapshot(tag)
        if not record.get("known"):
            raise GateBlocked(["%s: engine/app process identity is not provable: %s"
                               % (phase, record.get("reason"))])
        if not record.get("engine"):
            raise GateBlocked(["%s: no owned engine process is alive for %s"
                               % (phase, self.device.package)])
        return record

    # ---------------------------------------------------------------- observations
    def _await_terminal(self, tag, mode, record, timeout, expected_cards=3):
        """Poll until the round is stably terminal, else raise (never downgrade).

        Stable means: stop button absent, chat page, the expected number of new cards,
        the mode's assistant final (when the fixture defines one), and the same card
        set/page in consecutive dumps.
        """
        baseline = list(record.get("baselineCardHashes") or [])
        expected_final = ASSISTANT_FINAL.get(mode)
        minimum = int(self._cfg("stablePolls"))
        interval = float(self._cfg("pollSeconds"))
        deadline = time.time() + float(timeout)
        previous = None
        consecutive = 0
        history = []
        while time.time() < deadline:
            snap = self.device.snapshot(tag + "-poll")
            cards = new_cards(snap, baseline)
            ready = (not snap.stop_visible and snap.page() == "chat"
                     and len(cards) == int(expected_cards)
                     and (not expected_final or snap.find_assistant_final(expected_final)))
            key = (frozenset(snap.card_hashes()), bool(snap.stop_visible), snap.page())
            history.append({"at": now_iso(), "page": snap.page(),
                            "stopVisible": snap.stop_visible,
                            "cards": sorted(snap.card_hashes()),
                            "newCards": len(cards), "ready": bool(ready)})
            if ready and previous == key:
                consecutive += 1
            else:
                consecutive = 0
            if ready and consecutive >= minimum - 1:
                return snap, history, {"consecutive": consecutive + 1, "minimum": minimum,
                                       "cardHashes": sorted(snap.card_hashes()),
                                       "observedAt": now_iso()}
            previous = key if ready else None
            self.device.sleep(interval)
        last = history[-1] if history else {}
        raise DeviceError("%s: round %r did not reach a stable terminal within %.0fs "
                          "(%d polls, last=%r); the last snapshot is not accepted as settled"
                          % (tag, mode, float(timeout), len(history), last))

    def _remember_binding(self, round_id, binding):
        record = {"roundId": round_id,
                  "toolIds": [t.get("id") for t in (binding.get("toolCalls") or [])],
                  "toolNames": [t.get("name") for t in (binding.get("toolCalls") or [])],
                  "sessionPath": binding.get("sessionPath"),
                  "sessionSha256": binding.get("sessionSha256"),
                  "error": binding.get("error")}
        self.run_state.setdefault("bindings", {})[round_id] = record
        return record

    def _stored_terminal(self, key):
        """Read a stored terminal observation through ONE layer for all consumers.

        DS3-R2: the observation is stored as {snapshot, stable, history, observedAt,
        cardHashes, cardCount, imageCards}; _reobserve previously read only an outer
        cardHashes that C4 never wrote, which silently skipped the swap comparison.
        """
        stored = (self.run_state.get("terminalObserved") or {}).get(key) or {}
        hashes = list(stored.get("cardHashes") or [])
        if not hashes:
            hashes = list((stored.get("stable") or {}).get("cardHashes") or [])
        return {"cardHashes": hashes,
                "cardCount": stored.get("cardCount"),
                "imageCards": stored.get("imageCards"),
                "observedAt": stored.get("observedAt"),
                "stable": stored.get("stable") or {}}

    def _record_terminal(self, key, snap, stable, history):
        observed = {"snapshot": snap.to_dict(), "stable": stable,
                    "history": history[-8:], "observedAt": stable.get("observedAt") or now_iso(),
                    "cardHashes": sorted(snap.card_hashes()),
                    "cardCount": len(snap.cards),
                    "imageCards": sum(1 for c in snap.cards if c.has_image)}
        self.run_state.setdefault("terminalObserved", {})[key] = observed
        return observed

    def _reobserve(self, tag, record, mode, timeout, stored_key=None, bound=None):
        """Re-observe after visual approval: stable and identical to the pause state."""
        snap, history, stable = self._await_terminal(tag, mode, record, timeout)
        key = stored_key or record.get("roundId") or mode
        stored = self._stored_terminal(key)
        expected = set(stored["cardHashes"])
        problems = []
        if expected and expected != set(snap.card_hashes()):
            problems.append("page swung between the terminal observation and the "
                            "post-approval re-observation: stored=%d current=%d"
                            % (len(expected), len(snap.card_hashes())))
        if stored.get("cardCount") is not None and stored["cardCount"] != len(snap.cards):
            problems.append("card count changed across the pause: %r != %d"
                            % (stored["cardCount"], len(snap.cards)))
        if stored.get("imageCards") is not None \
                and stored["imageCards"] != sum(1 for c in snap.cards if c.has_image):
            problems.append("card image count changed across the pause: %r != %d"
                            % (stored["imageCards"],
                               sum(1 for c in snap.cards if c.has_image)))
        if bound:
            bound_hashes = set(bound.get("cardHashes") or [])
            if bound_hashes and bound_hashes != set(snap.card_hashes()):
                problems.append("the approved screenshot was bound to a different card set")
            if bound.get("cardCount") is not None and bound["cardCount"] != len(snap.cards):
                problems.append("approved screenshot card count differs from the page")
            if bound.get("imageCards") is not None \
                    and bound["imageCards"] != sum(1 for c in snap.cards if c.has_image):
                problems.append("approved screenshot image count differs from the page")
        if problems:
            raise DeviceError("%s: post-approval state does not match the pause: %s"
                              % (tag, "; ".join(problems)))
        return snap, history, stable

    def _stable_page(self, tag, timeout, predicate):
        """Consecutive-stable page observation used where a new round is not expected."""
        minimum = int(self._cfg("stablePolls"))
        interval = float(self._cfg("pollSeconds"))
        deadline = time.time() + float(timeout)
        previous = None
        consecutive = 0
        history = []
        while time.time() < deadline:
            snap = self.device.snapshot(tag + "-poll")
            key = (frozenset(snap.card_hashes()), snap.page(), bool(snap.stop_visible))
            ok = bool(predicate(snap))
            history.append({"at": now_iso(), "page": snap.page(),
                            "stopVisible": snap.stop_visible,
                            "cards": sorted(snap.card_hashes()), "ready": ok})
            if ok and previous == key:
                consecutive += 1
            else:
                consecutive = 0
            if ok and consecutive >= minimum - 1:
                return snap, history, {"consecutive": consecutive + 1, "minimum": minimum,
                                       "cardHashes": sorted(snap.card_hashes()),
                                       "observedAt": now_iso()}
            previous = key if ok else None
            self.device.sleep(interval)
        raise DeviceError("%s: the page did not become stable within %.0fs (%d polls); "
                          "the last snapshot is not accepted"
                          % (tag, float(timeout), len(history)))

    def _screenshot_bound(self, tag, round_id):
        """Snapshot the page first, then capture; the binding carries the card state."""
        record = self._require_round(round_id)
        snap = self.device.snapshot(tag + "-bound")
        extra = {"cardHashes": sorted(snap.card_hashes()),
                 "cardCount": len(snap.cards),
                 "imageCards": sum(1 for c in snap.cards if c.has_image),
                 "page": snap.page(),
                 "stopVisible": snap.stop_visible,
                 "roundCardHashes": sorted(c.sha for c in new_cards(
                     snap, record.get("baselineCardHashes") or []))}
        self.run_state.setdefault("screenshotPages", {})[tag] = dict(extra, at=now_iso())
        self._save()
        self._screenshot(tag, round_id=round_id, extra_binding=extra)
        return extra

    def _pre_approve_check(self, pending):
        """Refuse to commit an approval whose page no longer matches the capture."""
        binding = (pending or {}).get("runBinding") or {}
        expected = set(binding.get("cardHashes") or [])
        if not expected:
            return None
        tag = (pending or {}).get("tag") or "screenshot"
        snap = self.device.snapshot("approve-" + tag)
        problems = []
        if set(snap.card_hashes()) != expected:
            problems.append("card set differs from the captured page")
        if binding.get("cardCount") is not None and binding["cardCount"] != len(snap.cards):
            problems.append("card count %r != %d"
                            % (binding["cardCount"], len(snap.cards)))
        if binding.get("imageCards") is not None \
                and binding["imageCards"] != sum(1 for c in snap.cards if c.has_image):
            problems.append("card image count %r != %d"
                            % (binding["imageCards"],
                               sum(1 for c in snap.cards if c.has_image)))
        if problems:
            raise DeviceError("approval refused: the current page no longer matches the "
                              "screenshot capture: %s" % "; ".join(problems))
        return None

    def _round_fixture_rows(self, record):
        """Rows the controlled server bound to this round (tool request + follow-up)."""
        check = record.get("fixtureRequest") or {}
        index = check.get("index")
        rows = self.fixture.rows()
        if not isinstance(index, int) or not 0 <= index < len(rows):
            return []
        out = [{"index": index, "row": rows[index]}]
        nxt = index + 1
        if nxt < len(rows) and rows[nxt].get("followup") \
                and rows[nxt].get("mode") == record.get("mode"):
            out.append({"index": nxt, "row": rows[nxt]})
        return out

    def _await_round_fixture_rows(self, tag, record, expected=2, timeout=None):
        """Wait (bounded) for the follow-up request row of THIS round to arrive.

        A real tool request returns before the tool has executed; the app then sends the
        follow-up request.  Reading the log immediately after the send therefore cannot
        require both rows yet, and a missing row is a timeout (never a pass).  Each loop
        performs a real observation so the file-backed world advances exactly like the
        app polling the device.
        """
        timeout = float(self._cfg("fixtureFollowupSeconds")
                        if timeout is None else timeout)
        interval = float(self._cfg("pollSeconds"))
        deadline = time.time() + timeout
        history = []
        rows = self._round_fixture_rows(record)
        while len(rows) < expected and time.time() < deadline:
            self.device.snapshot("%s-wait-%02d" % (tag, len(history)))
            rows = self._round_fixture_rows(record)
            history.append({"at": now_iso(), "rows": len(rows),
                            "indices": [item["index"] for item in rows],
                            "serials": [item["row"].get("serial") for item in rows]})
            if len(rows) >= expected:
                break
            self.device.sleep(interval)
        return rows, {"timeoutSeconds": timeout, "polls": len(history),
                      "history": history[-8:]}

    def _check_fixture_metadata(self, rows):
        """Typed derived metadata only; never request/response bodies."""
        problems = []
        forbidden = list(INTERRUPT_CONTRACT["forbiddenFixtureFields"])
        for item in rows:
            row = item["row"]
            leaked = [key for key in forbidden if key in row]
            if leaked:
                problems.append("fixture row %d carries payload fields: %r"
                                % (item["index"], leaked))
            if not isinstance(row.get("responseBytes"), int) or row["responseBytes"] <= 0:
                problems.append("fixture row %d lacks a positive responseBytes" % item["index"])
            digest = str(row.get("responseSha256") or "")
            if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
                problems.append("fixture row %d lacks a 64-hex responseSha256" % item["index"])
        return problems

    # ---------------------------------------------------------------- screenshots
    def _require_approved_screenshot(self, tag, round_id, not_before=None):
        entry = (self.run_state.get("screenshots") or {}).get(tag)
        if not isinstance(entry, dict):
            raise DeviceError("no approved screenshot %r exists for round %r"
                              % (tag, round_id))
        problems = []
        binding = entry.get("runBinding") or {}
        if binding.get("roundId") != round_id:
            problems.append("screenshot round binding %r != %r"
                            % (binding.get("roundId"), round_id))
        if binding.get("identitySha256") != self.identity["identitySha256"]:
            problems.append("screenshot run identity differs from this run")
        if binding.get("apkSha256") != self.device.installed_apk_verified:
            problems.append("screenshot APK %r != verified APK %r"
                            % (binding.get("apkSha256"), self.device.installed_apk_verified))
        path = entry.get("path")
        if not path or not os.path.isfile(path):
            problems.append("approved screenshot file is missing")
        else:
            digest = _sha_file(path)
            if digest != entry.get("sha256"):
                problems.append("approved screenshot bytes changed on disk")
        if not_before and path and os.path.isfile(path):
            captured = _ts(entry.get("at"))
            terminal = _ts(not_before)
            if captured is None or terminal is None or captured < terminal:
                problems.append("screenshot %r predates the terminal observation %r"
                                % (entry.get("at"), not_before))
        if problems:
            raise DeviceError("screenshot %r cannot prove round %r: %s"
                              % (tag, round_id, "; ".join(problems)))
        return entry

    def _record_round_summary(self, round_id):
        record = self._round_record(round_id) or {}
        return {"roundId": round_id, "caseId": record.get("caseId"),
                "scenario": record.get("scenario"), "mode": record.get("mode"),
                "roundIndex": record.get("roundIndex"),
                "sessionPath": (record.get("session") or {}).get("path"),
                "sessionSha256": (record.get("session") or {}).get("sha256"),
                "caseIdPersisted": record.get("caseId") in self.device.state.load_sends()}


class CaseC(ExtraCase):
    """C (early stage): the stream is cut before the tool calls complete.

    The archived real interrupt session supports exactly this stage: empty toolCall
    arguments, no toolResult, no assistant final.  The case records a narrow
    transport-truncation observation and exits with OPEN_EARLY_TRUNCATION (non-zero):
    it can never PASS and cannot close the original tool-started / image-kept /
    cancel-recovery items, which are collected by CaseCTools.
    """

    def __init__(self, config, device, tag=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        super().__init__("C-disconnect-early", config, device, tag, "case-c",
                         variant=None, resume=resume, transport_kind=transport_kind)
        self.phases = (("C1-preflight", self.c_preflight),
                       ("C2-reset-empty", self.c_reset),
                       ("C3-send-interrupt", self.c_send),
                       ("C4-observe-terminal", self.c_observe),
                       ("C5-screenshot-terminal", self.c_screenshot),
                       ("C6-accept-early-open", self.c_accept),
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
            raise GateBlocked(["case-c requires fixtureRequestLog so the server-side "
                               "truncation metadata can be bound to this round"])
        record = self._send_mode("C3", "interrupt",
                                 self.cfg.get("promptInterrupt", "C1R2 interrupt"))
        rows = self._round_fixture_rows(record)
        problems = []
        if not rows:
            problems.append("no fixture request row is bound to this round")
        if rows and rows[0]["row"].get("followup"):
            problems.append("the early-truncation row must be the tool request (followup=false)")
        if len(rows) > 1:
            problems.append("an early-truncated round must not have a follow-up request row")
        problems.extend(self._check_fixture_metadata(rows))
        row = rows[0]["row"] if rows else {}
        disconnect = {"serial": row.get("serial"),
                      "fixtureIndex": rows[0]["index"] if rows else None,
                      "deliberateDisconnect": row.get("deliberateDisconnect"),
                      "responseEndsDone": row.get("responseEndsDone"),
                      "responseBytes": row.get("responseBytes"),
                      "responseSha256": row.get("responseSha256"),
                      "responseTruncated": row.get("responseTruncated")}
        if row and row.get("deliberateDisconnect") is not True:
            problems.append("fixture row is not marked deliberateDisconnect=true")
        if row and row.get("responseEndsDone") is not False:
            problems.append("fixture row does not prove the response ended before the end marker")
        self.run_state["disconnect"] = disconnect
        self.run_state["earlyRoundId"] = record["roundId"]
        self._save()
        if problems:
            raise GateBlocked(problems)
        return {"sent": True, "roundId": record["roundId"], "stage": "early",
                "serial": disconnect["serial"]}

    def c_observe(self):
        record = self._require_round(self.run_state.get("earlyRoundId"))
        snap, history, stable = self._await_terminal(
            "C4", "interrupt", record,
            timeout=float(self._cfg("disconnectSettleSeconds")))
        self._record_terminal("interrupt", snap, stable, history)
        self._save()
        return {"settled": True, "cards": len(new_cards(snap, record["baselineCardHashes"])),
                "consecutive": stable["consecutive"]}

    def c_screenshot(self):
        tag = "C-disconnect-early-terminal"
        if tag in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot_bound(tag, self.run_state["earlyRoundId"])

    def c_accept(self):
        round_id = self.run_state.get("earlyRoundId")
        record = self._require_round(round_id)
        observed = self._stored_terminal("interrupt")
        entry = self._require_approved_screenshot("C-disconnect-early-terminal", round_id,
                                                  not_before=observed.get("observedAt"))
        snap, history, stable = self._reobserve(
            "C6", record, "interrupt", float(self._cfg("pauseReobserveSeconds")),
            stored_key="interrupt", bound=(entry.get("runBinding") or {}))
        binding = self._bind("C6", record)
        self._remember_binding(round_id, binding)
        verdict = verify_early_truncation(
            snap, record["baselineCardHashes"], binding,
            self.run_state.get("disconnect") or {}, stable,
            baseline_cards=record.get("baselineCards"), round_info=record)
        self.run_state.setdefault("verdicts", {})[round_id] = verdict.to_dict()
        self.run_state.setdefault("screenshotsUsed", {})[round_id] = {
            "tag": "C-disconnect-early-terminal", "sha256": entry.get("sha256")}
        self._save()
        if verdict.status == "OPEN_EARLY_TRUNCATION":
            # non-pass exit: the original tool-started / image / cancel items stay OPEN
            return {"status": "OPEN_EARLY_TRUNCATION", "stage": "early",
                    "verdict": verdict.status, "reasons": verdict.reasons,
                    "openItems": ["tool_started", "image_kept", "cancel_recovery"],
                    "note": "narrow transport observation only; see case-c-tools"}
        raise DeviceError("early-truncation target gate rejected: %s reasons=%r"
                          % (verdict.status, verdict.reasons))

    def c_evidence(self):
        mem = self.device.meminfo("C7-mem")
        ime_after = self._ime("C7")
        baseline = self.run_state.get("imeBaseline")
        self.run_state["evidence"] = {"memory": mem, "imeBefore": baseline, "imeAfter": ime_after,
                                      "process": self._process_snapshot("C7"),
                                      "disconnect": self.run_state.get("disconnect")}
        self._save()
        return {"memoryPssKb": mem.get("totalPssKb")}

    def _ime(self, tag):
        try:
            return self.device._adb(tag + "-ime",
                                    ["shell", "settings", "get", "secure",
                                     "default_input_method"], allow_fail=True).text().strip()
        except Exception:  # noqa: BLE001 - evidence only
            return None


class CaseCTools(ExtraCase):
    """C (tool-started stage): the tools completed (FINAL + image rendered) and only the
    follow-up answer was cut before the assistant final.

    This is the only interrupt stage that may PASS, and it keeps the original
    expectations: three labelled/terminal/FINAL/image-bearing cards bound to this
    round's own tool calls and tool results, no assistant final, deliberate-disconnect
    metadata on the follow-up request, a stable observation, a reviewed screenshot, and
    a same-session follow-up success round with the old cards preserved.
    """

    def __init__(self, config, device, tag=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        super().__init__("C-disconnect-tools", config, device, tag, "case-c-tools",
                         variant=None, resume=resume, transport_kind=transport_kind)
        self.phases = (("K1-preflight", self.k_preflight),
                       ("K2-reset-empty", self.k_reset),
                       ("K3-send-interrupt-tools", self.k_send),
                       ("K4-observe-terminal", self.k_observe),
                       ("K5-screenshot-terminal", self.k_screenshot),
                       ("K6-accept-tool-started", self.k_accept),
                       ("K7-send-success-round2", self.k_round_two_send),
                       ("K8-observe-round2", self.k_round_two_observe),
                       ("K9-screenshot-round2", self.k_round_two_screenshot),
                       ("K10-accept-round2", self.k_round_two_accept),
                       ("K11-evidence", self.k_evidence))

    def k_preflight(self):
        return self._preflight("K1")

    def k_reset(self):
        snap = self._reset_empty_session("K2")
        self.run_state["baselineK"] = sorted(snap.card_hashes())
        self._save()
        return {"page": snap.page(), "cards": 0, "composerEmpty": True}

    def k_send(self):
        if not self.cfg.get("fixtureRequestLog"):
            raise GateBlocked(["case-c-tools requires fixtureRequestLog so the follow-up "
                               "truncation metadata can be bound to this round"])
        record = self._send_mode(
            "K3", "interrupt-tools",
            self.cfg.get("promptInterruptTools", "C1R2 interrupt-tools"))
        rows, wait = self._await_round_fixture_rows("K3", record, expected=2)
        problems = list(self._check_fixture_metadata(rows))
        if len(rows) != 2:
            problems.append("the bound follow-up request row did not arrive within %.1fs "
                            "(%d observed row(s), %d poll(s)); a missing follow-up is a "
                            "timeout, never a pass"
                            % (float(wait["timeoutSeconds"]), len(rows), wait["polls"]))
        first = rows[0]["row"] if len(rows) >= 1 else {}
        follow = rows[1]["row"] if len(rows) >= 2 else {}
        if first and first.get("followup") is not False:
            problems.append("the first bound row must be the tool request (followup=false)")
        if first and first.get("responseEndsDone") is not True:
            problems.append("the tool request response must have ended normally")
        if follow and follow.get("followup") is not True:
            problems.append("the second row must be the follow-up request (followup=true)")
        if follow and follow.get("deliberateDisconnect") is not True:
            problems.append("the follow-up row is not marked deliberateDisconnect=true")
        if follow and follow.get("responseEndsDone") is not False:
            problems.append("the follow-up row does not prove it ended before the end marker")
        if follow and follow.get("mode") != record.get("mode"):
            problems.append("the follow-up row mode %r != round mode %r"
                            % (follow.get("mode"), record.get("mode")))
        if first and follow:
            first_serial, follow_serial = first.get("serial"), follow.get("serial")
            if not (isinstance(first_serial, int) and first_serial > 0
                    and follow_serial == first_serial + 1):
                problems.append("the tool request and the follow-up must be two distinct "
                                "HTTP requests with consecutive serials, got %r/%r"
                                % (first_serial, follow_serial))
            if rows[0]["index"] + 1 != rows[1]["index"]:
                problems.append("the follow-up row is not the immediately next logged "
                                "request (indices %r)" % ([item["index"] for item in rows],))
            first_at, follow_at = first.get("at"), follow.get("at")
            if not (isinstance(first_at, int) and isinstance(follow_at, int)
                    and follow_at >= first_at):
                problems.append("the follow-up row time %r is not after the tool request "
                                "row time %r (append order/time boundary)"
                                % (follow_at, first_at))
            row_ids = follow.get("toolIds")
            if not (isinstance(row_ids, list) and len(row_ids) == 3
                    and len(set(str(x) for x in row_ids)) == 3 and all(row_ids)):
                problems.append("the follow-up row must list exactly this round's three "
                                "returned tool ids, got %r" % (row_ids,))
        metadata = {
            "toolRequest": {"serial": first.get("serial"),
                            "fixtureIndex": rows[0]["index"] if len(rows) >= 1 else None,
                            "at": first.get("at"),
                            "mode": first.get("mode"),
                            "followup": first.get("followup"),
                            "responseEndsDone": first.get("responseEndsDone"),
                            "deliberateDisconnect": first.get("deliberateDisconnect")},
            "followup": {"serial": follow.get("serial"),
                         "fixtureIndex": rows[1]["index"] if len(rows) >= 2 else None,
                         "at": follow.get("at"),
                         "mode": follow.get("mode"),
                         "followup": follow.get("followup"),
                         "toolIds": follow.get("toolIds"),
                         "deliberateDisconnect": follow.get("deliberateDisconnect"),
                         "responseEndsDone": follow.get("responseEndsDone"),
                         "responseBytes": follow.get("responseBytes"),
                         "responseSha256": follow.get("responseSha256")},
        }
        self.run_state["disconnectTools"] = metadata
        self.run_state["toolsRoundId"] = record["roundId"]
        self.run_state["fixtureWait"] = wait
        self._save()
        if problems:
            raise GateBlocked(problems)
        return {"sent": True, "roundId": record["roundId"], "stage": "tool_started",
                "rows": len(rows), "waitedPolls": wait["polls"],
                "serials": [first.get("serial"), follow.get("serial")]}

    def k_observe(self):
        record = self._require_round(self.run_state.get("toolsRoundId"))
        snap, history, stable = self._await_terminal(
            "K4", "interrupt-tools", record,
            timeout=float(self._cfg("disconnectSettleSeconds")))
        self._record_terminal(record["roundId"], snap, stable, history)
        self._save()
        return {"settled": True,
                "cards": len(new_cards(snap, record["baselineCardHashes"])),
                "consecutive": stable["consecutive"]}

    def k_screenshot(self):
        tag = "C-tools-terminal"
        if tag in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot_bound(tag, self.run_state["toolsRoundId"])

    def k_accept(self):
        round_id = self.run_state.get("toolsRoundId")
        record = self._require_round(round_id)
        observed = self._stored_terminal(round_id)
        entry = self._require_approved_screenshot("C-tools-terminal", round_id,
                                                  not_before=observed.get("observedAt"))
        snap, history, stable = self._reobserve(
            "K6", record, "interrupt-tools", float(self._cfg("pauseReobserveSeconds")),
            bound=(entry.get("runBinding") or {}))
        binding = self._bind("K6", record)
        self._remember_binding(round_id, binding)
        verdict = verify_tool_started_truncation(
            snap, record["baselineCardHashes"], binding,
            self.run_state.get("disconnectTools") or {}, stable,
            baseline_cards=record.get("baselineCards"), round_info=record)
        self.run_state.setdefault("verdicts", {})[round_id] = verdict.to_dict()
        self.run_state.setdefault("screenshotsUsed", {})[round_id] = {
            "tag": "C-tools-terminal", "sha256": entry.get("sha256")}
        self._save()
        if not verdict.ok:
            raise DeviceError("tool-started truncation target gate rejected: %s reasons=%r"
                              % (verdict.status, verdict.reasons))
        return {"verdict": verdict.status, "stage": "tool_started",
                "checks": verdict.checks}

    def k_round_two_send(self):
        record = self._send_mode("K7", "success",
                                 self.cfg.get("promptSuccess", "C1R2 success"))
        self.run_state["roundTwoId"] = record["roundId"]
        self._save()
        return {"sent": True, "roundId": record["roundId"],
                "baselineCards": len(record.get("baselineCards") or [])}

    def k_round_two_observe(self):
        record = self._require_round(self.run_state.get("roundTwoId"))
        snap, history, stable = self._await_terminal(
            "K8", "success", record, timeout=float(self._cfg("modeTimeoutSeconds")))
        self._record_terminal(record["roundId"], snap, stable, history)
        self._save()
        return {"settled": True, "cards": len(new_cards(snap, record["baselineCardHashes"]))}

    def k_round_two_screenshot(self):
        tag = "C-tools-round2-terminal"
        if tag in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot_bound(tag, self.run_state["roundTwoId"])

    def k_round_two_accept(self):
        round_id = self.run_state.get("roundTwoId")
        record = self._require_round(round_id)
        observed = self._stored_terminal(round_id)
        entry = self._require_approved_screenshot("C-tools-round2-terminal", round_id,
                                                  not_before=observed.get("observedAt"))
        snap, history, stable = self._reobserve(
            "K10", record, "success", float(self._cfg("pauseReobserveSeconds")),
            bound=(entry.get("runBinding") or {}))
        binding = self._bind("K10", record)
        self._remember_binding(round_id, binding)
        verdict = verify_round("success", snap, record["baselineCardHashes"], binding,
                               baseline_cards=record.get("baselineCards"), round_info=record)
        tools_round = self.run_state.get("toolsRoundId")
        old_ids = set(((self.run_state.get("bindings") or {}).get(tools_round) or {})
                      .get("toolIds") or [])
        new_ids = set(t.get("id") for t in (binding.get("toolCalls") or []) if t.get("id"))
        ids_disjoint = bool(old_ids) and bool(new_ids) and not (old_ids & new_ids)
        old_hashes = set(record["baselineCardHashes"])
        problems = []
        if not verdict.ok:
            problems.append("round-2 acceptance failed: %s %r"
                            % (verdict.status, verdict.reasons))
        if not ids_disjoint:
            problems.append("round-2 tool ids overlap or miss the tool-started round")
        if not old_hashes.issubset(snap.card_hashes()):
            problems.append("tool-started cards disappeared after round 2")
        self.run_state.setdefault("verdicts", {})[round_id] = verdict.to_dict()
        self.run_state.setdefault("screenshotsUsed", {})[round_id] = {
            "tag": "C-tools-round2-terminal", "sha256": entry.get("sha256")}
        self.run_state["roundTwo"] = {
            "verdict": verdict.status, "idsDisjoint": ids_disjoint,
            "cardsNow": len(snap.cards),
            "oldToolStartedCardsKept": old_hashes.issubset(snap.card_hashes()),
            "toolStartedIds": sorted(old_ids), "roundTwoIds": sorted(new_ids)}
        self._save()
        if problems:
            raise DeviceError("round-2 terminal verification failed: " + "; ".join(problems))
        return {"verdict": verdict.status, "cardsNow": len(snap.cards)}

    def k_evidence(self):
        mem = self.device.meminfo("K11-mem")
        keyboard = self.device.keyboard_state("K11-keyboard")
        ime_after = self._ime("K11")
        baseline = self.run_state.get("imeBaseline")
        rounds = [self._record_round_summary(round_id) for round_id in
                  (self.run_state.get("toolsRoundId"), self.run_state.get("roundTwoId"))
                  if round_id]
        self.run_state["evidence"] = {"memory": mem, "keyboard": keyboard,
                                      "imeBefore": baseline, "imeAfter": ime_after,
                                      "process": self._process_snapshot("K11"),
                                      "rounds": rounds,
                                      "disconnectTools": self.run_state.get("disconnectTools")}
        self._save()
        if baseline is not None and ime_after != baseline:
            raise DeviceError("input method changed %r -> %r" % (baseline, ime_after))
        return {"memoryPssKb": mem.get("totalPssKb"), "imeUnchanged": True}

    def _ime(self, tag):
        try:
            return self.device._adb(tag + "-ime",
                                    ["shell", "settings", "get", "secure",
                                     "default_input_method"], allow_fail=True).text().strip()
        except Exception:  # noqa: BLE001 - evidence only
            return None


class CaseD(ExtraCase):
    """D: background -> foreground, prove the same session/cards, then a clean new round."""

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
                       ("D7-screenshot-resumed", self.d_screenshot),
                       ("D8-accept-resumed", self.d_accept_resumed),
                       ("D9-new-round", self.d_new_round),
                       ("D10-screenshot-round2", self.d_round_two_screenshot),
                       ("D11-accept-round2", self.d_accept_round_two),
                       ("D12-evidence", self.d_evidence))

    def d_preflight(self):
        return self._preflight("D1")

    def d_reset(self):
        snap = self._reset_empty_session("D2")
        self.run_state["baselineD"] = sorted(snap.card_hashes())
        self._save()
        return {"page": snap.page(), "cards": 0}

    def d_success(self):
        record = self._send_mode("D3", "success",
                                 self.cfg.get("promptSuccess", "C1R2 success"))
        self.run_state["roundOneId"] = record["roundId"]
        accepted = self._accept("D3", "success", record,
                                timeout=float(self._cfg("modeTimeoutSeconds")))
        return accepted

    def d_prebg(self):
        record = self._require_round(self.run_state.get("roundOneId"))
        snap = self.device.snapshot("D4-prebackground")
        if snap.stop_visible or snap.page() != "chat":
            raise DeviceError("chat page is not idle before backgrounding")
        binding = self._bind("D4", record)
        self._remember_binding(record["roundId"], binding)
        if binding.get("error"):
            raise DeviceError("round-1 session binding failed before backgrounding: %s"
                              % binding.get("error"))
        self.run_state["preBackground"] = {
            "hashes": sorted(snap.card_hashes()),
            "cards": [c.to_dict() for c in snap.cards],
            "binding": {"path": binding.get("sessionPath"), "sha256": binding.get("sessionSha256"),
                        "toolIds": [t.get("id") for t in binding.get("toolCalls") or []]},
            "process": self._process_snapshot("D4"),
            "at": now_iso()}
        self._save()
        return {"cards": len(snap.cards), "hashes": sorted(snap.card_hashes())}

    def d_background(self):
        # The exact foreground package is re-verified immediately before the only input
        # of this phase (the HOME key); any other foreground window aborts with zero input.
        try:
            current = self.device.assert_foreground("D5-before-home")
        except DeviceError as exc:
            raise GateBlocked(["D5: the exact foreground package could not be confirmed "
                               "immediately before the HOME input; zero input sent: %s" % exc])
        if current.get("package") != self.device.package:
            raise GateBlocked(["D5: foreground package %r is not the exact package %r; "
                               "zero input sent" % (current.get("package"), self.device.package)])
        self.device._adb("D5-home", ["shell", "input", "keyevent", "3"])
        self.device.sleep(float(self._cfg("backgroundSettleSeconds")))
        after = self.device.focus("D5-focus")
        rec = {"before": current, "after": after, "at": now_iso(),
               "process": self._process_snapshot("D5")}
        self.run_state["background"] = rec
        self._save()
        if after.get("package") == self.device.package:
            raise DeviceError("app is still the foreground package after HOME; "
                              "cannot prove a real background transition")
        return {"backgroundPackage": after.get("package")}

    def d_foreground(self):
        pre = self.run_state.get("preBackground") or {}
        pre_hashes = set(pre.get("hashes") or [])
        self.device._adb("D6-start", ["shell", "am", "start", "-n",
                                      self.device.package + "/" + MAIN_ACTIVITY])
        self.device.sleep(float(self._cfg("launchSettleSeconds")))
        current = self.device.assert_foreground("D6-focus")
        deadline = time.time() + float(self._cfg("resumeUiSeconds"))
        previous = None
        consecutive = 0
        snap = None
        while time.time() < deadline:
            snap = self.device.snapshot("D6-poll")
            ready = (snap.page() == "chat" and not snap.stop_visible
                     and pre_hashes.issubset(snap.card_hashes()))
            if ready and previous == frozenset(snap.card_hashes()):
                consecutive += 1
            else:
                consecutive = 0
            if ready and consecutive >= int(self._cfg("stablePolls")) - 1:
                break
            previous = frozenset(snap.card_hashes()) if ready else None
            self.device.sleep(float(self._cfg("pollSeconds")))
        else:
            raise DeviceError("D6: the resumed page did not stably show the pre-background "
                              "cards within %.0fs; the last snapshot is not accepted"
                              % float(self._cfg("resumeUiSeconds")))
        record = self._require_round(self.run_state.get("roundOneId"))
        binding = self._bind("D6", record)
        self._remember_binding(record["roundId"], binding)
        if binding.get("error"):
            raise DeviceError("round-1 session binding failed after resume: %s"
                              % binding.get("error"))
        problems = []
        if binding.get("sessionPath") != (pre.get("binding") or {}).get("path"):
            problems.append("the resumed session path differs from the pre-background session")
        if binding.get("sessionSha256") != (pre.get("binding") or {}).get("sha256"):
            problems.append("the resumed session file changed across the background cycle")
        duplicates = len(snap.cards) - len(set(snap.card_hashes()))
        if duplicates:
            problems.append("duplicate card hashes after resume: %d" % duplicates)
        restored = {c.get("descSha256") for c in pre.get("cards") or [] if c.get("descSha256")}
        current_hashes = set(snap.card_hashes())
        lost = sorted(sha for sha in restored if sha not in current_hashes)
        if lost:
            problems.append("pre-background card content changed: %d card(s)" % len(lost))
        rec = {"foreground": current, "cards": len(snap.cards),
               "hashes": sorted(snap.card_hashes()),
               "preHashesSubset": pre_hashes.issubset(current_hashes),
               "duplicates": duplicates, "sessionPath": binding.get("sessionPath"),
               "sessionSha256": binding.get("sessionSha256"),
               "process": self._process_snapshot("D6")}
        self.run_state["resumed"] = rec
        self._save()
        if problems:
            raise DeviceError("D6 resume verification failed: " + "; ".join(problems))
        return {"cards": len(snap.cards), "duplicates": duplicates}

    def d_screenshot(self):
        tag = "D-resumed-terminal"
        if tag in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot_bound(tag, self.run_state["roundOneId"])

    def d_accept_resumed(self):
        round_id = self.run_state.get("roundOneId")
        record = self._require_round(round_id)
        pre = self.run_state.get("preBackground") or {}
        pre_hashes = set(pre.get("hashes") or [])
        entry = self._require_approved_screenshot("D-resumed-terminal", round_id,
                                                  not_before=pre.get("at"))
        snap, history, stable = self._stable_page(
            "D8", float(self._cfg("pauseReobserveSeconds")),
            lambda s: s.page() == "chat" and not s.stop_visible
            and pre_hashes.issubset(s.card_hashes()))
        binding = self._bind("D8", record)
        if binding.get("error"):
            raise DeviceError("D8: round-1 session binding failed after the pause: %s"
                              % binding.get("error"))
        bound = entry.get("runBinding") or {}
        problems = []
        if pre_hashes and not pre_hashes.issubset(snap.card_hashes()):
            problems.append("pre-background cards disappeared after the resumed pause")
        if len(snap.cards) != len(set(snap.card_hashes())):
            problems.append("duplicate card hashes after the resumed pause")
        if bound.get("cardHashes") and set(bound["cardHashes"]) != set(snap.card_hashes()):
            problems.append("the approved screenshot was bound to a different card set")
        if binding.get("sessionPath") != (pre.get("binding") or {}).get("path"):
            problems.append("the resumed session path differs from the pre-background session")
        if binding.get("sessionSha256") != (pre.get("binding") or {}).get("sha256"):
            problems.append("the resumed session file changed across the background cycle")
        self.run_state.setdefault("screenshotsUsed", {})[round_id] = {
            "tag": "D-resumed-terminal", "sha256": entry.get("sha256"),
            "cardHashes": bound.get("cardHashes")}
        self._save()
        if problems:
            raise DeviceError("D8 resumed-state verification failed: " + "; ".join(problems))
        return {"approved": True, "sha256": entry.get("sha256"),
                "cards": len(snap.cards), "consecutive": stable["consecutive"]}

    def d_new_round(self):
        record = self._send_mode("D9", "success",
                                 self.cfg.get("promptSuccess", "C1R2 success"))
        self.run_state["roundTwoId"] = record["roundId"]
        accepted = self._accept("D9", "success", record,
                                timeout=float(self._cfg("modeTimeoutSeconds")))
        snap, history, stable = self._await_terminal(
            "D9-observed", "success", record,
            timeout=float(self._cfg("pauseReobserveSeconds")))
        self._record_terminal(record["roundId"], snap, stable, history)
        self._save()
        return accepted

    def d_round_two_screenshot(self):
        tag = "D-round2-terminal"
        if tag in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot_bound(tag, self.run_state["roundTwoId"])

    def d_accept_round_two(self):
        round_id = self.run_state.get("roundTwoId")
        record = self._require_round(round_id)
        observed = self._stored_terminal(round_id)
        entry = self._require_approved_screenshot("D-round2-terminal", round_id,
                                                  not_before=observed.get("observedAt"))
        snap, history, stable = self._reobserve(
            "D11", record, "success", float(self._cfg("pauseReobserveSeconds")),
            bound=(entry.get("runBinding") or {}))
        binding = self._bind("D11", record)
        self._remember_binding(round_id, binding)
        verdict = verify_round("success", snap, record["baselineCardHashes"], binding,
                               baseline_cards=record.get("baselineCards"), round_info=record)
        pre = self.run_state.get("preBackground") or {}
        old_hashes = set(pre.get("hashes") or [])
        old_ids = set((pre.get("binding") or {}).get("toolIds") or [])
        new_ids = set(t.get("id") for t in (binding.get("toolCalls") or []) if t.get("id"))
        problems = []
        if not old_hashes.issubset(snap.card_hashes()):
            problems.append("pre-background cards disappeared after round 2")
        if snap.card_hashes() and len(snap.cards) < len(old_hashes) + 3:
            problems.append("expected old cards + 3 new cards, got %d total" % len(snap.cards))
        if old_ids & new_ids:
            problems.append("round-2 tool ids overlap the pre-background round: %r"
                            % sorted(old_ids & new_ids))
        if not verdict.ok:
            problems.append("round-2 acceptance failed: %s %r"
                            % (verdict.status, verdict.reasons))
        self.run_state.setdefault("verdicts", {})[round_id] = verdict.to_dict()
        self.run_state.setdefault("screenshotsUsed", {})[round_id] = {
            "tag": "D-round2-terminal", "sha256": entry.get("sha256")}
        self.run_state["roundTwo"] = {"verdict": verdict.status,
                                      "idsDisjoint": not (old_ids & new_ids),
                                      "cardsNow": len(snap.cards)}
        self._save()
        if problems:
            raise DeviceError("D11 round-2 terminal verification failed: " + "; ".join(problems))
        return {"verdict": verdict.status, "cardsNow": len(snap.cards)}

    def d_evidence(self):
        mem = self.device.meminfo("D12-mem")
        keyboard = self.device.keyboard_state("D12-keyboard")
        ime_after = self._ime("D12")
        baseline = self.run_state.get("imeBaseline")
        rounds = [self._record_round_summary(round_id) for round_id in
                  (self.run_state.get("roundOneId"), self.run_state.get("roundTwoId"))
                  if round_id]
        self.run_state["evidence"] = {"memory": mem, "keyboard": keyboard,
                                      "imeBefore": baseline, "imeAfter": ime_after,
                                      "processAfter": self._process_snapshot("D12"),
                                      "rounds": rounds}
        self._save()
        if baseline is not None and ime_after != baseline:
            raise DeviceError("input method changed %r -> %r" % (baseline, ime_after))
        return {"memoryPssKb": mem.get("totalPssKb"), "imeUnchanged": True}

    def _ime(self, tag):
        try:
            return self.device._adb(tag + "-ime",
                                    ["shell", "settings", "get", "secure",
                                     "default_input_method"], allow_fail=True).text().strip()
        except Exception:  # noqa: BLE001 - evidence only
            return None


class CaseE(ExtraCase):
    """E: engine stop/restart proves new process identity; round isolation is checked
    separately.  This case does NOT prove that the device rejects late old-generation
    frames - that stays UNKNOWN unless the device itself supplies the late frame."""

    def __init__(self, config, device, tag=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        super().__init__("E-old-generation", config, device, tag, "case-e",
                         variant=None, resume=resume, transport_kind=transport_kind)
        self.phases = (("E1-preflight", self.e_preflight),
                       ("E2-reset-empty", self.e_reset),
                       ("E3-round-one", self.e_round_one),
                       ("E4-engine-cycle", self.e_cycle),
                       ("E5-round-two", self.e_round_two),
                       ("E6-screenshot-round2", self.e_round_two_screenshot),
                       ("E7-accept-round2", self.e_accept_round_two),
                       ("E8-evidence", self.e_evidence))

    def e_preflight(self):
        return self._preflight("E1")

    def e_reset(self):
        snap = self._reset_empty_session("E2")
        self.run_state["baselineE"] = sorted(snap.card_hashes())
        self._save()
        return {"page": snap.page(), "cards": 0}

    def e_round_one(self):
        record = self._send_mode("E3", "success",
                                 self.cfg.get("promptSuccess", "C1R2 success"))
        self.run_state["roundOneId"] = record["roundId"]
        accepted = self._accept("E3", "success", record,
                                timeout=float(self._cfg("modeTimeoutSeconds")))
        binding = self._bind("E3", record)
        self._remember_binding(record["roundId"], binding)
        process = self._require_engine_identity("E3", "E3")
        snap = self.device.snapshot("E3-after")
        rec = {"accepted": accepted, "hashes": sorted(snap.card_hashes()),
               "toolIds": [t.get("id") for t in (binding.get("toolCalls") or [])],
               "process": process, "sessionPath": binding.get("sessionPath"),
               "sessionSha256": binding.get("sessionSha256")}
        self.run_state["roundOne"] = rec
        self.run_state["engineBefore"] = process.get("engine")
        self._save()
        return {"cards": len(rec["hashes"]), "enginePid": process["engine"]["pid"]}

    def _engine_page(self, tag):
        self.device.tap_nav(tag + "-nav-engine", L.ENGINE_NAV)
        snap = self.device.snapshot(tag + "-page")
        if snap.page() != "engine":
            raise DeviceError("%s: engine page is %r" % (tag, snap.page()))
        return snap

    def _await_engine_state(self, tag, expect_running, timeout, previous_engine, phase,
                            watch_pids=(), require_old_dead=False):
        """Wait for UI text AND the full process identity picture to agree.

        For a stop, watch_pids names the old engine PID and the wait cannot succeed while
        that PID is still alive - even when ps no longer lists it as an App child
        (reparented processes are reported by the explicit /proc query).
        """
        interval = float(self._cfg("processPollSeconds"))
        deadline = time.time() + float(timeout)
        history = []
        ps_known = False
        text_seen = False
        old_alive_seen = []
        while time.time() < deadline:
            snap = self.device.snapshot(tag + "-poll")
            wanted_text = L.ENGINE_RUNNING_TEXT if expect_running else L.ENGINE_STOPPED_TEXT
            text_ok = any(wanted_text in d for d in snap.all_texts + snap.message_descs)
            text_seen = text_seen or text_ok
            process = self._process_snapshot(tag, watch_pids=watch_pids)
            ps_known = ps_known or bool(process.get("known"))
            watch = process.get("watched") or {}
            old_alive = [int(pid) for pid, info in watch.items() if info.get("alive")]
            if old_alive:
                old_alive_seen = old_alive
            engine = process.get("engine") if process.get("known") else None
            state_ok = bool(process.get("known")) and \
                ((engine is not None) == bool(expect_running))
            if require_old_dead and old_alive:
                state_ok = False
            history.append({"at": now_iso(), "textOk": bool(text_ok),
                            "psKnown": bool(process.get("known")),
                            "enginePid": (engine or {}).get("pid"),
                            "engineStart": (engine or {}).get("startTime"),
                            "oldPidsAlive": old_alive})
            if text_ok and state_ok:
                return snap, process, history
            self.device.sleep(interval)
        if not ps_known:
            raise GateBlocked(["%s: the device process table is unreadable, so engine "
                               "stop/start cannot be proven (page text alone is not proof)"
                               % phase])
        if require_old_dead and old_alive_seen:
            raise DeviceError("%s: the old engine PID(s) %r are still alive after the "
                              "expected stop (a reparented process still counts as alive); "
                              "page text alone is not accepted"
                              % (phase, old_alive_seen))
        raise DeviceError("%s: engine did not reach %r with the matching process state within "
                          "%.0fs (textSeen=%r); page text alone is not accepted"
                          % (phase, "running" if expect_running else "stopped",
                             float(timeout), text_seen))

    def e_cycle(self):
        before = self.run_state.get("engineBefore") or {}
        if not before.get("pid"):
            before = self._require_engine_identity("E4-before", "E4")["engine"]
        self._engine_page("E4")
        self.device.tap_engine_action("E4-stop", L.ENGINE_STOP)
        old_pid = int(before["pid"])
        stopped_snap, stopped_process, stopped_history = self._await_engine_state(
            "E4-stopped", False, float(self._cfg("engineStopSeconds")), before, "E4-stop",
            watch_pids=[old_pid], require_old_dead=True)
        before_app = ((self.run_state.get("roundOne") or {}).get("process") or {}).get("app") or {}
        engine_now = stopped_process.get("engine")
        watched = (stopped_process.get("watched") or {}).get(str(old_pid)) or {}
        problems = []
        if watched.get("alive"):
            problems.append("the pre-stop engine PID %d is still alive after stop "
                            "(ppid=%r reparented=%r)"
                            % (old_pid, watched.get("ppid"), watched.get("reparented")))
        if engine_now is not None:
            problems.append("an owned engine child process is still listed after stop: %r"
                            % (engine_now.get("pid"),))
        if before_app.get("pid") and stopped_process["app"]["pid"] != before_app["pid"]:
            problems.append("the App process pid changed across the stop (%r != %r)"
                            % (stopped_process["app"]["pid"], before_app["pid"]))
        self.run_state["engineStopped"] = {"snapshot": stopped_snap.to_dict(),
                                           "process": stopped_process,
                                           "oldPid": old_pid, "history": stopped_history[-6:]}
        self._save()
        if problems:
            raise DeviceError("E4-stop verification failed: " + "; ".join(problems))
        self.device.tap_engine_action("E4-start", L.ENGINE_START)
        started_snap, started_process, started_history = self._await_engine_state(
            "E4-started", True, float(self._cfg("engineStartSeconds")), before, "E4-start")
        new_engine = started_process.get("engine") or {}
        old_identity = (before.get("pid"), before.get("startTime"))
        new_identity = (new_engine.get("pid"), new_engine.get("startTime"))
        problems = []
        if new_identity == old_identity:
            problems.append("the restarted engine reuses the old identity (pid/starttime) %r"
                            % (old_identity,))
        if new_engine.get("pid") == old_pid and new_engine.get("startTime") == before.get("startTime"):
            problems.append("the restarted engine has both the old pid and the old start "
                            "identity")
        if not new_engine.get("startTime"):
            problems.append("the restarted engine start time is unreadable")
        if not new_engine.get("argv0"):
            problems.append("the restarted engine argv path is unreadable")
        if started_process["app"]["pid"] != stopped_process["app"]["pid"]:
            problems.append("the App process pid changed across the restart")
        self.run_state["engineStarted"] = {"snapshot": started_snap.to_dict(),
                                           "process": started_process,
                                           "history": started_history[-6:]}
        self.run_state["engineAfter"] = new_engine
        self._save()
        if problems:
            raise DeviceError("E4-start verification failed: " + "; ".join(problems))
        self.device.tap_nav("E4-nav-chat", L.CHAT_NAV)
        snap = self.device.snapshot("E4-chat")
        if snap.page() != "chat" or snap.stop_visible:
            raise DeviceError("did not return to an idle chat page after engine restart")
        return {"stopped": True, "started": True, "oldPid": old_pid,
                "newPid": new_engine.get("pid"), "stoppedText": True}

    def e_round_two(self):
        record = self._send_mode("E5", "success",
                                 self.cfg.get("promptSuccess", "C1R2 success"))
        self.run_state["roundTwoId"] = record["roundId"]
        accepted = self._accept("E5", "success", record,
                                timeout=float(self._cfg("modeTimeoutSeconds")))
        binding = self._bind("E5", record)
        self._remember_binding(record["roundId"], binding)
        snap, history, stable = self._await_terminal(
            "E5-observed", "success", record,
            timeout=float(self._cfg("pauseReobserveSeconds")))
        self._record_terminal(record["roundId"], snap, stable, history)
        old = self.run_state.get("roundOne") or {}
        old_hashes = set(old.get("hashes") or [])
        old_ids = set(t for t in (old.get("toolIds") or []) if t)
        new_ids = set(t.get("id") for t in (binding.get("toolCalls") or []) if t.get("id"))
        process = self._process_snapshot("E5")
        problems = []
        if not old_hashes.issubset(snap.card_hashes()):
            problems.append("round-1 cards disappeared after the engine cycle / round 2")
        if len(snap.cards) < len(old_hashes) + 3:
            problems.append("expected round-1 cards + 3 new cards, got %d total"
                            % len(snap.cards))
        if old_ids & new_ids:
            problems.append("round-2 tool ids overlap round 1: %r" % sorted(old_ids & new_ids))
        started = self.run_state.get("engineAfter") or {}
        if not process.get("known"):
            problems.append("engine process identity is unreadable before round 2")
        elif not process.get("engine"):
            problems.append("the restarted engine is not alive before round 2")
        else:
            current = process["engine"]
            changed = [key for key in ("pid", "startTime", "argv0")
                       if current.get(key) != started.get(key)]
            if changed:
                problems.append("the engine identity changed again before round 2 (%r): "
                                "current=%r expected=%r"
                                % (changed, {k: current.get(k) for k in changed},
                                   {k: started.get(k) for k in changed}))
        rec = {"accepted": accepted, "oldIds": sorted(old_ids), "newIds": sorted(new_ids),
               "idsDisjoint": not (old_ids & new_ids),
               "oldHashesStillPresent": old_hashes.issubset(snap.card_hashes()),
               "newHashes": sorted(h for h in snap.card_hashes() if h not in old_hashes),
               "cardsNow": len(snap.cards), "stopVisible": snap.stop_visible,
               "process": process}
        self.run_state["roundTwo"] = rec
        self._save()
        if problems:
            raise DeviceError("E5 round-2 verification failed: " + "; ".join(problems))
        return {"verdict": accepted.get("verdict"), "cardsNow": len(snap.cards),
                "newEnginePid": (process.get("engine") or {}).get("pid")}

    def e_round_two_screenshot(self):
        tag = "E-round2-terminal"
        if tag in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot_bound(tag, self.run_state["roundTwoId"])

    def e_accept_round_two(self):
        round_id = self.run_state.get("roundTwoId")
        record = self._require_round(round_id)
        observed = ((self.run_state.get("terminalObserved") or {}).get(round_id) or {})
        entry = self._require_approved_screenshot("E-round2-terminal", round_id,
                                                  not_before=observed.get("observedAt"))
        snap, history, stable = self._reobserve(
            "E7", record, "success", float(self._cfg("pauseReobserveSeconds")),
            bound=(entry.get("runBinding") or {}))
        binding = self._bind("E7", record)
        verdict = verify_round("success", snap, record["baselineCardHashes"], binding,
                               baseline_cards=record.get("baselineCards"), round_info=record)
        started = self.run_state.get("engineAfter") or {}
        process = self._process_snapshot("E7")
        problems = []
        if not verdict.ok:
            problems.append("round-2 acceptance failed: %s %r"
                            % (verdict.status, verdict.reasons))
        if not process.get("known"):
            problems.append("post-pause process identity is unknown: %s" % process.get("reason"))
        elif not process.get("engine"):
            problems.append("the restarted engine process is no longer alive after the pause")
        else:
            current = process["engine"]
            changed = [key for key in ("pid", "startTime", "argv0")
                       if current.get(key) != started.get(key)]
            if changed:
                problems.append("engine identity changed across the visual pause (%r): "
                                "current=%r expected=%r (a same-PID process with a new "
                                "start time or argv is a different process)"
                                % (changed, {k: current.get(k) for k in changed},
                                   {k: started.get(k) for k in changed}))
        if process.get("known") and process.get("app") and started.get("ppid") \
                and process["app"].get("pid") != started.get("ppid"):
            problems.append("the App process pid changed across the visual pause")
        self.run_state.setdefault("verdicts", {})[round_id] = verdict.to_dict()
        self.run_state.setdefault("screenshotsUsed", {})[round_id] = {
            "tag": "E-round2-terminal", "sha256": entry.get("sha256")}
        self.run_state["finalProcess"] = process
        self._save()
        if problems:
            raise DeviceError("E7 round-2 terminal verification failed: " + "; ".join(problems))
        return {"verdict": verdict.status, "cardsNow": len(snap.cards),
                "enginePid": (process.get("engine") or {}).get("pid")}

    def e_evidence(self):
        mem = self.device.meminfo("E8-mem")
        keyboard = self.device.keyboard_state("E8-keyboard")
        ime_after = self._ime("E8")
        baseline = self.run_state.get("imeBaseline")
        rounds = [self._record_round_summary(round_id) for round_id in
                  (self.run_state.get("roundOneId"), self.run_state.get("roundTwoId"))
                  if round_id]
        self.run_state["evidence"] = {"memory": mem, "keyboard": keyboard,
                                      "imeBefore": baseline, "imeAfter": ime_after,
                                      "process": self._process_snapshot("E8"),
                                      "rounds": rounds,
                                      "engineBefore": self.run_state.get("engineBefore"),
                                      "engineAfter": self.run_state.get("engineAfter")}
        self._save()
        if baseline is not None and ime_after != baseline:
            raise DeviceError("input method changed %r -> %r" % (baseline, ime_after))
        return {"memoryPssKb": mem.get("totalPssKb"), "imeUnchanged": True}

    def _ime(self, tag):
        try:
            return self.device._adb(tag + "-ime",
                                    ["shell", "settings", "get", "secure",
                                     "default_input_method"], allow_fail=True).text().strip()
        except Exception:  # noqa: BLE001 - evidence only
            return None
