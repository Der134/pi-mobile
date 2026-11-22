#!/usr/bin/env python3
# Post-process flutter test --machine JSONL into a per-case verdict table.
# argv: <jsonl> <dest-json>
import json, os, sys
src, dest = sys.argv[1], sys.argv[2]
events, bad = [], 0
for line in open(src, encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        v = json.loads(line)
    except json.JSONDecodeError:
        bad += 1
        continue
    if isinstance(v, dict):
        events.append(v)
    else:
        bad += 1
rt0 = next((ev.get("time", 0) for ev in events if ev.get("type") == "start"), 0)
suites, starts, ends, ev_by_test = {}, {}, {}, {}
for ev in events:
    ty, t = ev.get("type"), ev.get("time", 0) - rt0
    if ty == "suite":
        s = ev.get("suite") or {}
        suites[s.get("id")] = str(s.get("path", "")).replace("\\", "/")
    elif ty == "testStart":
        tt = ev.get("test") or {}
        starts[tt.get("id")] = {"name": tt.get("name"), "suite": tt.get("suiteID"), "at": t}
    elif ty == "testDone":
        ends[ev.get("testID")] = {"at": t, "result": ev.get("result"),
                                  "hidden": ev.get("hidden"), "skipped": ev.get("skipped")}
    elif ty in ("error", "print"):
        rec = {"at": t, "kind": ty}
        rec.update({k: v for k, v in ev.items() if k not in ("type", "time")})
        ev_by_test.setdefault(ev.get("testID"), []).append(rec)
rows = []
for tid in sorted(starts):
    st, en = starts[tid], ends.get(tid)
    if en is None or en.get("hidden"):
        continue
    rows.append({"testID": tid, "file": os.path.basename(suites.get(st["suite"], "?")),
                 "case": st["name"], "result": en["result"], "startRelMs": st["at"],
                 "endRelMs": en["at"], "durationMs": en["at"] - st["at"],
                 "events": ev_by_test.get(tid, [])})
counts = {}
for r in rows:
    counts[r["result"]] = counts.get(r["result"], 0) + 1
res = {"source": src, "unparsableLines": bad, "events": len(events),
       "visibleCases": len(rows), "counts": counts, "cases": rows,
       "lastEventRelMs": max([x.get("time", 0) - rt0 for x in events] or [0])}
os.makedirs(os.path.dirname(dest), exist_ok=True)
json.dump(res, open(dest, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps({"visibleCases": len(rows), "counts": counts,
                  "lastEventRelMs": res["lastEventRelMs"]}, ensure_ascii=False))
for r in rows:
    print("  ", r["testID"], r["file"], "|", r["case"], "|", r["result"], "|", r["durationMs"], "ms")
