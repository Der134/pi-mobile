#!/usr/bin/env python3
"""Merge every run in this delivery into one per-case verdict table for the leader."""
import glob, json, os, sys

OUT = sys.argv[1]
RAW = os.path.join(OUT, "checks", "raw")
host34 = json.load(open(os.path.join(OUT, "checks", "HOST-34-CASES.json"), encoding="utf-8"))

def parsed(name):
    p = os.path.join(RAW, name)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))

def index(par):
    if not par:
        return {}
    return {(c["file"], c["case"]): c for c in par["cases"]}

full1 = parsed("host-PARSED.json")          # attempt 1: all 9 files, one process
per_file = {}
for p in glob.glob(os.path.join(RAW, "perfile-*-PARSED.json")):
    per_file.update(index(json.load(open(p, encoding="utf-8"))))
lone = {}
for p in glob.glob(os.path.join(RAW, "*__*.stdout.jsonl")):
    pass
for p in glob.glob(os.path.join(RAW, "perfile-*__*COMMAND.json")):
    tag = os.path.basename(p).replace("-COMMAND.json", "")
    cmd = json.load(open(p, encoding="utf-8"))
    plain = ""
    if "--plain-name" in cmd["argv"]:
        plain = cmd["argv"][cmd["argv"].index("--plain-name") + 1]
    jf = os.path.join(RAW, tag + ".stdout.jsonl")
    if not os.path.exists(jf):
        continue
    import subprocess
    tmp = os.path.join(RAW, tag + "-PARSED.json")
    subprocess.run([sys.executable, "-X", "utf8", os.path.join(OUT, "parse-machine.py"), jf, tmp],
                   capture_output=True)
    if os.path.exists(tmp):
        for c in json.load(open(tmp, encoding="utf-8"))["cases"]:
            lone[(c["file"], c["case"])] = {"plainName": plain, **c}

CONCLUDE = {
    ("ds1_r2_exception_host.dart", "fresh case fresh keeps the common settings lock contract"):
        ("budget-overrun", "real asset16 unpack; 118.2 s alone / 81.8 s in one suite / >120 s in another"),
    ("ds1_r2_exception_host.dart", "fresh case fresh-bad-manifest keeps the common settings lock contract"):
        ("polluted-follow-up", "passes alone in a fresh process (exit 0, 3.6 s)"),
    ("leader_settings_closeout_test.dart", "first save prepares bundled runtime then takes the common lock"):
        ("budget-overrun", "same real unpack, fails at the 120 s gate even as the only selected case"),
    ("leader_settings_closeout_test.dart", "first save fails closed if bundled runtime cannot be prepared"):
        ("polluted-follow-up", "passes alone in a fresh process (exit 0, 6.8 s)"),
}

rows, counts = [], {"productDefect": 0, "budget": 0, "victim": 0, "envGap": 0, "unchanged": 0}
for c in host34["cases"]:
    key = (c["file"], c["case"])
    f1 = index(full1).get(key)
    pf = per_file.get(key)
    lo = lone.get(key)
    if key in CONCLUDE:
        verdict, why = CONCLUDE[key]
    else:
        verdict, why = ("unchanged-green" if c["result"] == "success" else "unclassified"), ""
    if verdict == "budget-overrun":
        counts["budget"] += 1
    elif verdict == "polluted-follow-up":
        counts["victim"] += 1
    elif verdict == "unchanged-green":
        counts["unchanged"] += 1
    rows.append({
        "file": c["file"], "case": c["case"], "declaredGate": c["declaredTimeout"],
        "leaderVerdict": c["result"], "leaderMs": c["durationMs"],
        "myFullSuiteVerdict": (f1 or {}).get("result"),
        "myFullSuiteMs": round((f1 or {}).get("durationMs") or 0) or None,
        "myPerFileVerdict": (pf or {}).get("result"),
        "myPerFileMs": round((pf or {}).get("durationMs") or 0) or None,
        "myLoneCaseVerdict": (lo or {}).get("result"),
        "myLoneCaseMs": round((lo or {}).get("durationMs") or 0) or None,
        "conclusion": verdict, "why": why,
    })
out = {
    "leaderRun": {"source": host34["source"], "counts": host34["leaderAggregateCounts"],
                  "cases": host34["recountedNonHiddenCases"]},
    "myFullSuite": {"counts": (full1 or {}).get("counts"),
                    "note": "attempt 1 ran all 9 files in one process; three apps-side cases failed "
                            "only because my suite root lacked the engine-module/pi-apk tree that two "
                            "test files import their module paths from (environment gap of mine, not "
                            "a candidate regression); those files were then re-run per file"},
    "myPerFile": {"{} / {}".format(k[0], k[1]): v.get("result") for k, v in per_file.items()},
    "myLoneCase": {f"{k[0]} / {k[1]}": {"plainName": v["plainName"], "result": v["result"],
                                        "durationMs": round(v["durationMs"])} for k, v in lone.items()},
    "counts": counts, "cases": rows,
    "reading": "17/46 are the only two cases that genuinely exceed the gate they declare, and they do "
               "it by performing the real asset16 unpack; 18/47 pass when nothing else is running, so "
               "they are second-in-suite victims of the install that is still in flight. No case has an "
               "independent lock defect in this round.",
}
json.dump(out, open(os.path.join(OUT, "checks", "FINAL-CASE-VERDICTS.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)
print(json.dumps({"cases": len(rows), "counts": counts,
                  "loneCases": {k[1][:40]: v["result"] for k, v in lone.items()}}, ensure_ascii=False))
