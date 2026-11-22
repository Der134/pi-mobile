#!/usr/bin/env python
"""P10: final 13-row matrix check from the authoritative device pi session records.

Rows come from checks/P10-session-tools.json (session JSONL pulled from the project
workspace) plus checks/P10-adapted.json (fixture own event stream: fixture_final etc.).
Every row keeps the original 13-tool expectation; status is GREEN only when a real
toolResult with isError:false exists.
"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "checks", "P10-matrix.json")
EXPECTED = ["ast_grep_search", "ast_grep_replace", "ast_grep_outline", "lsp_navigation",
            "lens_diagnostics", "lens_diagnostic_mark", "symbol_search", "project_report",
            "module_report", "read_symbol", "read_enclosing", "effective_config",
            "pi_lens_activate_tools"]


def load(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def main():
    sessions = load(os.path.join(ROOT, "checks", "P10-session-tools.json"), {})
    fixture = load(os.path.join(ROOT, "checks", "P10-adapted.json"), {})
    lsp = load(os.path.join(ROOT, "checks", "P10-lsp-test.json"), {})
    results, calls = {}, {}
    for r in sessions.get("toolResults", []):
        results.setdefault(r.get("tool"), []).append(r)
    for c in sessions.get("toolCalls", []):
        calls[c.get("tool")] = calls.get(c.get("tool"), 0) + 1
    rows = []
    for tool in EXPECTED:
        got = results.get(tool, [])
        ok = [g for g in got if g.get("isError") is False]
        bad = [g for g in got if g.get("isError") is True]
        if ok:
            rows.append({"tool": tool, "status": "GREEN", "calls": calls.get(tool, len(got)),
                         "results": len(got), "errors": len(bad),
                         "payloadHead": (ok[0].get("text") or "")[:420],
                         "source": "checks/P10-session-tools.json"})
        elif bad:
            rows.append({"tool": tool, "status": "RED", "calls": calls.get(tool, len(bad)),
                         "results": len(bad), "errors": len(bad),
                         "payloadHead": (bad[0].get("text") or "")[:420],
                         "source": "checks/P10-session-tools.json"})
        elif calls.get(tool):
            rows.append({"tool": tool, "status": "CALL_NO_RESULT", "calls": calls[tool],
                         "results": 0, "source": "checks/P10-session-tools.json"})
        else:
            rows.append({"tool": tool, "status": "UNMEASURED", "source": "not exercised"})
    green = [r for r in rows if r["status"] == "GREEN"]
    red = [r for r in rows if r["status"] == "RED"]
    nore = [r for r in rows if r["status"] == "CALL_NO_RESULT"]
    un = [r for r in rows if r["status"] == "UNMEASURED"]
    out = {
        "classification": "device matrix at the real pi main entry inside the real project "
                          "workspace; expected rows unchanged (13)",
        "fixture": {"sha256": fixture.get("fixture", {}).get("sha256"),
                    "deviceSha256": fixture.get("fixture", {}).get("deviceSha256"),
                    "match": fixture.get("fixture", {}).get("match")},
        "fixtureRun": {"ok": fixture.get("ok"),
                       "fixtureFinalSeen": fixture.get("fixtureFinalSeen"),
                       "restoredSeen": fixture.get("restoredSeen"),
                       "eventsBytes": fixture.get("eventsBytes"),
                       "eventsSha256": fixture.get("eventsSha256"),
                       "engineAfterRestart": fixture.get("engineAfterRestart")},
        "lspStatus": {"fixtureFinalSeen": lsp.get("fixtureFinalSeen"),
                      "activeLogLines": [l for l in (lsp.get("engineLogTail") or "").splitlines()
                                         if "LSP Active" in l][-2:]},
        "matrixRows": rows,
        "summary": {"totalRows": len(rows), "green": len(green), "red": len(red),
                    "callNoResult": len(nore), "unmeasured": len(un),
                    "greenTools": [r["tool"] for r in green]},
        "evidence": {
            "sessionTools": "checks/P10-session-tools.json",
            "fixtureEvents": "checks/P10-adapted.json",
            "lspProbe": "checks/P10-lsp-test.json",
            "lspFix": "checks/P10-lsp-fix.json + checks/P10-js-verify-timeout.json",
            "lensAssetV4": "checks/P3-candidate-lens.json",
        },
        "rowNotes": {
            "lsp_navigation": "GREEN proven by the warm-engine lsp-only probe (isError:false, "
                              "resultCount=1, real definition location). In the same 13-call "
                              "matrix run's phase 0 the same call fired before LSP warm-up and "
                              "returned status no_server; the Android verify-timeout fix removes "
                              "the 10 s false negative but tsserver cold start is still slow.",
            "lens_diagnostic_mark": "UNMEASURED. The fixture's mark/suppress phases are gated on "
                                    "a real TS6133 diagnostic identity from lens_diagnostics; in "
                                    "these runs the engine reported typescript LSP no_server or "
                                    "'LSP Failed: typescript, deno', so the identity never "
                                    "appeared and the mark phases were skipped (row kept "
                                    "unmeasured, not relabelled).",
            "project_report": "phase-0 first call returned isError:true ('No review graph cached "
                              "... retry shortly'), the phase-1 retry returned isError:false; row "
                              "is GREEN because a real success exists (cold-index retry is the "
                              "documented tool behaviour).",
            "lens_diagnostics": "GREEN; the phase-0 call noted the LSP sweep was unconfirmed "
                                "before typescript was ready, later calls diagnosed normally.",
        },
        "matrixRuns": [
            {"run": "13-call matrix after forced engine restart", "session": "07:32:33",
             "result": "phase0 executed all 13 calls; lsp_navigation no_server; fixture "
                       "finalized at phase 2 because the TS6133 identity was missing (documented "
                       "fallback), so mark phases were skipped"},
            {"run": "lsp-only probe on warm engine", "session": "07:29:30",
             "result": "lsp_navigation GREEN with real definition location; pi-lens reported "
                       "LSP Active: typescript, ast-grep and real tsserver child processes"},
            {"run": "13-call matrix first attempt (pre-LSP-fix)", "session": "06:51:14",
             "result": "4 tools green then lsp_navigation hung; superseded by the post-fix run"},
        ],
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"result": OUT, "summary": out["summary"],
                      "fixtureRun": out["fixtureRun"],
                      "lspStatus": out["lspStatus"],
                      "rows": rows}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
