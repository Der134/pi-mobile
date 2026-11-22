"""DS6-R1 run-bound event parsing and semantic verification.

Every fixture event must carry this run's run_id and start after the byte boundary that was
recorded before the process was launched. Stale append logs, stale fixture_final markers or
foreign runs are rejected instead of being accepted as fresh evidence.

Verification is semantic: per-tool isError, real output markers, file bytes before/after,
diagnostic identity/confirmed counts, defer/suppress effects and the restore step. A
fixture_final line on its own can never pass the matrix.
"""
import json
import re

from ds6_common import Blocked, InputRejected, sha256_bytes

EXPECTED_TOOLS = {
    "pi_lens_activate_tools": 1,
    "read_symbol": 1,
    "read_enclosing": 1,
    "module_report": 1,
    "lsp_navigation": 1,
    "lens_diagnostics": 4,
    "effective_config": 1,
    "ast_grep_search": 1,
    "ast_grep_replace": 2,
    "ast_grep_outline": 1,
    "symbol_search": 2,
    "project_report": 2,
    "lens_diagnostic_mark": 2,
}


class EventLogError(InputRejected):
    pass


def event_log_size(dev, events_path):
    raw = dev.run_as("wc -c %s 2>/dev/null || echo 0" % json.dumps(events_path)).stdout.decode(
        "utf-8", "replace"
    )
    try:
        return int(raw.strip().split()[0])
    except (ValueError, IndexError):
        return 0


def collect_events(dev, events_path, boundary, run, expected_pid=None, expected_nonce=None):
    raw = dev.run_as("cat %s 2>/dev/null || true" % json.dumps(events_path)).stdout
    if len(raw) < boundary:
        raise EventLogError(
            "event log shrank below the recorded boundary (%d < %d); refusing to read stale log"
            % (len(raw), boundary)
        )
    sliced = raw[boundary:]
    events = []
    for index, line in enumerate(sliced.decode("utf-8", "replace").splitlines()):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            raise EventLogError("non-JSON event line at slice offset %d: %r" % (index, line[:160]))
        if event.get("run_id") != run["run_id"]:
            raise EventLogError(
                "event run_id %r does not belong to this run %r (stale/foreign log)"
                % (event.get("run_id"), run["run_id"])
            )
        if expected_nonce is not None and event.get("nonce") != expected_nonce:
            raise EventLogError(
                "event nonce %r does not match this run nonce (stale/replayed log)"
                % (event.get("nonce"),)
            )
        events.append(event)
    if not events:
        raise Blocked("no events after the recorded start boundary")
    seqs = [e.get("seq") for e in events]
    if any(not isinstance(s, int) for s in seqs):
        raise EventLogError("event without integer seq")
    if seqs != sorted(seqs) or len(set(seqs)) != len(seqs):
        raise EventLogError("event seq is not strictly increasing/unique: %r" % (seqs[:20],))
    first = events[0]
    if first.get("type") != "fixture_start":
        raise EventLogError("first event after boundary must be fixture_start, got %r" % (first.get("type"),))
    pid = (first.get("data") or {}).get("pid")
    if not isinstance(pid, int) or pid <= 1:
        raise EventLogError("fixture_start does not carry a real pid")
    if expected_pid is not None and pid != expected_pid:
        raise EventLogError("event pid %r != launched pid %r" % (pid, expected_pid))
    return {"pid": pid, "events": events, "boundary": boundary, "bytes": len(raw)}


def _tool_results(events):
    return [e for e in events if e.get("type") == "tool_result"]


def _content(result):
    data = result.get("data") or {}
    text = data.get("contentText")
    return text if isinstance(text, str) else ""


RULE_RE = re.compile(r"\[([A-Za-z0-9_]+):([0-9]+)\]")
# TypeScript error-class diagnostics are blocking (2322 type mismatch, 2304 missing
# name, 2345 argument type, ...); 6133/6196 are advisory. A blocking diagnostic must be
# *observed* in the real tool output, not inferred from a fixture-only field.
BLOCKING_RULE_CODES = {"2304", "2322", "2339", "2345", "2349", "2451", "2554", "2739", "2740", "2741", "2769", "7031"}
ADVISORY_RULE_CODES = {"6133", "6192", "6196", "6198", "6199", "6385", "6387"}


