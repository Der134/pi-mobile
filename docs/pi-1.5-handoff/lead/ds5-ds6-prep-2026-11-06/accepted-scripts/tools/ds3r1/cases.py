"""A/B device cases with explicit state machine, exit codes and visual pause.

Exit codes: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.

Fresh-vs-resume contract (DS3-R2):
  - a run state is persisted with its run identity (case type, variant, tag,
    serial, package, expected APK, config fingerprint, fixture baseline, state
    root, transport kind);
  - a fresh invocation NEVER loads a saved state: a different identity, a
    terminal state or an unfinished state all reject before any device command;
  - --resume only continues the same non-terminal run with the same identity;
    it re-verifies serial/package/current installed APK/bound session before any
    app input, and the fixture log must be an append-only extension;
  - a phase may pause for visual review; approval is bound to this run identity
    and phase and re-hashes the actual PNG file.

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

from . import identity as RID
from . import layout as L
from .device import (DeviceError, GateBlocked, LatchFailed, ResumeRejected,
                     SendNotObserved, SessionBindingError, VisualReviewPaused)
from .expectations import new_cards, verify_round
from .session_probe import SessionProbeError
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

TRANSPORT_KIND_DEVICE = "subprocess"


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
        if row.get("mode") in ("success", "error", "abort", "large", "interrupt",
                                "interrupt-tools"):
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

    def require_round(self, mode, baseline, sent_ms, skew_ms=3000, round_id=None,
                      followup=None):
        """Bind this round to exactly one new fixture request row.

        A row is eligible only if it was appended after the round's pre-send baseline,
        its timestamp is not older than this send (an old round's row is never reused),
        its mode matches, and (when the server records one) its roundId matches.
        """
        rows = self.rows()
        new = rows[baseline:]
        if len(rows) < baseline:
            return {"ok": False, "reason": "fixture log shrank (restarted?)"}
        rejected = []
        for i, row in enumerate(new):
            at = row.get("at")
            if at is not None and at < sent_ms - skew_ms:
                rejected.append({"index": baseline + i, "reason": "older than this send"})
                continue
            if self.mode_of(row) != mode:
                rejected.append({"index": baseline + i, "reason": "mode mismatch"})
                continue
            row_round = row.get("roundId")
            if round_id is not None and row_round is not None and row_round != round_id:
                rejected.append({"index": baseline + i, "reason": "roundId mismatch"})
                continue
            if followup is not None and bool(row.get("followup")) != bool(followup):
                rejected.append({"index": baseline + i, "reason": "followup filter mismatch"})
                continue
            return {"ok": True, "index": baseline + i, "serial": row.get("serial"),
                    "newRows": len(new), "rowRoundId": row_round,
                    "rejected": rejected}
        return {"ok": False, "reason": "no new fixture request with mode %r after send" % mode,
                "newRows": len(new), "rejected": rejected}


class CaseRunner:
    phases = ()

    def __init__(self, name, config, device, tag, case_type, variant=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        self.name = name
        self.cfg = config
        self.device = device
        self.case_type = case_type
        self.variant = variant
        self.transport_kind = transport_kind
        self.resume_mode = bool(resume)
        self._resume_verified = False
        existing = device.state.load_run_state()
        saved_identity = (existing or {}).get("identity")
        if resume:
            if existing is None:
                raise RID.RunIdentityError(["no saved run state to --resume in %r"
                                            % config.get("gateStateRoot")])
            if not isinstance(saved_identity, dict) or not saved_identity:
                raise RID.RunIdentityError(["saved run state has no run identity; refusing to resume"])
            if tag is None:
                tag = saved_identity.get("tag")
            if variant is None:
                variant = saved_identity.get("variant")
            self.variant = variant
        self.tag = tag
        if not self.tag:
            if case_type == "case-a":
                self.tag = "A-" + time.strftime("%Y%m%d-%H%M%S")
            else:
                self.tag = "B-%s-%s" % (variant or "direct", time.strftime("%Y%m%d-%H%M%S"))
        identity = RID.build(case_type, variant, self.tag, config, transport_kind)
        self.identity = identity
        if resume:
            diffs = RID.differences(saved_identity, identity)
            if diffs:
                raise RID.RunIdentityError(
                    ["cannot resume: saved run identity differs: " + "; ".join(diffs)])
            fixture_problems = RID.verify_fixture_append_only(saved_identity.get("fixture"), config)
            if fixture_problems:
                raise RID.RunIdentityError(["cannot resume: fixture identity changed: "
                                            + "; ".join(fixture_problems)])
            if existing.get("finalStatus"):
                raise RID.RunIdentityError(
                    ["cannot resume: saved run already finished with %s at %r"
                     % (existing.get("finalStatus"), existing.get("finishedAt"))])
            self.run_state = existing
            self.run_state.setdefault("sends", {})
            self.run_state.setdefault("screenshots", {})
            self.run_state.setdefault("session", {"path": None})
        else:
            if existing is not None:
                diffs = RID.differences(saved_identity or {}, identity)
                if diffs:
                    raise RID.RunIdentityError(
                        ["existing run state at %r belongs to a different identity: %s"
                         % (config.get("gateStateRoot"), "; ".join(diffs))])
                if existing.get("finalStatus"):
                    raise RID.RunIdentityError(
                        ["an existing terminal run (%s) occupies state root %r; refusing to reuse it. "
                         "Use a fresh gateStateRoot/tag for a new run."
                         % (existing.get("finalStatus"), config.get("gateStateRoot"))])
                raise RID.RunIdentityError(
                    ["an unfinished run (%s phase %r) exists in %r; continue it with --resume "
                     "or use a fresh gateStateRoot/tag for a new run"
                     % (existing.get("name"), existing.get("phaseIndex"),
                        config.get("gateStateRoot"))])
            self.run_state = {"schema": RID.SCHEMA, "identity": identity, "name": name,
                              "caseType": case_type, "variant": variant, "tag": self.tag,
                              "phaseIndex": 0, "phases": [], "screenshots": {}, "sends": {},
                              "pendingVisual": None, "session": {"path": None},
                              "startedAt": now_iso()}
            self.device.state.save_run_state(self.run_state)
            self.device.state.save_identity(identity)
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

    # ---------------- logical round identity (DS3-R1) ----------------
    def _next_round(self, mode):
        """Return (roundId, roundIndex) for the next logical round of this scenario.

        The id is scenario+mode+index, persisted in run-state before any device input,
        so a resumed process reuses the same id / case id (never mints a new one) and
        the sealed duplicate gates (StateStore.record_send, Device.send_blockers) still
        refuse a second send of the same round.
        """
        planned = self.run_state.get("plannedRound") or {}
        if planned.get("mode") == mode and planned.get("scenario") == self.case_type \
                and not planned.get("sent"):
            return planned["roundId"], int(planned["roundIndex"])
        counter = self.run_state.setdefault("roundCounter", {})
        index = int(counter.get(mode, 0)) + 1
        round_id = "%s-%s-r%02d" % (self.case_type, mode, index)
        counter[mode] = index
        self.run_state["plannedRound"] = {
            "roundId": round_id, "mode": mode, "scenario": self.case_type,
            "roundIndex": index, "plannedAt": now_iso(), "sent": False}
        self._save()
        return round_id, index

    def _round_record(self, round_id):
        return (self.run_state.get("rounds") or {}).get(round_id)

    def _rounds_of(self, mode):
        return [r for r in (self.run_state.get("rounds") or {}).values()
                if r.get("mode") == mode and r.get("scenario") == self.case_type]

    def _round_of(self, mode):
        rounds = self._rounds_of(mode)
        if len(rounds) != 1:
            raise GateBlocked(["expected exactly one persisted %r round of %r, got %d"
                               % (mode, self.case_type, len(rounds))])
        return rounds[0]

    def _require_round(self, round_id):
        """Fail-closed replay check of a logical round before its own action.

        Verifies the persisted send record is this round's own: scenario, tag+round case
        id, bound session path, and the cross-process sends.json entry (an old round's
        record or an old prepare nonce can never stand in for this round).
        """
        record = self._round_record(round_id)
        if not record:
            raise GateBlocked(["logical round %r has no persisted send record" % round_id])
        problems = []
        if record.get("roundId") != round_id:
            problems.append("record roundId %r != %r" % (record.get("roundId"), round_id))
        if record.get("scenario") != self.case_type:
            problems.append("record scenario %r != %r" % (record.get("scenario"), self.case_type))
        expected_case = "%s-%s" % (self.tag, round_id)
        if record.get("caseId") != expected_case:
            problems.append("record caseId %r != %r" % (record.get("caseId"), expected_case))
        session = record.get("session") or {}
        if not session.get("path"):
            problems.append("record has no bound session path")
        run_session = (self.run_state.get("session") or {}).get("path")
        if run_session and session.get("path") and session["path"] != run_session:
            problems.append("round session %r is not the run session %r"
                            % (session.get("path"), run_session))
        persisted = self.device.state.load_sends().get(expected_case)
        if not isinstance(persisted, dict):
            problems.append("cross-process sends.json has no %r entry (replay check)"
                            % expected_case)
        elif persisted.get("caseId") != expected_case:
            problems.append("persisted send entry does not belong to this round")
        elif record.get("prepareId") and persisted.get("prepareId") != record.get("prepareId"):
            problems.append("persisted send entry was prepared with an old nonce %r != %r"
                            % (persisted.get("prepareId"), record.get("prepareId")))
        if problems:
            raise GateBlocked(problems)
        return record

    def _finish(self, status):
        self.run_state["finalStatus"] = status
        self.run_state["finishedAt"] = now_iso()
        self.run_state["exitCode"] = {STATUS_PASS: EXIT_PASS, STATUS_FAILED: EXIT_FAIL,
                                      STATUS_BLOCKED: EXIT_BLOCKED,
                                      STATUS_PAUSED: EXIT_PAUSED}[status]
        self.run_state["evidenceClass"] = ("SIMULATED" if self.transport_kind != TRANSPORT_KIND_DEVICE
                                           else "DEVICE")
        self.run_state["transportKind"] = self.transport_kind
        self._save()
        with open(os.path.join(self.device.evidence, "RESULT.json"), "w",
                  encoding="utf8", newline="\n") as f:
            json.dump(self.run_state, f, indent=1, ensure_ascii=False)
        return {"status": status, "exitCode": self.run_state["exitCode"],
                "result": self.run_state, "evidence": self.device.evidence,
                "identity": self.identity}

    def _run_binding(self, phase_index=None):
        return {"identitySha256": self.identity["identitySha256"],
                "caseType": self.case_type, "variant": self.variant, "tag": self.tag,
                "phaseIndex": int(self.run_state.get("phaseIndex", 0) if phase_index is None
                                  else phase_index),
                "deviceSerial": self.cfg.get("deviceSerial"),
                "package": self.cfg.get("package"),
                "transport": self.transport_kind,
                # DS3-R1: a screenshot pause binds the physical APK and the logical round
                # too, so an image from another APK/round can never be approved.
                "apkSha256": getattr(self.device, "installed_apk_verified", None),
                "expectedApkSha256": self.cfg.get("apkSha256"),
                "roundId": self.run_state.get("currentRoundId")}

    def _resume_verify(self):
        bound = self.run_state.get("session") or {}
        bound_arg = bound if bound.get("path") else None
        if bound_arg is None:
            # early cross-process boundary: the process died after Device.send persisted
            # sends.json but before the round record (and run_state.session) was saved.
            # The persisted send entry carries the bound session, so the resume identity
            # check re-verifies THAT session instead of demanding an empty one.
            bound_arg = self._persisted_send_session()
        try:
            rec = self.device.resume_check("resume", bound_session=bound_arg)
        except ResumeRejected as exc:
            self._record_phase("resume-identity", STATUS_BLOCKED, error="; ".join(exc.reasons))
            return self._finish(STATUS_BLOCKED)
        self.run_state["resumeCheck"] = rec
        self._save()
        return None

    def _persisted_send_session(self):
        """Return the bound session of this run's unfinished persisted send, if any.

        Device.send writes sends.json before the phase commits.  A resumed process that
        has no run_state.session must adopt that persisted identity to pass the resume
        check; a missing bound session still fails closed.
        """
        sends = self.device.state.load_sends()
        prefix = self.tag + "-"
        known = {rec.get("caseId") for rec in (self.run_state.get("rounds") or {}).values()}
        candidates = []
        for case_id, entry in sends.items():
            if not case_id.startswith(prefix) or case_id in known:
                continue
            session = entry.get("session") if isinstance(entry, dict) else None
            if isinstance(session, dict) and session.get("path"):
                candidates.append((int(entry.get("sentAtMs") or 0), case_id, entry))
        if not candidates:
            return None
        _, case_id, entry = max(candidates)
        session = dict(entry["session"])
        session["adoptedFromPersistedSend"] = True
        session["caseId"] = case_id
        self.run_state["resumeAdoptedSession"] = {
            "caseId": case_id, "sentAtMs": entry.get("sentAtMs"),
            "sessionPath": session.get("path"), "prepareId": entry.get("prepareId"),
            "mode": entry.get("mode")}
        return session

    def execute(self, visual_approval=None):
        pending = self.run_state.get("pendingVisual")
        if pending is not None and visual_approval:
            try:
                self.device.approve_visual(visual_approval,
                    self._run_binding(pending.get("phaseIndex")), commit=False)
            except DeviceError as exc:
                self._record_phase("visual-approval", STATUS_BLOCKED, error=str(exc))
                return self._finish(STATUS_BLOCKED)
        if self.resume_mode and not self._resume_verified:
            rejected = self._resume_verify()
            if rejected is not None:
                return rejected
            self._resume_verified = True
        pending = self.run_state.get("pendingVisual")
        if pending is not None:
            if not visual_approval:
                return {"status": STATUS_PAUSED, "exitCode": EXIT_PAUSED,
                        "pendingVisual": pending, "evidence": self.device.evidence}
            try:
                self._pre_approve_check(pending)
                self.device.approve_visual(visual_approval,
                                           self._run_binding(pending.get("phaseIndex")))
            except (DeviceError, GateBlocked) as exc:
                self._record_phase("visual-approval", STATUS_BLOCKED, error=str(exc))
                return self._finish(STATUS_BLOCKED)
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
            except ResumeRejected as exc:
                self._record_phase(name, STATUS_BLOCKED, error="; ".join(exc.reasons))
                return self._finish(STATUS_BLOCKED)
            except (DeviceError, SendNotObserved, SessionBindingError, SessionProbeError,
                    RuntimeError, KeyError) as exc:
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
        self.run_state["preflight"] = pre
        self.run_state["imeBaseline"] = pre["ime"]
        self._save()
        return {"apkSha256": pre["apkSha256"], "model": pre.get("expectedModel"),
                "provider": pre.get("expectedProvider"), "ime": pre["ime"]}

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

    def _resolve_offscreen(self, tag, expected_text, baseline_hashes, mode, session_binding,
                           baseline_cards_meta=None, round_info=None):
        """Actually scroll to the bottom and look for the round target."""
        attempts = []
        snap = self.device.snapshot(tag + "-initial")
        verdict = verify_round(mode, snap, baseline_hashes, session_binding,
                               baseline_cards=baseline_cards_meta, round_info=round_info)
        if verdict.ok:
            return snap, verdict, attempts
        max_scrolls = int(self.cfg.get("offscreenMaxScrolls", 10))
        for i in range(max_scrolls):
            moved = self.device.scroll("%s-scroll-%02d" % (tag, i), "down")
            attempts.append({"i": i, "changed": moved["changed"],
                             "backToBottomVisible": moved["backToBottomVisible"]})
            snap = moved["snapshot"]
            session_binding = session_binding or self._bind(tag, round_info or mode)
            verdict = verify_round(mode, snap, baseline_hashes, session_binding,
                                   baseline_cards=baseline_cards_meta, round_info=round_info)
            if verdict.ok:
                return snap, verdict, attempts
            if not moved["changed"] and not moved["backToBottomVisible"]:
                break
        return snap, verdict, attempts

    def _bind(self, tag, send):
        """Bind exactly this round's tool calls.  Accepts a round record (or a legacy
        mode string for the sealed A/B call sites)."""
        if isinstance(send, str):
            send = self.run_state.get("sends", {}).get(send)
        if not send:
            return {"error": "no persisted send record for this round"}
        binding = send.get("session")
        if not isinstance(binding, dict) or not binding.get("path"):
            return {"error": "no bound session path recorded for this round"}
        try:
            out = self.device.session.bind_round(binding, send["prompt"], send["sentAtMs"],
                                                 self.cfg["fakeProvider"], self.cfg["fakeModel"])
        except (SessionProbeError, RuntimeError) as exc:
            return {"error": str(exc)}
        out["roundId"] = send.get("roundId")
        out["roundIndex"] = send.get("roundIndex")
        out["scenario"] = send.get("scenario")
        out["prompt"] = send.get("prompt")
        out["sentAtMs"] = send.get("sentAtMs")
        return out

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
            self.run_state.setdefault("terminalTimeouts", []).append(
                {"tag": tag, "mode": mode, "polls": len(history), "last": last,
                 "at": now_iso()})
            self._save()
            if last.get("stopVisible"):
                raise DeviceError("%s: STILL_RUNNING after %.0fs (%d polls)"
                                  % (tag, timeout, len(history)))
            diagnostic = None
            try:
                # Diagnostic only: classify the timeout state, never accept this snapshot.
                last_snap = self.device.snapshot(tag + "-timeout-diagnostic")
                diagnostic = verify_round(mode, last_snap, baseline_cards, None).status
            except Exception:  # noqa: BLE001 - diagnostics must not mask the timeout
                diagnostic = None
            raise DeviceError("%s: a terminal state was not observed within %.0fs "
                              "(%d polls); the last snapshot is never accepted as a "
                              "terminal (diagnostic=%s)" % (tag, timeout, len(history),
                                                            diagnostic))
        return snap

    # ---------------- phase-scoped round reuse (DS3-R2) ----------------
    def _phase_round_id(self):
        key = str(self.run_state.get("phaseIndex", 0))
        return (self.run_state.get("phaseRounds") or {}).get(key)

    def _round_row_from_persisted(self, round_id, mode, persisted):
        """Rebuild the run-state round record from the persisted send gate entry.

        This is the 'sent persisted, phase not committed' recovery path: Device.send
        writes sends.json before the phase returns, so a process that dies before the
        phase commit adopts that record instead of allocating and sending a new round.
        """
        planned = self.run_state.get("plannedRound") or {}
        expected_case = "%s-%s" % (self.tag, round_id)
        problems = []
        if not isinstance(persisted, dict):
            problems.append("no persisted send entry")
        else:
            if persisted.get("caseId") != expected_case:
                problems.append("persisted caseId %r != %r"
                                % (persisted.get("caseId"), expected_case))
            if persisted.get("mode") != mode:
                problems.append("persisted mode %r != %r" % (persisted.get("mode"), mode))
            if not (persisted.get("session") or {}).get("path"):
                problems.append("persisted send has no bound session")
            if not persisted.get("prepareId"):
                problems.append("persisted send has no prepare nonce")
        if problems:
            raise GateBlocked(["cannot adopt the persisted send for round %r: %s"
                               % (round_id, "; ".join(problems))])
        return {"prompt": persisted.get("prompt"), "mode": mode, "roundId": round_id,
                "roundIndex": int(planned.get("roundIndex") or 0),
                "scenario": self.case_type, "sentAtMs": persisted.get("sentAtMs"),
                "caseId": expected_case, "prepareId": persisted.get("prepareId"),
                "baselineCardHashes": persisted.get("baselineCardHashes") or [],
                "baselineCards": persisted.get("baselineCards") or [],
                "baselineUserCount": persisted.get("baselineUserCount"),
                "uiProviderLabels": persisted.get("uiProviderLabels"),
                "fixtureRequest": None, "gate": "adopted-from-persisted-send",
                "snapshotSha256": persisted.get("snapshotSha256"),
                "session": persisted.get("session")}

    def _send_mode(self, tag, mode, prompt, round_id=None):
        """Send exactly one model round, idempotent across a phase restart.

        DS3-R2: the logical round is bound to its phase before the send and the binding
        is persisted before any device input.  If the process dies after Device.send
        persisted its gate record but before the phase commits, the resumed process
        adopts that record and never sends a second time (r03/re-send is impossible
        without clearing state or changing the case id).
        """
        phase_key = str(self.run_state.get("phaseIndex", 0))
        phase_rounds = self.run_state.setdefault("phaseRounds", {})
        reuse_id = round_id or phase_rounds.get(phase_key)
        if reuse_id:
            existing = self._round_record(reuse_id)
            if existing is not None:
                self._require_round(reuse_id)
                self.run_state["currentRoundId"] = reuse_id
                self._save()
                return existing
            expected_case = "%s-%s" % (self.tag, reuse_id)
            persisted = self.device.state.load_sends().get(expected_case)
            if isinstance(persisted, dict):
                record = self._round_row_from_persisted(reuse_id, mode, persisted)
                self.run_state.setdefault("rounds", {})[reuse_id] = record
                self.run_state.setdefault("sends", {}).setdefault(mode, record)
                self.run_state["currentRoundId"] = reuse_id
                planned = self.run_state.get("plannedRound") or {}
                if planned.get("roundId") == reuse_id:
                    planned["sent"] = True
                    self.run_state["plannedRound"] = planned
                if persisted.get("session"):
                    self.run_state["session"] = persisted["session"]
                self._save()
                return record
            # nothing was sent for this phase yet: retry with the same id (not a new one)
            round_id = reuse_id
            planned = self.run_state.get("plannedRound") or {}
            round_index = int(planned.get("roundIndex") or 0) \
                if planned.get("roundId") == round_id else 0
        elif round_id is None:
            round_id, round_index = self._next_round(mode)
        else:
            planned = self.run_state.get("plannedRound") or {}
            round_index = int(planned.get("roundIndex") or 0) \
                if planned.get("roundId") == round_id else 0
        if phase_rounds.get(phase_key) and phase_rounds[phase_key] != round_id:
            raise GateBlocked(["phase %r is bound to round %r, not %r (wrong round)"
                               % (phase_key, phase_rounds[phase_key], round_id)])
        existing = self._round_record(round_id)
        if existing is not None:
            raise GateBlocked(["logical round %r was already sent in this run; each "
                               "logical round is sent exactly once" % round_id])
        phase_rounds[phase_key] = round_id
        self._save()   # phase->round mapping persisted BEFORE any device input
        self.device.tap_composer(tag + "-focus")
        self.device.clear_composer(tag + "-clear")
        self.device.type_text(tag + "-type", prompt)
        case_id = "%s-%s" % (self.tag, round_id)
        bound = self.run_state.get("session") or {}
        bound_arg = bound if bound.get("path") else None
        fixture_baseline = self.fixture.baseline()
        send = self.device.send(case_id, prompt, mode, tag, bound_session=bound_arg)
        fixture_check = None
        if self.cfg.get("fixtureRequestLog"):
            fixture_check = self.fixture.require_round(mode, fixture_baseline, send["sentAtMs"],
                                                       round_id=round_id)
            if not fixture_check.get("ok"):
                raise DeviceError("this round was not observed in the fixture request log: %r"
                                  % fixture_check)
        record = {"prompt": prompt, "mode": mode, "roundId": round_id,
                  "roundIndex": round_index, "scenario": self.case_type,
                  "sentAtMs": send["sentAtMs"], "caseId": case_id,
                  "prepareId": send["prepareId"],
                  "baselineCardHashes": send["baselineCardHashes"],
                  "baselineCards": send.get("baselineCards")
                  or [c.to_dict() for c in self.device.snapshot(tag + "-baseline-cards").cards],
                  "baselineUserCount": send.get("baselineUserCount"),
                  "uiProviderLabels": send.get("uiProviderLabels"),
                  "fixtureRequest": fixture_check, "gate": "allowed",
                  "snapshotSha256": send["snapshotSha256"], "session": send["session"]}
        rounds = self.run_state.setdefault("rounds", {})
        rounds[round_id] = record
        # Legacy mode-keyed view for the sealed A/B readers; first round only, so a
        # later round of the same mode can never overwrite the earlier record.
        self.run_state.setdefault("sends", {}).setdefault(mode, record)
        self.run_state["currentRoundId"] = round_id
        planned = self.run_state.get("plannedRound") or {}
        if planned.get("roundId") == round_id:
            planned["sent"] = True
            planned["sentAt"] = now_iso()
            self.run_state["plannedRound"] = planned
        self.run_state["session"] = send["session"]
        self._save()
        return record

    def _screenshot(self, tag, round_id=None, extra_binding=None):
        if round_id is not None:
            self._require_round(round_id)
            self.run_state["currentRoundId"] = round_id
            self._save()
        binding = self._run_binding(self.run_state["phaseIndex"])
        if extra_binding:
            binding.update(extra_binding)
        self.device.screenshot(tag, binding)

    def _pre_approve_check(self, pending):
        """Hook for a state re-verification immediately before a screenshot pause is
        committed.  The sealed A/B cases keep the no-op; the C/D/E additions override it
        so an approval cannot carry a different page than the one that was captured."""
        return None

    def _accept(self, tag, mode, record, timeout, resolution=True, baseline_cards=None):
        baseline = record["baselineCardHashes"]
        snap = self._terminal(tag + "-terminal", mode, baseline, timeout=timeout)
        session_binding = self._bind(tag, record)
        if resolution:
            snap, verdict, scroll_attempts = self._resolve_offscreen(
                tag, None, baseline, mode, session_binding,
                baseline_cards_meta=baseline_cards if baseline_cards is not None
                else record.get("baselineCards"), round_info=record)
        else:
            scroll_attempts = []
            verdict = verify_round(mode, snap, baseline, session_binding,
                                   baseline_cards=baseline_cards if baseline_cards is not None
                                   else record.get("baselineCards"),
                                   round_info=record)
        entry = {
            "status": verdict.status, "ok": verdict.ok, "checks": verdict.checks,
            "reasons": verdict.reasons, "scrollAttempts": scroll_attempts,
            "roundId": record.get("roundId"),
            "sessionBinding": None if session_binding is None else {
                "path": session_binding.get("sessionPath") or session_binding.get("path"),
                "sha256": session_binding.get("sessionSha256") or session_binding.get("sha256"),
                "toolIds": [t.get("id") for t in session_binding.get("toolCalls", [])],
                "assistantTexts": session_binding.get("assistantTexts"),
                "error": session_binding.get("error")}}
        verdicts = self.run_state.setdefault("verdicts", {})
        if record.get("roundId"):
            verdicts[record["roundId"]] = entry
        # legacy mode key for the sealed A/B readers; first round only so a later round
        # of the same mode never overwrites the earlier record
        verdicts.setdefault(mode, entry)
        self._save()
        if not verdict.ok:
            raise DeviceError("%s acceptance failed: %s reasons=%r"
                              % (mode, verdict.status, verdict.reasons))
        return {"verdict": verdict.status, "checks": verdict.checks,
                "scrollAttempts": scroll_attempts}


class CaseA(CaseRunner):
    """A: new session, send large, accept complete terminal (no offscreen guess)."""

    def __init__(self, config, device, tag=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        super().__init__("A-new-session-large", config, device, tag, "case-a",
                         variant=None, resume=resume, transport_kind=transport_kind)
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
        self.run_state["baselineA"] = {"cardHashes": sorted(snap.card_hashes())}
        self._save()
        return {"page": snap.page(), "cards": 0, "composerEmpty": True}

    def a_send(self):
        self._send_mode("A3", "large", self.cfg.get("promptLarge", "C1R2 large"))
        return {"sent": True, "mode": "large"}

    def a_observe(self):
        record = self._round_of("large")
        snap = self._terminal("A4", "large", record["baselineCardHashes"],
                              timeout=float(self.cfg.get("largeTimeoutSeconds", 240)))
        self.run_state["terminalSnapshotA"] = snap.to_dict()
        self._save()
        return {"cards": len(new_cards(snap, record["baselineCardHashes"])),
                "stopVisible": snap.stop_visible}

    def a_screenshot(self):
        if "A-terminal" in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot("A-terminal")

    def a_accept(self):
        record = self._round_of("large")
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

    def __init__(self, config, device, tag=None, variant=None, resume=False,
                 transport_kind=TRANSPORT_KIND_DEVICE):
        if variant not in (None, "direct", "bottom"):
            raise ValueError("variant must be direct or bottom")
        stored = None
        if resume:
            existing = device.state.load_run_state() or {}
            stored = (existing.get("identity") or {}).get("variant")
        effective = variant or stored or "direct"
        super().__init__("B-cancel-lifecycle", config, device, tag, "case-b",
                         variant=effective, resume=resume, transport_kind=transport_kind)
        self.variant = effective
        self.run_state["variant"] = effective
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
        record = self._round_of("abort")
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
        self._screenshot("B-abort-terminal")

    def b_abort_accept(self):
        record = self._round_of("abort")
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
            raise DeviceError("engine did not report the stopped text")
        self.device.tap_engine_action("B8-start", L.ENGINE_START)
        snap, _ = self.device.poll_until("B8-started",
                                         lambda s: any(L.ENGINE_RUNNING_TEXT in d for d in s.all_texts)
                                         or any(L.ENGINE_RUNNING_TEXT in d for d in s.message_descs),
                                         timeout=float(self.cfg.get("engineStartSeconds", 90)))
        if snap is None:
            raise DeviceError("engine did not report the running text")
        self.device.tap_nav("B8-nav-chat", L.CHAT_NAV)
        snap = self.device.snapshot("B8-chat")
        if snap.page() != "chat" or snap.stop_visible:
            raise DeviceError("did not return to an idle chat page after engine restart")
        return {"stopped": True, "started": True, "page": snap.page()}

    def b_success_send(self):
        self._send_mode("B9", "success", self.cfg.get("promptSuccess", "C1R2 success"))
        return {"sent": True}

    def b_success_accept(self):
        record = self._round_of("success")
        return self._accept("B10", "success", record,
                            timeout=float(self.cfg.get("modeTimeoutSeconds", 150)))

    def b_error_send(self):
        self._send_mode("B11", "error", self.cfg.get("promptError", "C1R2 error"))
        return {"sent": True}

    def b_error_accept(self):
        record = self._round_of("error")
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
        record = self._round_of("large")
        snap = self._terminal("B16", "large", record["baselineCardHashes"],
                              timeout=float(self.cfg.get("largeTimeoutSeconds", 240)))
        self.run_state["largeTerminalSnapshot"] = snap.to_dict()
        self._save()
        return {"cards": len(new_cards(snap, record["baselineCardHashes"])),
                "stopVisible": snap.stop_visible}

    def b_large_screenshot(self):
        if "B-large-terminal" in self.run_state.get("screenshots", {}):
            return {"skipped": "already approved"}
        self._screenshot("B-large-terminal")

    def b_large_accept(self):
        record = self._round_of("large")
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
