"""Acceptance verdicts, derived from the original fixture semantics.

Authority for shapes/semantics (read-only archived evidence):
  C3-R3/phone-c1-trace-success/session-0.jsonl  (toolCall + toolResult + assistant final)
  C3-R3/phone-c1-trace-error/session-0.jsonl
  C3-R4/final/phone-stop-recovery/session-0.jsonl (abort)
  deepseek DS3 fixtures/archived-session-interrupt.jsonl (truncated stream: toolCall
  arguments {} and NO toolResult, NO assistant final)
  C3-R3/c1-device-fixture-slow/probe-c1-r2.ts and C3-R4/final/device-fixture/faux-server.mjs
  (tool outcomes / "C1 final <mode>")

DS3-R1 hardening (this file):
  - a round is accepted only if its new cards bind to this round's own tool calls and
    tool results (one card per toolCallId, exact model text, exact image presence);
  - pre-round cards must be preserved byte-identically and may not be duplicated;
    duplicate card content always fails (set(card_hash) must never collapse duplicates);
  - a failed or missing session binding never passes;
  - the server-truncated (interrupt) round has its own contract: the archived real
    session proves the stream is cut before tool results, so card labels/images are
    NOT guaranteed by the protocol (kept UNKNOWN), while terminal state, no-FINAL,
    round-bound session tool ids, deliberate-disconnect metadata and stable
    observation are hard requirements.
No expectation here may be relaxed to make a run pass.
"""
from __future__ import annotations

from collections import Counter

from . import layout as L

MODE_KEYS = ("success", "error", "abort", "large", "interrupt")
ASSISTANT_FINAL = {"success": "C1 final success", "error": "C1 final error",
                   "large": "C1 final large", "interrupt": None, "abort": None}
TOOL_TERMINAL = {"success": {"A": "success", "B": "success", "C": "success"},
                 "large": {"A": "success", "B": "success", "C": "success"},
                 "error": {"A": "success", "B": "error", "C": "success"},
                 "abort": {"A": "error", "B": "error", "C": "error"}}
STRICT_BINDING_MODES = ("success", "large")
ERROR_B_TEXT = "C1 error B"

# Contract for the server-deliberate-disconnect round (case-c).  Derived from the
# archived real interrupt session: the SSE stream is truncated before tool results,
# so toolCall arguments are {} and there is no toolResult/assistant-final at all.
INTERRUPT_CONTRACT = {
    "scope": "server-side deliberate SSE truncation, split into two stages; a single "
             "stage may not stand in for the other",
    "stages": {
        "early": {
            "meaning": "stream cut before the tool calls complete; the archived real "
                       "session has empty arguments, no toolResult and no assistant final",
            "status": "OPEN_EARLY_TRUNCATION",
            "mayPass": False,
            "note": "narrow transport-truncation observation only; the original "
                    "tool-started / image-kept / cancel-recovery items stay OPEN",
        },
        "tool_started": {
            "meaning": "tool calls complete and execute (toolResults with images exist) "
                       "but the follow-up answer is cut before the assistant final",
            "expectedCardCount": 3,
            "cardTerminals": "success",
            "finalsPerLabel": True,
            "imagesRequiredOnAllCards": True,
            "requireNoAssistantFinal": True,
            "mayPass": True,
        },
    },
    "minimumStablePolls": 2,
    "requiredFixtureFields": ["deliberateDisconnect", "responseEndsDone", "responseBytes",
                              "responseSha256"],
    "forbiddenFixtureFields": ["body", "request", "response", "messages", "content",
                               "authorization", "apiKey"],
    "unknowns": [
        "early-truncation card label/mode text (archived session has empty arguments)",
        "whether an early-truncated tool execution can render an image on the device",
    ],
}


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


def _clean_text(text) -> str:
    cleaned = L.IMAGE_MARKER_RE.sub("", str(text or ""))
    cleaned = L.IMAGE_META_RE.sub("", cleaned)
    return cleaned.strip()


def _expected_card_text(result) -> str:
    parts = []
    for text in (result or {}).get("texts") or []:
        cleaned = _clean_text(text)
        if cleaned:
            parts.append(cleaned)
    return "".join(parts).strip()