def _rules(text):
    return [(m.group(1).lower(), m.group(2)) for m in RULE_RE.finditer(text or "")]


def _diag_fields(data, text):
    """Read the real fixture's diagnostic fields.

    The fixture derives these from the real tool_result text/details; a verifier may
    never invent them. Returns (blocking, advisory, source) or (None, None, None).
    """
    blocking = data.get("blockingCount")
    advisory = data.get("advisoryCount")
    if isinstance(blocking, int) and isinstance(advisory, int):
        return blocking, advisory, "fixture-counts"
    blocking_rules = [code for lang, code in _rules(text) if code in BLOCKING_RULE_CODES]
    advisory_rules = [code for lang, code in _rules(text) if code in ADVISORY_RULE_CODES]
    if blocking_rules or advisory_rules:
        return len(blocking_rules), len(advisory_rules), "text-rules"
    return None, None, None


def _in_order(events, first, second):
    seq1 = first.get("seq")
    seq2 = second.get("seq")
    return isinstance(seq1, int) and isinstance(seq2, int) and seq1 < seq2


def verify_matrix(events, initial_sha, expected_tools=None):
    """Semantic matrix verification from the *real* fixture event shape.

    tool_result carries toolName/callId/isError/contentText/bytes; disposition events
    carry kind/commentInserted and are joined by callId. Diagnostic counts/identity come
    from the real tool output; missing data yields UNKNOWN, never PASS.
    """
    expected = dict(EXPECTED_TOOLS if expected_tools is None else expected_tools)
    checks = {}
    notes = {}
    types = [e.get("type") for e in events]
    checks["fixtureStart"] = types.count("fixture_start") == 1
    checks["sessionStart"] = types.count("session_start") >= 1
    model = [e for e in events if e.get("type") == "model_selected"]
    checks["modelSelected"] = bool(model) and (model[-1].get("data") or {}).get("ok") is True
    blocked = [e for e in events if e.get("type") in ("blocked", "error")]
    checks["noBlockedOrError"] = not blocked

    results = _tool_results(events)
    checks["toolResultsPresent"] = len(results) >= 13
    counts = {}
    call_ids = []
    errors = []
    for result in results:
        data = result.get("data") or {}
        name = data.get("toolName")
        counts[name] = counts.get(name, 0) + 1
        call_ids.append(data.get("callId"))
        if data.get("isError") is not False:
            errors.append(name)
    checks["allToolResultsNotError"] = not errors
    checks["missingTools"] = sorted(set(expected) - set(counts))
    checks["allDocumentedToolsInvoked"] = not checks["missingTools"]
    checks["toolCounts"] = counts
    checks["toolCountsMet"] = all(counts.get(name, 0) >= minimum for name, minimum in expected.items())
    checks["callIdsUnique"] = (
        all(isinstance(i, int) for i in call_ids) and len(set(call_ids)) == len(call_ids)
    )

    def group(name):
        return [r for r in results if ((r.get("data") or {}).get("toolName")) == name]

    activate = group("pi_lens_activate_tools")
    if activate:
        activated = (activate[-1].get("data") or {}).get("activatedTools")
        checks["activateLists13"] = isinstance(activated, list) and len(set(activated)) >= 13
        missing = [t for t in expected if isinstance(activated, list) and t not in activated]
        if missing:
            notes["activateMissing"] = missing
    else:
        checks["activateLists13"] = False

    semantic = {
        "read_symbol": ("alpha",),
        "read_enclosing": ("alpha",),
        "module_report": (),
        "project_report": (),
        "symbol_search": ("alpha",),
        "lsp_navigation": ("sample.ts",),
        "effective_config": (),
        "ast_grep_search": ("alpha",),
        "ast_grep_outline": (),
    }
    for tool, markers in semantic.items():
        group_results = group(tool)
        ok = True
        for result in group_results:
            text = _content(result)
            if not text.strip() or len(text.strip()) < 4:
                ok = False
                break
            if any(marker not in text for marker in markers):
                ok = False
                break
        checks["semantic:" + tool] = ok and bool(group_results)

    diagnostics = group("lens_diagnostics")
    diag_rows = []
    counts_present = True
    for result in diagnostics:
        data = result.get("data") or {}
        text = _content(result)
        confirmed = data.get("confirmed")
        blocking, advisory, source = _diag_fields(data, text)
        if blocking is None or advisory is None or not isinstance(confirmed, int):
            counts_present = False
        diag_rows.append(
            {
                "seq": result.get("seq"),
                "confirmed": confirmed,
                "blocking": blocking,
                "advisory": advisory,
                "source": source,
                "text": text,
            }
        )
        if not text.strip():
            checks["diagnostics:nonEmptyText"] = False
    checks.setdefault("diagnostics:nonEmptyText", True)
    checks["diagnostics:countsPresent"] = counts_present and bool(diag_rows)
    if not counts_present or not diag_rows:
        notes["diagnosticsCounts"] = "UNKNOWN: blockingCount/advisoryCount/confirmed absent from real tool output"
        blocking_seen = []
        advisory_seen = []
    else:
        blocking_seen = [row["blocking"] for row in diag_rows]
        advisory_seen = [row["advisory"] for row in diag_rows]
    if not checks["diagnostics:countsPresent"]:
        # Keep the sub-checks explicit but never let a missing field be called PASS.
        checks["diagnostics:blockingObserved"] = False
        checks["diagnostics:blockingConfirmed"] = False
        checks["diagnostics:blockingNotHidden"] = False
        checks["diagnostics:blockingRulesReported"] = False
        checks["diagnostics:advisoryObserved"] = False
        checks["diagnostics:advisoryConfirmed"] = False
    else:
        checks["diagnostics:blockingObserved"] = any(b >= 1 for b in blocking_seen)
        checks["diagnostics:blockingConfirmed"] = any(
            row["blocking"] >= 1 and isinstance(row["confirmed"], int) and row["confirmed"] > 0
            for row in diag_rows
        )
        checks["diagnostics:blockingNotHidden"] = all(b >= 1 for b in blocking_seen)
        checks["diagnostics:blockingRulesReported"] = all(
            row["blocking"] < 1
            or any(code in BLOCKING_RULE_CODES for _lang, code in _rules(row["text"]))
            for row in diag_rows
        )
        checks["diagnostics:advisoryObserved"] = any(a >= 1 for a in advisory_seen)
        checks["diagnostics:advisoryConfirmed"] = any(
            row["advisory"] >= 1 and isinstance(row["confirmed"], int) and row["confirmed"] > 0
            for row in diag_rows
        )
        notes["blockingCounts"] = blocking_seen
        notes["advisoryCounts"] = advisory_seen

    # The 6133 identity is logged by the fixture from the real diagnostics text and keeps
    # the callId of the lens_diagnostics result it was parsed from.
    identities = [e for e in events if e.get("type") == "identity"]
    identity_rows = []
    diag_calls = {(r.get("data") or {}).get("callId") for r in diagnostics}
    for event in identities:
        data = event.get("data") or {}
        rule = (data.get("identity") or {}).get("rule")
        identity_rows.append(
            {
                "callId": data.get("callId"),
                "rule": rule,
                "confirmed": data.get("confirmed"),
                "matchesDiagnostics": data.get("callId") in diag_calls,
            }
        )
    checks["diagnostics:identityLogged"] = any(
        row["rule"] == "typescript:6133"
        and isinstance(row["confirmed"], int)
        and row["confirmed"] > 0
        and row["matchesDiagnostics"]
        for row in identity_rows
    )

    replace = group("ast_grep_replace")
    preview = [r for r in replace if (r.get("data") or {}).get("apply") is False]
    applied = [r for r in replace if (r.get("data") or {}).get("apply") is True]
    if preview and applied:
        p = preview[-1].get("data") or {}
        a = applied[-1].get("data") or {}
        checks["replace:previewKeptBytes"] = p.get("shaAfter") == p.get("shaBefore")
        checks["replace:applyChangedBytes"] = a.get("shaAfter") != a.get("shaBefore")
    else:
        checks["replace:previewKeptBytes"] = False
        checks["replace:applyChangedBytes"] = False

    # Mark verdicts come from the separate disposition events joined by callId; the
    # tool_result event itself carries no kind/commentInserted in the real fixture.
    marks = group("lens_diagnostic_mark")
    dispositions = [e for e in events if e.get("type") == "disposition"]
    disp_by_call = {}
    duplicate_disp = set()
    for disp in dispositions:
        cid = (disp.get("data") or {}).get("callId")
        if not isinstance(cid, int):
            continue
        if cid in disp_by_call:
            duplicate_disp.add(cid)
        disp_by_call[cid] = disp
    paired = {"defer": [], "suppress": []}
    mark_join_ok = True
    for mark in marks:
        data = mark.get("data") or {}
        cid = data.get("callId")
        disp = disp_by_call.get(cid)
        if disp is None or cid in duplicate_disp:
            mark_join_ok = False
            continue
        disp_data = disp.get("data") or {}
        kind = disp_data.get("kind")
        if kind not in paired:
            mark_join_ok = False
            continue
        if (
            disp_data.get("isError") is not False
            or disp_data.get("shaBefore") != data.get("shaBefore")
            or disp_data.get("shaAfter") != data.get("shaAfter")
        ):
            mark_join_ok = False
            continue
        paired[kind].append((mark, disp))
    checks["mark:joinedByCallId"] = mark_join_ok and bool(marks) and bool(dispositions)

    defer_pairs = paired["defer"]
    if defer_pairs:
        _mark, disp = defer_pairs[-1]
        d = disp.get("data") or {}
        checks["mark:deferKeptBytes"] = d.get("shaAfter") == d.get("shaBefore")
        notes["deferShaBefore"] = d.get("shaBefore")
        notes["deferShaAfter"] = d.get("shaAfter")
    else:
        checks["mark:deferKeptBytes"] = False

    suppress_pairs = paired["suppress"]
    if suppress_pairs:
        _mark, disp = suppress_pairs[-1]
        s = disp.get("data") or {}
        checks["mark:suppressWroteComment"] = (
            s.get("shaAfter") != s.get("shaBefore") and s.get("commentInserted") is True
        )
        notes["suppressShaBefore"] = s.get("shaBefore")
        notes["suppressShaAfter"] = s.get("shaAfter")
    else:
        checks["mark:suppressWroteComment"] = False

    checks["mark:deferNotPersisted"] = False
    checks["mark:suppressStopsReporting"] = False
    restores = [e for e in events if e.get("type") == "restored"]
    restore_seq = restores[-1].get("seq") if restores else None
    if defer_pairs:
        defer_seq = min(disp.get("seq") for _m, disp in defer_pairs)
        later = [
            row for row in diag_rows
            if isinstance(row["seq"], int) and row["seq"] > defer_seq
            and (restore_seq is None or row["seq"] < restore_seq)
        ]
        checks["mark:deferNotPersisted"] = any(
            "typescript:6133" in row["text"] and isinstance(row["confirmed"], int) and row["confirmed"] > 0
            for row in later
        )
    if suppress_pairs:
        suppress_seq = min(disp.get("seq") for _m, disp in suppress_pairs)
        later = [
            row for row in diag_rows
            if isinstance(row["seq"], int) and row["seq"] > suppress_seq
            and (restore_seq is None or row["seq"] < restore_seq)
        ]
        checks["mark:suppressStopsReporting"] = bool(later) and all(
            "typescript:6133" not in row["text"]
            for row in later
        )

    checks["restoredToInitial"] = (
        bool(restores)
        and (restores[-1].get("data") or {}).get("sha256") == initial_sha
        and (restores[-1].get("data") or {}).get("expectedSha256") in (None, initial_sha)
    )
    finals = [e for e in events if e.get("type") == "fixture_final"]
    checks["fixtureFinal"] = bool(finals) and events[-1].get("type") == "fixture_final"
    checks["fixtureFinalSampleInitial"] = bool(finals) and (finals[-1].get("data") or {}).get(
        "sampleSha256"
    ) == initial_sha
    if finals and restores:
        checks["fixtureFinalAfterRestore"] = _in_order(events, restores[-1], finals[-1])
    else:
        checks["fixtureFinalAfterRestore"] = False
    phases = [e for e in events if e.get("type") == "phase_end"]
    checks["phaseEnds"] = len(phases) >= 5

    required = [k for k, v in checks.items() if isinstance(v, bool)]
    failed = [k for k in required if not checks[k]]
    if not checks["diagnostics:countsPresent"]:
        verdict = "UNKNOWN"
        notes["reason"] = "real diagnostic counts missing; cannot decide blocking"
    elif failed:
        verdict = "FAILED"
    else:
        verdict = "PASS"
    return {"checks": checks, "failedChecks": failed, "notes": notes, "verdict": verdict}


