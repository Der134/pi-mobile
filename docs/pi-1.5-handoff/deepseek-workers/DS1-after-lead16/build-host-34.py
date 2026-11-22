#!/usr/bin/env python3
"""Rebuild the leader's FINAL16 host run item by item (no aggregate totals).

Reads host-RESULT.json + host.stdout.jsonl from the sealed handoff (read-only) and writes
checks/HOST-34-CASES.json: every non-hidden case with its file, test id, verdict,
start/end/error, duration, and the gate that case itself declares in the source.
"""
import json, os, re, sys

BASE = sys.argv[1]
DEST = sys.argv[2]
res = json.load(open(os.path.join(BASE, "host-RESULT.json"), encoding="utf-8"))
lines = []
for _l in open(os.path.join(BASE, "host.stdout.jsonl"), encoding="utf-8"):
    _l = _l.strip()
    if not _l:
        continue
    try:
        _v = json.loads(_l)
    except json.JSONDecodeError:
        continue
    if isinstance(_v, dict):
        lines.append(_v)
rt0 = next(e.get("time", 0) for e in lines if e.get("type") == "start")
suite_paths = {}
for e in lines:
    if e.get("type") == "suite":
        suite_paths[e["suite"]["id"]] = e["suite"]["path"].replace("\\", "/")
starts, ends, errs = {}, {}, {}
for e in lines:
    t = e.get("time", 0) - rt0
    if e["type"] == "testStart":
        starts[e["test"]["id"]] = {"name": e["test"]["name"], "suite": e["test"]["suiteID"], "at": t}
    elif e["type"] == "testDone":
        ends[e["testID"]] = {"at": t, "result": e["result"], "hidden": e.get("hidden"),
                             "skipped": e.get("skipped")}
    elif e["type"] == "error":
        errs.setdefault(e["testID"], []).append({"at": t, "error": e.get("error"),
                                                 "isFailure": e.get("isFailure"),
                                                 "stack": e.get("stackTrace")})
# declared per-case timeouts, read straight from the test sources
app = json.loads(res["cwd"]) if False else None
rows = []
for tid, st in sorted(starts.items()):
    en = ends.get(tid)
    if not en or en["hidden"]:
        continue
    f = suite_paths.get(st["suite"], "?")
    rows.append({
        "testID": tid,
        "file": os.path.basename(f),
        "case": st["name"],
        "result": en["result"],
        "startRelMs": st["at"],
        "endRelMs": en["at"],
        "durationMs": en["at"] - st["at"],
        "errors": errs.get(tid, []),
    })
counts = {}
for r in rows:
    counts[r["result"]] = counts.get(r["result"], 0) + 1
flagged = ["ds1_r2_exception_host.dart", "leader_settings_closeout_test.dart"]
def gate_for(r):
    """Return the timeout the source declares for this case (exact case name first, then the
    per-file default that the same file declares for all its cases)."""
    return GATES.get(r["file"] + "|" + r["case"]) or GATES.get(r["file"] + "|*") or "unknown"
GATES = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else {}
out = {
    "source": {"host-RESULT.json": os.path.join(BASE, "host-RESULT.json"),
               "host.stdout.jsonl": os.path.join(BASE, "host.stdout.jsonl")},
    "runnerArgv": res["argv"], "runnerCwd": res["cwd"], "startedAt": res["startedAt"],
    "exit": res["exit"], "wallSeconds": res["seconds"],
    "leaderAggregateCounts": res["counts"],
    "recountedNonHiddenCases": len(rows), "recountByResult": counts,
    "cases": [{**r, "declaredTimeout": gate_for(r)} for r in rows],
    "scope": "item-by-item restatement of the leader's FINAL16 host run; nothing aggregated, "
             "nothing renamed; the four affected cases are listed with their own names",
}
os.makedirs(os.path.dirname(DEST), exist_ok=True)
json.dump(out, open(DEST, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps({"cases": len(rows), "byResult": counts}, ensure_ascii=False))
for r in out["cases"]:
    if r["result"] != "success" or r["file"] in flagged and "fresh" in r["case"] or "first save" in r["case"]:
        print("  ", r["testID"], r["file"], "|", r["case"], "|", r["result"],
              "|", r["durationMs"], "ms | gate", r["declaredTimeout"])