def _duplicate_card_count(snap) -> int:
    hashes = [c.sha for c in snap.cards]
    return len(hashes) - len(set(hashes))


def _baseline_state(snap, baseline_hashes, baseline_cards):
    """Check pre-round cards are preserved exactly once and no old card was mutated."""
    checks, reasons = [], []
    curr = Counter(c.sha for c in snap.cards)
    base = Counter(baseline_hashes or [])
    missing = {h: (curr.get(h, 0), n) for h, n in base.items() if curr.get(h, 0) != n}
    checks.append(_check("baseline-cards-preserved", not missing,
                         {"baseline": len(base), "missingOrChanged": list(missing)[:5]}))
    if missing:
        reasons.append("pre-round card content was removed/changed/duplicated: %r"
                       % (list(missing)[:5],))
    if baseline_cards:
        expected = [c.get("descSha256") for c in baseline_cards if c.get("descSha256")]
        lost = [sha for sha in expected if curr.get(sha, 0) != 1]
        checks.append(_check("baseline-card-content-unchanged", not lost,
                             {"expected": len(expected), "lost": lost[:5]}))
        if lost:
            reasons.append("pre-round card content changed: %d card(s) differ" % len(lost))
    return checks, reasons


def strict_tool_binding(mode, cards, binding, round_info=None):
    """Exact per-toolCallId binding of cards to this round's tool calls and results.

    Returns (checks, reasons, binding_failed).  Only the model-authored text and the
    image presence are compared; image bytes never leave the device/session.
    """
    checks, reasons = [], []
    failed = False

    def require(name, ok, detail=None):
        nonlocal failed
        checks.append(_check(name, ok, detail))
        if not ok:
            reasons.append(name.replace("-", " "))
            failed = True

    if not isinstance(binding, dict):
        require("session-binding-available", False, "no session binding dict")
        return checks, reasons, True
    if binding.get("error"):
        require("session-binding-available", False, binding.get("error"))
        return checks, reasons, True
    require("session-binding-available", True, None)
    if round_info is not None and round_info.get("roundId"):
        require("binding-round-id", binding.get("roundId") == round_info["roundId"],
                {"binding": binding.get("roundId"), "round": round_info.get("roundId")})

    tool_calls = binding.get("toolCalls") or []
    tool_results = binding.get("toolResults") or []
    ids = [t.get("id") for t in tool_calls]
    require("three-unique-tool-ids",
            len(ids) == 3 and len(set(ids)) == 3 and all(ids), ids)
    require("tool-names-c1_multi",
            len(tool_calls) == 3 and all(t.get("name") == "c1_multi" for t in tool_calls),
            [t.get("name") for t in tool_calls])
    arg_pairs = {}
    for call in tool_calls:
        args = call.get("arguments")
        args = args if isinstance(args, dict) else {}
        arg_pairs[call.get("id")] = (args.get("label"), args.get("mode"))
    mislabeled = {tid: {"label": label, "mode": m} for tid, (label, m) in arg_pairs.items()
                  if label not in ("A", "B", "C") or m != mode}
    require("tool-arguments-label-mode", not mislabeled, mislabeled)
    labels = [pair[0] for pair in arg_pairs.values()]
    require("tool-labels-ABC", sorted(labels) == ["A", "B", "C"], labels)

    results_by_id = {}
    for result in tool_results:
        results_by_id.setdefault(result.get("toolCallId"), []).append(result)
    require("one-tool-result-per-id",
            len(tool_results) == 3 and set(results_by_id) == set(ids)
            and all(len(v) == 1 for v in results_by_id.values()),
            {"toolCallIds": sorted(k for k in results_by_id if k), "count": len(tool_results)})

    by_label = {}
    duplicate_labels = []
    for card in cards:
        if not card.label:
            continue
        if card.label in by_label:
            duplicate_labels.append(card.label)
        by_label[card.label] = card
    require("card-labels-unique", not duplicate_labels and len(by_label) == 3,
            {"labels": sorted(by_label), "duplicates": duplicate_labels})
    require("one-card-per-tool-id",
            len(cards) == 3 and len(ids) == 3 and len(by_label) == 3,
            {"cards": len(cards), "toolIds": len(ids)})

    mismatches = {}
    for tid, (label, _mode) in arg_pairs.items():
        card = by_label.get(label)
        if card is None:
            mismatches[tid] = "no card carries this tool call's label"
            continue
        rows = results_by_id.get(tid) or []
        if len(rows) != 1:
            mismatches[tid] = "no unique tool result for this id"
            continue
        result = rows[0]
        expected_text = _expected_card_text(result)
        if card.visible_text != expected_text:
            mismatches[tid + ":text"] = {"card": card.visible_text[:200],
                                         "result": expected_text[:200]}
        expected_image = int(result.get("imageCount") or 0) > 0
        if card.has_image != expected_image:
            mismatches[tid + ":image"] = {"cardHasImage": card.has_image,
                                          "resultImageCount": result.get("imageCount")}
        if card.terminal != "success" and mode != "error":
            mismatches[tid + ":terminal"] = card.terminal
    require("card-content-bound-to-tool-result", not mismatches, mismatches)
    return checks, reasons, failed


