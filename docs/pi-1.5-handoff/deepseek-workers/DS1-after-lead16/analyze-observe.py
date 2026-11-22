#!/usr/bin/env python3
# Summarize one experiment: observer timeline + machine verdict into a compact analysis JSON.
# argv: <evidenceDir> <stepPrefix> <out-json>   (stepPrefix = e.g. closeout-first-save-repro4-closeout)
import json, os, sys
EV, PREFIX, DEST = sys.argv[1], sys.argv[2], sys.argv[3]
cmd = json.load(open(os.path.join(EV, PREFIX + "-COMMAND.json"), encoding="utf-8"))
samples = []
p = os.path.join(EV, PREFIX + "-OBSERVE.jsonl")
if os.path.exists(p):
    for line in open(p, encoding="utf-8", errors="replace"):
        line = line.strip()
        if line:
            try:
                s = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(s, dict):
                samples.append(s)
parsed_path = os.path.join(EV, PREFIX + "-PARSED.json")
parsed = json.load(open(parsed_path, encoding="utf-8")) if os.path.exists(parsed_path) else None
result_path = os.path.join(EV, PREFIX + "-RESULT.json")
result = json.load(open(result_path, encoding="utf-8")) if os.path.exists(result_path) else None

transitions, prev = [], {}
for s in samples:
    ph = s.get("phases") or {}
    for k, v in ph.items():
        if v != prev.get(k):
            transitions.append({"tMs": s["tMs"], "wall": s.get("wall"), "field": k,
                                "from": prev.get(k, "<absent>"), "to": v})
            prev[k] = v
walks = [{"tMs": s["tMs"], "wall": s.get("wall"), **(s.get("walk") or {})}
         for s in samples if s.get("walk")]
cpu_first = samples[0] if samples else None
cpu_last = samples[-1] if samples else None
# final known state
final = {"samples": len(samples),
         "lastTMs": cpu_last["tMs"] if cpu_last else None,
         "lastWall": cpu_last.get("wall") if cpu_last else None,
         "lastCpuMsTotal": cpu_last.get("cpuMsTotal") if cpu_last else None,
         "lastPhases": cpu_last.get("phases") if cpu_last else None,
         "lastWalk": cpu_last.get("walk") if cpu_last else None}
def cpu_at(t_ms):
    for s in samples:
        if s["tMs"] >= t_ms:
            return {"tMs": s["tMs"], "cpuMsTotal": s.get("cpuMsTotal"),
                    "procs": {v.get("name"): v.get("cpuMs") for v in (s.get("procs") or {}).values()},
                    "phases": s.get("phases"), "walk": s.get("walk")}
    return None
res = {"step": PREFIX, "argv": cmd["argv"], "cwd": cmd["cwd"], "env": cmd.get("env"),
       "startedAt": cmd["startedAt"], "processSeconds": cmd["seconds"], "exit": cmd["exit"],
       "supportWatched": cmd.get("supportWatched"),
       "testFileSha256": cmd.get("testFileSha256"),
       "machine": parsed or (result or {}).get("tests"),
       "errors": (parsed or {}).get("cases") and [c for c in parsed["cases"] for _ in c["events"]],
       "cpuAt120s": cpu_at(120000 + (cmd.get("compileLeadMs") or 0)),
       "transitions": transitions, "walks": walks, "final": final,
       "stderr": open(os.path.join(EV, PREFIX + ".stderr"), encoding="utf-8",
                      errors="replace").read()[-2000:] if os.path.exists(os.path.join(EV, PREFIX + ".stderr")) else None}
json.dump(res, open(DEST, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps({"step": PREFIX, "exit": cmd["exit"], "processSeconds": round(cmd["seconds"], 1),
                  "samples": len(samples), "transitions": len(transitions),
                  "walks": len(walks),
                  "machine": (parsed or {}).get("counts") or (result or {}).get("counts")},
                 ensure_ascii=False))
for t in transitions:
    print("  T", t["tMs"], t["field"], t["from"], "->", t["to"])
for w in walks[-6:]:
    print("  W", w["tMs"], "files", w.get("files"), "bytes", w.get("bytes"))
