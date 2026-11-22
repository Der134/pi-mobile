"""Acceptance verdicts, derived from the original fixture semantics.

Authority: C3-R3/c1-device-fixture-slow/probe-c1-r2.ts (tool outcomes) and
C3-R4/final/device-fixture/faux-server.mjs (assistant text "C1 final <mode>").
No expectation in this file may be relaxed to make a run pass; negative tests
in ds3r1/negatives.py pin each relaxation (missing final, still running, zero
images, error-B FINAL) as a failing case.
"""
from __future__ import annotations

from . import layout as L

MODE_KEYS = ("success", "error", "abort", "large", "interrupt")
ASSISTANT_FINAL = {"success": "C1 final success", "error": "C1 final error",
                   "large": "C1 final large", "interrupt": None, "abort": None}
TOOL_TERMINAL = {"success": {"A": "success", "B": "success", "C": "success"},
                 "large": {"A": "success", "B": "success", "C": "success"},
                 "error": {"A": "success", "B": "error", "C": "success"},
                 "abort": {"A": "error", "B": "error", "C": "error"}}
ERROR_B_TEXT = "C1 error B"


class Verdict:
    def __init__(self, status, ok, checks, reasons=None):
        self.status = status
        self.ok = ok
        self.checks = checks
        self.reasons = list(reasons or [])

    def to_dict(self):
        return {"status": self.status, "ok": self.ok,
                "checks": self.checks, "reasons": self.reasons}


def new_cards(snap, baseline_hashes):
    baseline = set(baseline_hashes or [])
    return [c for c in snap.cards if c.sha not in baseline]


def assistant_final_found(snap, expected):
    if not expected:
        return True
    return bool(snap.find_assistant_final(expected))


def _check(name, ok, detail=None):
    return {"name": name, "ok": bool(ok), "detail": detail}