def verify_round(mode, snap, baseline_hashes, session_binding=None, baseline_cards=None,
                 round_info=None):
    """Strict acceptance for one round.  Returns a Verdict.

    Order matters: a still-running round fails before any text/card reasoning.
    """
    checks = []
    reasons = []
    binding_failed = False
    if mode not in TOOL_TERMINAL:
        return Verdict("USAGE_ERROR", False, [_check("known-mode", False, mode)],
                       ["unknown mode %r" % mode])
    if snap.stop_visible:
        checks.append(_check("stop-button-absent", False, "stop button is still visible"))
        return Verdict("STILL_RUNNING", False, checks,
                       ["round is still running: stop button visible"])
    checks.append(_check("stop-button-absent", True))

    duplicates = _duplicate_card_count(snap)
    checks.append(_check("no-duplicate-card-content", duplicates == 0,
                         {"cards": len(snap.cards), "duplicates": duplicates}))
    cards = new_cards(snap, baseline_hashes)
    baseline_count = len(baseline_hashes or [])
    total_ok = len(snap.cards) == baseline_count + 3
    checks.append(_check("total-card-count", total_ok,
                         {"now": len(snap.cards), "baseline": baseline_count}))
    if len(cards) != 3:
        old_only = len(snap.cards) > 0 and len(cards) == 0
        status = "OLD_CARDS_ONLY" if old_only else "WRONG_CARDS"
        return Verdict(status, False, checks,
                       ["expected exactly 3 new tool cards for this round, got %d "
                        "(baseline cards=%d)" % (len(cards), baseline_count)])
    if duplicates:
        return Verdict("DUPLICATE_CARDS", False, checks,
                       ["%d tool card(s) duplicate another card's content; duplicate "
                        "cards must never be collapsed or accepted" % duplicates])
    if not total_ok:
        reasons.append("card count %d != baseline %d + 3: pre-round cards must be kept and "
                       "exactly three new cards added" % (len(snap.cards), baseline_count))
    base_checks, base_reasons = _baseline_state(snap, baseline_hashes, baseline_cards)
    checks.extend(base_checks)
    reasons.extend(base_reasons)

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

    final_missing = {}
    for label, c in by_label.items():
        wants_final = expected_terminals.get(label) == "success"
        has_final = label in c.finals
        others = [marker for marker in c.finals if marker != label]
        if wants_final and not has_final:
            final_missing[label] = "missing FINAL-%s" % label
        if not wants_final and has_final:
            final_missing[label] = "unexpected FINAL-%s on a failing tool" % label
        if others:
            final_missing[label] = "card carries other cards' FINAL markers: %r" % (others,)
    checks.append(_check("final-markers-per-label", not final_missing, final_missing))
    if final_missing:
        reasons.append("FINAL markers wrong: %r" % (final_missing,))

    if mode == "error":
        b = by_label.get("B")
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

    if session_binding is None:
        checks.append(_check("session-binding-available", False,
                             "no session binding was supplied for this round"))
        reasons.append("no session binding: this round's tool calls cannot be bound")
        binding_failed = True
    else:
        if mode in STRICT_BINDING_MODES:
            strict_checks, strict_reasons, failed = strict_tool_binding(
                mode, cards, session_binding, round_info=round_info)
            checks.extend(strict_checks)
            reasons.extend(strict_reasons)
            binding_failed = failed
        else:
            # error/abort: keep the archived id/label association; toolResult text is
            # only recorded (the archived abort UI stores images outside toolResult).
            binding_ok = isinstance(session_binding, dict) and not session_binding.get("error")
            checks.append(_check("session-binding-available", binding_ok,
                                 None if binding_ok else session_binding))
            if not binding_ok:
                reasons.append("session binding failed: %r"
                               % (session_binding if not isinstance(session_binding, dict)
                                  else session_binding.get("error"),))
                binding_failed = True
            tool_ids = [t.get("id") for t in (session_binding.get("toolCalls") or [])] \
                if isinstance(session_binding, dict) else []
            expected_labels = sorted(by_label)
            id_labels = sorted((tid or "?")[-1] for tid in tool_ids if tid)
            ids_ok = len(tool_ids) == 3 and id_labels == expected_labels
            checks.append(_check("session-tool-ids-match-round", ids_ok,
                                 {"toolIds": tool_ids, "labels": id_labels}))
            if not ids_ok:
                reasons.append("session tool ids %r do not match this round's labels %r"
                               % (tool_ids, expected_labels))

    if session_binding is not None and isinstance(session_binding, dict) \
            and not session_binding.get("error"):
        if round_info is not None and round_info.get("roundId"):
            checks.append(_check("binding-round-id",
                                 session_binding.get("roundId") == round_info["roundId"],
                                 {"binding": session_binding.get("roundId"),
                                  "round": round_info.get("roundId")}))
            if session_binding.get("roundId") != round_info["roundId"]:
                reasons.append("session binding belongs to round %r, not %r"
                               % (session_binding.get("roundId"), round_info["roundId"]))
                binding_failed = True

    if not reasons:
        return Verdict("PASS", True, checks)
    if image_missing:
        return Verdict("MISSING_IMAGE", False, checks, reasons)
    if final_missing:
        return Verdict("MISSING_TOOL_TERMINAL", False, checks, reasons)
    if binding_failed:
        return Verdict("BINDING_INCOMPLETE", False, checks, reasons)
    if not found:
        return Verdict("MISSING_ASSISTANT_FINAL", False, checks, reasons)
    if mode == "error" and not by_label.get("B"):
        return Verdict("ERROR_B_EXPECTATION_MISMATCH", False, checks, reasons)
    return Verdict("WRONG_ROUND", False, checks, reasons)