def _run_rules(events):
    return [row for row in events if row.get("type") == "tool_result" and (row.get("data") or {}).get("toolName") == "lens_diagnostics"]


def verify_fresh(runs, initial_sha):
    """Verify fresh-session A -> B -> C evidence with a kept controlled project/state.

    runs: list of {"label", "pid", "events", "piLensHome", "workspace"}.
    Each run has its own run id + nonce but must carry the same series id (checked by the
    caller). Missing diagnostic counts make the verdict UNKNOWN, never PASS.
    """
    checks = {}
    notes = {}
    if len(runs) != 3:
        raise InputRejected("fresh verification needs exactly three runs (A defer, B observe+suppress, C verify)")
    labels = [run.get("label") for run in runs]
    if labels != ["A", "B", "C"]:
        raise InputRejected("fresh runs must be labelled A, B, C in order")
    expected_stage = {"A": "defer", "B": "observe", "C": "verify"}
    pids = [r["pid"] for r in runs]
    run_ids = [r["events"][0].get("run_id") if r["events"] else None for r in runs]
    checks["distinctPids"] = len(set(pids)) == 3 and all(isinstance(p, int) and p > 1 for p in pids)
    checks["distinctRunIds"] = len(set(run_ids)) == 3 and all(run_ids)
    checks["sameProject"] = (
        all(isinstance(r.get(key), str) and r[key].strip() for r in runs for key in ("workspace", "piLensHome"))
        and len({r.get("workspace") for r in runs}) == 1
        and len({r.get("piLensHome") for r in runs}) == 1
    )
    counts_ok = True
    for label, run in zip("ABC", runs):
        types = [e.get("type") for e in run["events"]]
        finals = [e for e in run["events"] if e.get("type") == "fixture_final"]
        checks["run" + label + ":sessionStart"] = types.count("session_start") >= 1
        checks["run" + label + ":fixtureStart"] = types.count("fixture_start") == 1
        checks["run" + label + ":fixtureFinal"] = len(finals) == 1
        final_stage = (finals[-1].get("data") or {}).get("stage") if finals else None
        checks["run" + label + ":stage"] = final_stage == expected_stage[label]
        diagnostics = [
            e for e in run["events"]
            if e.get("type") == "tool_result"
            and (e.get("data") or {}).get("toolName") == "lens_diagnostics"
        ]
        blocking = []
        for result in diagnostics:
            data = result.get("data") or {}
            blocking_count, advisory_count, _src = _diag_fields(data, _content(result))
            if blocking_count is None:
                counts_ok = False
            else:
                blocking.append(blocking_count)
        checks["run" + label + ":blockingObserved"] = bool(blocking) and any(b >= 1 for b in blocking)
        checks["run" + label + ":blockingConfirmed"] = bool(diagnostics) and any(
            ((r.get("data") or {}).get("confirmed") or 0) > 0
            and (_diag_fields(r.get("data") or {}, _content(r))[0] or 0) >= 1
            for r in diagnostics
        )
        marks = [
            e for e in run["events"]
            if e.get("type") == "tool_result"
            and (e.get("data") or {}).get("toolName") == "lens_diagnostic_mark"
        ]
        dispositions = [e for e in run["events"] if e.get("type") == "disposition"]
        mark_calls = {(m.get("data") or {}).get("callId") for m in marks}
        disp_calls = {(d.get("data") or {}).get("callId") for d in dispositions}
        if label == "C":
            # C only verifies the kept state; it may have no marks at all.
            checks["run" + label + ":markJoinedByCallId"] = not marks and not dispositions
        else:
            checks["run" + label + ":markJoinedByCallId"] = (
                bool(mark_calls) and mark_calls == disp_calls and None not in mark_calls
            )
        notes["run" + label + ":blocking"] = blocking
    checks["diagnosticCountsPresent"] = counts_ok
    # A: real diagnostic, defer only, file unchanged
    a_events = runs[0]["events"]
    a_identity = [e for e in a_events if e.get("type") == "identity"]
    a_defer = [
        e for e in a_events
        if e.get("type") == "disposition" and (e.get("data") or {}).get("kind") == "defer"
    ]
    checks["A:diagnosticConfirmed"] = bool(a_identity) and any(
        (e.get("data") or {}).get("confirmed", 0) > 0 for e in a_identity
    )
    checks["A:deferAppliedUnchanged"] = bool(a_defer) and (a_defer[-1].get("data") or {}).get(
        "shaAfter"
    ) == (a_defer[-1].get("data") or {}).get("shaBefore")
    a_files = [e for e in a_events if e.get("type") == "file_state"]
    a_end_sha = (a_files[-1].get("data") or {}).get("sampleSha256") if a_files else None
    checks["A:deferNotPersisted"] = a_end_sha == initial_sha
    # B: defer did not persist (real diagnostic again), suppress wrote inline comment
    b_events = runs[1]["events"]
    b_identity = [e for e in b_events if e.get("type") == "identity"]
    b_suppress = [
        e
        for e in b_events
        if e.get("type") == "disposition" and (e.get("data") or {}).get("kind") == "suppress"
    ]
    checks["B:deferNotPersisted"] = bool(b_identity) and any(
        (e.get("data") or {}).get("confirmed", 0) > 0 for e in b_identity
    )
    checks["B:suppressWroteComment"] = bool(b_suppress) and (
        (b_suppress[-1].get("data") or {}).get("commentInserted") is True
        and (b_suppress[-1].get("data") or {}).get("shaAfter")
        != (b_suppress[-1].get("data") or {}).get("shaBefore")
    )
    b_files = [e for e in b_events if e.get("type") == "file_state"]
    b_end_sha = (b_files[-1].get("data") or {}).get("sampleSha256") if b_files else None
    b_comment = (b_files[-1].get("data") or {}).get("commentPresent") if b_files else None
    checks["B:fileStateRecorded"] = b_end_sha is not None and b_comment is True
    # C: state kept (same bytes at start), suppression stayed active, restore to initial
    c_events = runs[2]["events"]
    c_files = [e for e in c_events if e.get("type") == "file_state"]
    c_start_sha = (c_files[0].get("data") or {}).get("sampleSha256") if c_files else None
    c_identities = [e for e in c_events if e.get("type") == "identity"]
    c_ts_identity = [
        e for e in c_identities
        if "typescript:6133" in (((e.get("data") or {}).get("identity") or {}).get("rule") or "")
        or "[typescript:6133]" in ((e.get("data") or {}).get("text") or "")
    ]
    c_diag_6133 = [
        e for e in _run_rules(c_events) if "[typescript:6133]" in _content(e)
    ]
    checks["C:stateNotDeleted"] = c_start_sha is not None and c_start_sha == b_end_sha
    checks["C:suppressionStillActive"] = not c_ts_identity and not c_diag_6133
    c_restores = [e for e in c_events if e.get("type") == "restored"]
    checks["C:restoredToInitial"] = bool(c_restores) and (
        c_restores[-1].get("data") or {}
    ).get("sha256") == initial_sha
    notes["aEndSha256"] = a_end_sha
    notes["bEndSha256"] = b_end_sha
    notes["cStartSha256"] = c_start_sha
    required = [k for k, v in checks.items() if isinstance(v, bool)]
    failed = [k for k in required if not checks[k]]
    if not checks["diagnosticCountsPresent"]:
        verdict = "UNKNOWN"
        notes["reason"] = "diagnostic blocking/advisory fields missing; cannot decide blocking"
    elif failed:
        verdict = "FAILED"
    else:
        verdict = "PASS"
    return {"checks": checks, "failedChecks": failed, "notes": notes, "verdict": verdict}