def verify_round(mode, snap, baseline_hashes, session_binding=None):
    """Strict acceptance for one round.  Returns a Verdict.

    Order matters: a still-running round fails before any text/card reasoning.
    """
    checks = []
    reasons = []
    if mode not in TOOL_TERMINAL:
        return Verdict("USAGE_ERROR", False, [_check("known-mode", False, mode)],
                       ["unknown mode %r" % mode])
    if snap.stop_visible:
        checks.append(_check("stop-button-absent", False, "stop button is still visible"))
        return Verdict("STILL_RUNNING", False, checks,
                       ["round is still running: stop button visible"])
    checks.append(_check("stop-button-absent", True))

    cards = new_cards(snap, baseline_hashes)
    checks.append(_check("three-new-cards", len(cards) == 3,
                         {"count": len(cards), "labels": sorted(c.label for c in cards)}))
    if len(cards) != 3:
        old_only = len(snap.cards) > 0 and len(cards) == 0
        status = "OLD_CARDS_ONLY" if old_only else "WRONG_CARDS"
        return Verdict(status, False, checks,
                       ["expected exactly 3 new tool cards for this round, got %d "
                        "(baseline cards=%d)" % (len(cards), len(baseline_hashes or []))])

    labels = sorted((c.label or "?") for c in cards)
    checks.append(_check("labels-ABC", labels == ["A", "B", "C"], labels))
    if labels != ["A", "B", "C"]:
        reasons.append("new card labels are %r, expected A/B/C" % (labels,))
    modes = {c.label: c.mode for c in cards}
    checks.append(_check("card-modes-match-round", all(m == mode for m in modes.values()), modes))
    if any(m != mode for m in modes.values()):
        reasons.append("card modes %r do not match this round's mode %r" % (modes, mode))

    by_label = {c.label: c for c in cards if c.label}
    expected_terminals = TOOL_TERMINAL[mode]
    # Images are required on completed cards and on every aborted card (archived
    # evidence shows partial-<label>-3 + image).  For error-mode B the fixture
    # raises after the partials; the archived UI has no error-B card to prove
    # whether the image survives, so its image state is recorded, not required.
    if mode == "abort":
        image_required = list(by_label)
    else:
        image_required = [label for label, c in by_label.items()
                          if expected_terminals.get(label) == "success"]
    image_missing = [label for label in image_required if not by_label[label].has_image]
    checks.append(_check("required-cards-have-image", not image_missing,
                         {"required": image_required, "missing": image_missing,
                          "observed": {label: c.has_image for label, c in by_label.items()}}))
    if image_missing:
        reasons.append("cards without image: %r" % (image_missing,))

    terminal_missing = [label for label, c in by_label.items() if c.terminal is None]
    checks.append(_check("each-card-authoritative-terminal", not terminal_missing, terminal_missing))
    if terminal_missing:
        reasons.append("cards without authoritative terminal: %r" % (terminal_missing,))

    wrong_terminal = {label: c.terminal for label, c in by_label.items()
                      if c.terminal != expected_terminals.get(label)}
    checks.append(_check("tool-outcomes-match-fixture", not wrong_terminal, wrong_terminal))
    if wrong_terminal:
        reasons.append("tool outcomes %r != fixture semantics %r"
                       % (wrong_terminal, expected_terminals))

    if mode == "abort":
        missing_partial = [label for label, c in by_label.items()
                           if (label, "3") not in [(l, str(step)) for l, step in c.partials]]
        checks.append(_check("aborted-cards-keep-partial-text", not missing_partial, missing_partial))
        if missing_partial:
            reasons.append("aborted cards without partial-<label>-3: %r" % (missing_partial,))
        stray_final = {label: c.finals for label, c in by_label.items() if c.finals}
        checks.append(_check("aborted-cards-have-no-final", not stray_final, stray_final))
        if stray_final:
            reasons.append("aborted cards show FINAL markers: %r" % (stray_final,))
        if not reasons and not terminal_missing:
            return Verdict("PASS", True, checks)
        if image_missing:
            return Verdict("MISSING_IMAGE", False, checks, reasons)
        return Verdict("ABORT_TERMINAL_INCOMPLETE", False, checks, reasons)

    # success / error / large: per-label FINAL where the fixture returns FINAL
    final_missing = {}
    for label, c in by_label.items():
        wants_final = expected_terminals.get(label) == "success"
        has_final = label in c.finals
        if wants_final and not has_final:
            final_missing[label] = "missing FINAL-%s" % label
        if not wants_final and has_final:
            final_missing[label] = "unexpected FINAL-%s on a failing tool" % label
    checks.append(_check("final-markers-per-label", not final_missing, final_missing))
    if final_missing:
        reasons.append("FINAL markers wrong: %r" % (final_missing,))

    if mode == "error":
        b = by_label.get("B")
        # The archived UI has no error-B card to prove whether the thrown
        # "C1 error B" text is rendered inside the card, so the authoritative
        # facts are the failing terminal and the absence of FINAL-B.  The error
        # text is recorded when present, never required.
        b_ok = bool(b and b.terminal == "error" and "B" not in b.finals)
        checks.append(_check("error-b-is-real-error", b_ok,
                             None if b is None else {"terminal": b.terminal,
                                                     "errorTextObserved": ERROR_B_TEXT in b.output_text,
                                                     "finals": b.finals}))
        if not b_ok:
            reasons.append("error-mode B card is not a failing tool without FINAL-B")

    expected_assistant = ASSISTANT_FINAL[mode]
    found = assistant_final_found(snap, expected_assistant)
    checks.append(_check("assistant-final-present", found, expected_assistant))
    if not found:
        reasons.append("assistant final %r not found on the current page" % (expected_assistant,))

    if session_binding is not None:
        tool_ids = [t.get("id") for t in session_binding.get("toolCalls", [])]
        expected_labels = sorted(by_label)
        id_labels = sorted((tid or "?")[-1] for tid in tool_ids if tid)
        ids_ok = len(tool_ids) == 3 and id_labels == expected_labels
        checks.append(_check("session-tool-ids-match-round", ids_ok,
                             {"toolIds": tool_ids, "labels": id_labels}))
        if not ids_ok:
            reasons.append("session tool ids %r do not match this round's labels %r"
                           % (tool_ids, expected_labels))
        if expected_assistant:
            session_texts = session_binding.get("assistantTexts") or []
            if not any(expected_assistant in t for t in session_texts):
                reasons.append("session assistant text does not contain %r" % (expected_assistant,))

    if not reasons:
        return Verdict("PASS", True, checks)
    if not found:
        return Verdict("MISSING_ASSISTANT_FINAL", False, checks, reasons)
    if final_missing:
        return Verdict("MISSING_TOOL_TERMINAL", False, checks, reasons)
    if image_missing:
        return Verdict("MISSING_IMAGE", False, checks, reasons)
    if mode == "error" and not by_label.get("B"):
        return Verdict("ERROR_B_EXPECTATION_MISMATCH", False, checks, reasons)
    return Verdict("WRONG_ROUND", False, checks, reasons)