def _metadata_checks(checks, reasons, required, forbidden, discard, contract):
    missing_fields = [key for key in required if key not in discard]
    checks.append(_check("disconnect-metadata-fields", not missing_fields, missing_fields))
    if missing_fields:
        reasons.append("missing deliberate-disconnect metadata fields: %r" % (missing_fields,))
    bad_payload = [key for key in forbidden if key in discard]
    checks.append(_check("disconnect-metadata-no-payload", not bad_payload, bad_payload))
    if bad_payload:
        reasons.append("fixture metadata carries request/response payload fields: %r"
                       % (bad_payload,))
    size = discard.get("responseBytes")
    checks.append(_check("response-bytes-positive", isinstance(size, int) and size > 0, size))
    if not isinstance(size, int) or size <= 0:
        reasons.append("fixture metadata lacks a positive derived responseBytes")
    digest = str(discard.get("responseSha256") or "")
    good_sha = len(digest) == 64 and all(ch in "0123456789abcdef" for ch in digest)
    checks.append(_check("response-sha256-shape", good_sha, digest[:8] + "..."))
    if not good_sha:
        reasons.append("fixture metadata lacks a 64-hex derived responseSha256")
    return bool(missing_fields or bad_payload or not isinstance(size, int)
                or size <= 0)


def _binding_checks(checks, reasons, binding, round_info):
    """Round-bound unique tool ids; returns (tool_ids, interface_ok)."""
    if not isinstance(binding, dict) or binding.get("error"):
        checks.append(_check("session-binding-available", False,
                             None if not isinstance(binding, dict) else binding.get("error")))
        reasons.append("session binding failed: %r"
                       % (binding if not isinstance(binding, dict) else binding.get("error"),))
        return [], False
    checks.append(_check("session-binding-available", True, None))
    tool_calls = binding.get("toolCalls") or []
    tool_ids = [t.get("id") for t in tool_calls]
    ids_ok = len(tool_ids) == 3 and len(set(tool_ids)) == 3 and all(tool_ids)
    checks.append(_check("three-unique-tool-ids", ids_ok, tool_ids))
    if not ids_ok:
        reasons.append("expected three unique tool ids, got %r" % (tool_ids,))
    names_ok = len(tool_calls) == 3 and all(t.get("name") == "c1_multi"
                                            for t in tool_calls)
    checks.append(_check("tool-names-c1_multi", names_ok,
                         [t.get("name") for t in tool_calls]))
    if not names_ok:
        reasons.append("tool names are not exactly c1_multi: %r"
                       % ([t.get("name") for t in tool_calls],))
    if round_info is not None and round_info.get("roundId"):
        round_ok = binding.get("roundId") == round_info["roundId"]
        checks.append(_check("binding-round-id", round_ok,
                             {"binding": binding.get("roundId"),
                              "round": round_info.get("roundId")}))
        if not round_ok:
            reasons.append("binding belongs to round %r, not %r"
                           % (binding.get("roundId"), round_info["roundId"]))
    return tool_ids, ids_ok and names_ok


def verify_early_truncation(snap, baseline_hashes, binding, disconnect, stable,
                            baseline_cards=None, round_info=None, contract=None):
    """Stage 1 - the stream died before the tool calls completed.

    This stage can NEVER return PASS: it only supports a narrow transport-truncation
    observation.  Missing labels/images/toolResults are recorded as OPEN, never as a
    passing check; wrong non-empty arguments are rejected outright.  The original
    tool-started / image-kept / cancel-recovery expectations stay OPEN.
    """
    contract = dict(INTERRUPT_CONTRACT if contract is None else contract)
    checks, reasons = [], []
    interface_failed = False

    def flag(name, ok, detail=None):
        checks.append(_check(name, ok, detail))
        if not ok:
            reasons.append(name.replace("-", " "))

    if snap.stop_visible:
        checks.append(_check("stop-button-absent", False, "stop button still visible"))
        return Verdict("DISCONNECT_STILL_RUNNING", False, checks,
                       ["the truncated round is still running"])
    flag("stop-button-absent", True)
    flag("assistant-final-absent",
         not snap.find_assistant_final("C1 final interrupt"), None)
    duplicates = _duplicate_card_count(snap)
    flag("no-duplicate-card-content", duplicates == 0, {"duplicates": duplicates})
    cards = new_cards(snap, baseline_hashes)
    flag("disconnect-card-count", len(cards) == 3,
         {"count": len(cards), "protocolNote": "archived interrupt session has three toolCalls"})
    base_checks, base_reasons = _baseline_state(snap, baseline_hashes, baseline_cards)
    checks.extend(base_checks)
    reasons.extend(base_reasons)
    running = [c.label for c in cards if c.terminal is None]
    flag("disconnect-cards-terminal", not running, running)
    labelled = [c.label for c in cards if c.label]
    if labelled:
        flag("disconnect-labels-consistent",
             len(labelled) == len(cards) and sorted(labelled) == ["A", "B", "C"], labelled)
    else:
        checks.append(_check("disconnect-labels-open", True,
                             "OPEN: labels are not guaranteed at this stage (archived "
                             "real session has empty arguments)"))
        reasons.append("OPEN: early-truncation card labels are not decidable")
    missing_images = [c.label or "?" for c in cards if not c.has_image]
    flag("disconnect-images-present", not missing_images,
         {"missing": missing_images,
          "note": "a missing image is rejected at this target gate as well"})
    tool_ids, interface_ok = _binding_checks(checks, reasons, binding, round_info)
    interface_failed = not interface_ok
    tool_calls = (binding.get("toolCalls") or []) if isinstance(binding, dict) else []
    non_empty = [t for t in tool_calls if (t.get("arguments") or {})]
    if non_empty:
        bad = {}
        for call in non_empty:
            args = call.get("arguments") or {}
            label, mode = args.get("label"), args.get("mode")
            if call.get("name") != "c1_multi" or label not in ("A", "B", "C") \
                    or mode not in ("interrupt", "interrupt-tools"):
                bad[call.get("id")] = {"name": call.get("name"), "arguments": args}
        flag("non-empty-arguments-consistent", not bad, bad)
        interface_failed = interface_failed or bool(bad)
        checks.append(_check("arguments-stage", True,
                             {"note": "non-empty arguments mean this row may belong to the "
                                      "tool-started stage; the early gate stays OPEN"}))
    else:
        checks.append(_check("empty-arguments-recorded", True,
                             {"note": "archived early truncation has empty arguments; a "
                                      "narrow transport observation only"}))
    results = (binding.get("toolResults") or []) if isinstance(binding, dict) else []
    checks.append(_check("tool-results-observed", True,
                         {"toolResults": len(results),
                          "note": "presence means tools executed (tool-started stage), "
                                  "not a passing early observation"}))
    discard = disconnect if isinstance(disconnect, dict) else {}
    metadata_problem = _metadata_checks(checks, reasons,
                                        contract["requiredFixtureFields"],
                                        contract["forbiddenFixtureFields"], discard, contract)
    flag("deliberateDisconnect", discard.get("deliberateDisconnect") is True,
         discard.get("deliberateDisconnect"))
    flag("responseEndsDone-false", discard.get("responseEndsDone") is False,
         discard.get("responseEndsDone"))
    if round_info is not None and round_info.get("fixtureRequest"):
        bound = round_info["fixtureRequest"]
        flag("disconnect-row-bound-to-round",
             discard.get("serial") == bound.get("serial")
             and discard.get("fixtureIndex") == bound.get("index"),
             {"rowSerial": discard.get("serial"), "boundSerial": bound.get("serial")})
    stable = stable or {}
    consecutive = int(stable.get("consecutive") or 0)
    minimum = int(contract["minimumStablePolls"])
    flag("stable-observation", consecutive >= minimum,
         {"consecutivePolls": consecutive, "required": minimum})
    flag("stable-card-set", sorted(stable.get("cardHashes") or []) == sorted(snap.card_hashes()),
         {"stable": stable.get("cardHashes"), "current": sorted(snap.card_hashes())})
    reasons.append("OPEN: this early-truncation stage cannot pass; tool-started, "
                   "image-kept and cancel-recovery items remain OPEN")
    if running:
        return Verdict("DISCONNECT_RUNNING_CARD", False, checks, reasons)
    if metadata_problem or discard.get("deliberateDisconnect") is not True \
            or discard.get("responseEndsDone") is not False:
        return Verdict("DISCONNECT_METADATA", False, checks, reasons)
    if interface_failed:
        return Verdict("DISCONNECT_BINDING", False, checks, reasons)
    if consecutive < minimum:
        return Verdict("DISCONNECT_UNSTABLE", False, checks, reasons)
    return Verdict("OPEN_EARLY_TRUNCATION", False, checks, reasons)


def verify_tool_started_truncation(snap, baseline_hashes, binding, disconnect, stable,
                                   baseline_cards=None, round_info=None, contract=None,
                                   expected_mode="interrupt-tools"):
    """Stage 2 - tools completed (results + images) but the follow-up answer was cut.

    This is the only interrupt stage that may PASS, and only when the original
    expectations hold: three labelled/terminal/FINAL/image-bearing cards bound to this
    round's own tool calls/results, no assistant final, deliberate-disconnect metadata
    on the follow-up request, and a stable observation.  Missing labels, images,
    arguments or tool results are failures here, never silent UNKNOWN passes.
    """
    contract = dict(INTERRUPT_CONTRACT if contract is None else contract)
    stage = contract["stages"]["tool_started"]
    checks, reasons = [], []
    interface_failed = False

    def require(name, ok, detail=None):
        nonlocal interface_failed
        checks.append(_check(name, ok, detail))
        if not ok:
            reasons.append(name.replace("-", " "))

    if snap.stop_visible:
        checks.append(_check("stop-button-absent", False, "stop button still visible"))
        return Verdict("DISCONNECT_STILL_RUNNING", False, checks,
                       ["the tool-started truncated round is still running"])
    require("stop-button-absent", True)
    require("assistant-final-absent",
            not snap.find_assistant_final("C1 final interrupt-tools"), None)
    duplicates = _duplicate_card_count(snap)
    require("no-duplicate-card-content", duplicates == 0, {"duplicates": duplicates})
    if duplicates:
        return Verdict("DUPLICATE_CARDS", False, checks, reasons)
    cards = new_cards(snap, baseline_hashes)
    require("disconnect-card-count", len(cards) == int(stage["expectedCardCount"]),
            {"count": len(cards), "expected": stage["expectedCardCount"]})
    base_checks, base_reasons = _baseline_state(snap, baseline_hashes, baseline_cards)
    checks.extend(base_checks)
    reasons.extend(base_reasons)
    by_label = {c.label: c for c in cards if c.label}
    require("labels-ABC", sorted(by_label) == ["A", "B", "C"], sorted(by_label))
    if sorted(by_label) != ["A", "B", "C"]:
        return Verdict("DISCONNECT_LABELS_MISSING", False, checks, reasons)
    modes = {label: card.mode for label, card in by_label.items()}
    require("card-modes-match-stage", all(mode == expected_mode for mode in modes.values()),
            modes)
    terminal_missing = [label for label, card in by_label.items() if card.terminal is None]
    require("cards-terminal", not terminal_missing, terminal_missing)
    wrong_terminal = {label: card.terminal for label, card in by_label.items()
                      if card.terminal != stage["cardTerminals"]}
    require("cards-terminal-success", not wrong_terminal, wrong_terminal)
    image_missing = [label for label, card in by_label.items() if not card.has_image]
    require("cards-have-image", not image_missing, image_missing)
    finals_ok = {}
    for label, card in by_label.items():
        if label not in card.finals:
            finals_ok[label] = "missing FINAL-%s" % label
        others = [marker for marker in card.finals if marker != label]
        if others:
            finals_ok[label] = "foreign FINAL markers: %r" % (others,)
    require("finals-per-label", not finals_ok, finals_ok)
    tool_ids, ids_ok = _binding_checks(checks, reasons, binding, round_info)
    if not ids_ok:
        interface_failed = True
    if isinstance(binding, dict) and not binding.get("error"):
        strict_checks, strict_reasons, strict_failed = strict_tool_binding(
            expected_mode, cards, binding, round_info=round_info)
        checks.extend(strict_checks)
        reasons.extend(strict_reasons)
        interface_failed = interface_failed or strict_failed
        results = binding.get("toolResults") or []
        require("tool-results-present", len(results) == 3, {"count": len(results)})
        require("tool-results-have-image",
                len(results) == 3 and all(int(r.get("imageCount") or 0) > 0 for r in results),
                [r.get("imageCount") for r in results])
    else:
        interface_failed = True
    discard = disconnect if isinstance(disconnect, dict) else {}
    followup = discard.get("followup") if isinstance(discard.get("followup"), dict) else {}
    tool_request = discard.get("toolRequest") if isinstance(discard.get("toolRequest"),
                                                            dict) else {}
    metadata_problem = _metadata_checks(checks, reasons,
                                        contract["requiredFixtureFields"],
                                        contract["forbiddenFixtureFields"], followup, contract)
    require("followup-deliberateDisconnect",
            followup.get("deliberateDisconnect") is True,
            followup.get("deliberateDisconnect"))
    require("followup-endsBeforeDone", followup.get("responseEndsDone") is False,
            followup.get("responseEndsDone"))
    require("tool-request-completed", tool_request.get("responseEndsDone") is True,
            tool_request.get("responseEndsDone"))
    if round_info is not None and round_info.get("fixtureRequest"):
        bound = round_info["fixtureRequest"]
        bound_serial = bound.get("serial")
        bound_index = bound.get("index")
        tool_serial = tool_request.get("serial")
        follow_serial = followup.get("serial")
        tool_index = tool_request.get("fixtureIndex")
        follow_index = followup.get("fixtureIndex")
        # DS3-R3: the real controlled server increments serial per HTTP request.  The
        # tool request and the follow-up are two DIFFERENT requests, so the follow-up is
        # the next request (serial+1) and the immediately next logged row - never the
        # same serial, never an older/late row, never any later row of another round.
        require("followup-row-bound-to-round",
                isinstance(bound_serial, int) and isinstance(bound_index, int)
                and tool_serial == bound_serial
                and tool_index == bound_index
                and isinstance(follow_serial, int) and follow_serial == bound_serial + 1
                and isinstance(follow_index, int) and follow_index == bound_index + 1,
                {"toolSerial": tool_serial, "toolIndex": tool_index,
                 "followupSerial": follow_serial, "followupIndex": follow_index,
                 "boundSerial": bound_serial, "boundIndex": bound_index})
        require("request-row-modes",
                tool_request.get("mode") == expected_mode
                and followup.get("mode") == expected_mode,
                {"toolRequestMode": tool_request.get("mode"),
                 "followupMode": followup.get("mode"),
                 "expected": expected_mode})
        require("request-row-order",
                tool_request.get("followup") is False
                and followup.get("followup") is True,
                {"toolRequestFollowup": tool_request.get("followup"),
                 "followupFollowup": followup.get("followup")})
        first_at = tool_request.get("at")
        follow_at = followup.get("at")
        round_sent = round_info.get("sentAtMs")
        require("followup-after-tool-request",
                isinstance(first_at, int) and isinstance(follow_at, int)
                and follow_at >= first_at
                and (not isinstance(round_sent, int) or first_at >= round_sent - 3000),
                {"toolRequestAt": first_at, "followupAt": follow_at,
                 "sentAtMs": round_sent})
        round_ids = ([t.get("id") for t in (binding.get("toolCalls") or [])]
                     if isinstance(binding, dict) else [])
        row_ids = followup.get("toolIds")
        row_ids_sorted = sorted(str(x) for x in row_ids) if isinstance(row_ids, list) else None
        round_ids_sorted = sorted(str(x) for x in round_ids if x)
        require("followup-toolIds-match-round",
                isinstance(row_ids, list) and len(row_ids) == 3
                and len(set(str(x) for x in row_ids)) == 3
                and row_ids_sorted == round_ids_sorted,
                {"rowIds": row_ids, "sessionToolIds": round_ids})
    stable = stable or {}
    consecutive = int(stable.get("consecutive") or 0)
    minimum = int(contract["minimumStablePolls"])
    require("stable-observation", consecutive >= minimum,
            {"consecutivePolls": consecutive, "required": minimum})
    require("stable-card-set",
            sorted(stable.get("cardHashes") or []) == sorted(snap.card_hashes()),
            {"stable": stable.get("cardHashes"), "current": sorted(snap.card_hashes())})
    if not reasons:
        return Verdict("PASS", True, checks, [])
    if terminal_missing:
        return Verdict("DISCONNECT_RUNNING_CARD", False, checks, reasons)
    if image_missing:
        return Verdict("MISSING_IMAGE", False, checks, reasons)
    if metadata_problem or not followup or followup.get("deliberateDisconnect") is not True \
            or followup.get("responseEndsDone") is not False:
        return Verdict("DISCONNECT_METADATA", False, checks, reasons)
    if interface_failed:
        return Verdict("DISCONNECT_BINDING", False, checks, reasons)
    if consecutive < minimum:
        return Verdict("DISCONNECT_UNSTABLE", False, checks, reasons)
    return Verdict("DISCONNECT_INCOMPLETE", False, checks, reasons)
