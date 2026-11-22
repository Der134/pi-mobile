# -*- coding: utf-8 -*-
"""Compare my independent DS1-R4 reruns against the delivered matrices (semantic, order-insensitive)."""
import os, json
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106135656-aa32"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4"
R = os.path.join(ROOT, "repro", "ds1r4", "root")
def load(p):
    return json.load(open(p, encoding="utf-8"))
def case_map(m, ids=None):
    out = {}
    for c in m.get("cases", []):
        if ids is not None and c.get("id") not in ids: continue
        out[c.get("id")] = {"exit": c.get("exit"), "expected": c.get("expected"), "injectedFault": c.get("injectedFault")}
    return out
def check_list(m, ids=None):
    out = []
    for c in m.get("checks", []):
        if ids is not None and c.get("case") not in ids: continue
        out.append({"case": c.get("case"), "check": c.get("check"), "ok": bool(c.get("ok"))})
    return sorted(out, key=lambda x: (x["case"], x["check"]))
res = {}
# step1
mine = load(os.path.join(R, "checks/step1/STEP1-GATES.json"))["detail"]["steps"]
theirs = load(os.path.join(D, "checks/step1/STEP1-GATES.json"))["detail"]["steps"]
res["step1"] = {
  "myOk": load(os.path.join(R, "checks/step1/STEP1-GATES.json")).get("ok"),
  "deliveredOk": load(os.path.join(D, "checks/step1/STEP1-GATES.json")).get("ok"),
  "afterSha256": mine["patchApply"]["afterSha256"],
  "afterEqualsLeaderCandidate": mine["patchApply"]["afterEqualsLeaderCandidate"],
  "deliveredAfterSha256": theirs["patchApply"]["afterSha256"],
  "matrixSemanticEqual": sorted([(r["case"], r["originalExit"], r["correctedExit"]) for r in mine["matrix"]]) == sorted([(r["case"], r["originalExit"], r["correctedExit"]) for r in theirs["matrix"]]),
  "orderOnlyDifference": [r["case"] for r in mine["matrix"]] != [r["case"] for r in theirs["matrix"]],
  "jobGatesBeforeExit": mine["jobGatesBefore"]["exit"], "jobGatesAfterExit": mine["jobGatesAfterPatch"]["exit"],
  "handshakeExit": mine["handshakeBefore"]["exit"]}
# entry static
me = load(os.path.join(R, "checks/entry/ENTRY-STATIC-R4.json"))["detail"]
th = load(os.path.join(D, "checks/entry/ENTRY-STATIC-R4.json"))["detail"]
res["entryStatic"] = {"myOk": load(os.path.join(R, "checks/entry/ENTRY-STATIC-R4.json"))["ok"],
  "deliveredOk": load(os.path.join(D, "checks/entry/ENTRY-STATIC-R4.json"))["ok"],
  "sha256": me["sha256"], "parserErrors": me["parserErrors"], "leaderGateCheckExit": me["leaderGateCheckExit"],
  "matrixSemanticEqual": sorted([(r["case"], r["original"], r["r4"]) for r in me["matrix"]]) == sorted([(r["case"], r["original"], r["r4"]) for r in th["matrix"]]),
  "markersEqual": me["markers"] == th["markers"], "hasGotoRunFallback": me["hasGotoRunFallback"], "uniqueNonceInPaths": me["uniqueNonceInPaths"]}
# fault matrix
mf = load(os.path.join(R, "checks/RUN-GATES-FAULT-R4.json"))
df = load(os.path.join(D, "checks/RUN-GATES-FAULT-R4.json"))
res["fault"] = {"myOk": mf["ok"], "deliveredOk": df["ok"], "myCases": len(mf["cases"]), "deliveredCases": len(df["cases"]),
  "myChecks": len(mf["checks"]), "deliveredChecks": len(df["checks"]),
  "caseMapEqual": case_map(mf) == case_map(df), "checksEqual": check_list(mf) == check_list(df),
  "myFailures": mf["failures"], "deliveredFailures": df["failures"],
  "myInjectedFaultsUsed": mf.get("injectedFaultsUsed"), "deliveredInjectedFaultsUsed": df.get("injectedFaultsUsed"),
  "myResidualAfter": len((mf.get("residualOwnProcesses") or {}).get("afterCleanup") or []),
  "deliveredResidualAfter": len((df.get("residualOwnProcesses") or {}).get("afterCleanup") or []),
  "entryShaEqual": mf.get("entrySha256") == df.get("entrySha256")}
# real gates Part B only
ids = ["r4-root-exit-99","r4-root-exit-0","r4-leftover-leak","r4-cleanup-fault","r4-process-query-fault","r4-shortparent-job","r4-nojob-refusal"]
mr = load(os.path.join(R, "checks/RUN-GATES-REAL-R4.json"))
dr = load(os.path.join(D, "checks/RUN-GATES-REAL-R4.json"))
res["realPartB"] = {"myOk": mr["ok"], "myCases": len(mr["cases"]), "myChecks": len(mr["checks"]),
  "caseMapEqual": case_map(mr, ids) == case_map(dr, ids), "checkListEqual": check_list(mr) == check_list(dr, ids),
  "myFailures": mr["failures"], "partBCases": case_map(mr, ids)}
res["realPartANotRerun"] = {"deliveredCases": len(dr["cases"]), "deliveredChecks": len(dr["checks"]),
  "deliveredStartedAt": dr.get("startedAt"), "deliveredFinishedAt": dr.get("finishedAt"),
  "note": "Part A (8 real flutter cases) and the two real-asset runs were not rerun: they need the full 546MB repo extraction, pub get and flutter; their raw summaries and machine logs were reviewed in place."}
# kill
mk = load(os.path.join(R, "checks/KILL-ON-CLOSE-R4.json"))["killOnClose"]
dk = load(os.path.join(D, "checks/KILL-ON-CLOSE-R4.json"))["killOnClose"]
res["kill"] = {"myOk": mk["ok"], "deliveredOk": dk["ok"],
  "myLeafDiedAfterSec": mk.get("leafDiedAfterSec"), "deliveredLeafDiedAfterSec": dk.get("leafDiedAfterSec"),
  "myAliveAfter": mk.get("leafAliveAfter"), "deliveredAliveAfter": dk.get("leafAliveAfter"),
  "myNoWritesAfterKill": mk.get("noWritesAfterKill"), "deliveredNoWritesAfterKill": dk.get("noWritesAfterKill"),
  "myResidualAfter": len((mk.get("residual") or {}).get("afterCleanup") or []),
  "deliveredResidualAfter": len((dk.get("residual") or {}).get("afterCleanup") or []),
  "myChecksListLength": len(mk.get("checks") or []), "deliveredChecksListLength": len(dk.get("checks") or []),
  "myFailures": mk.get("failures"), "deliveredFailures": dk.get("failures"),
  "entryShaEqual": mk.get("entrySha256") == dk.get("entrySha256")}
# delivered evidence metadata observations
res["evidenceMetadata"] = {
  "realTopLevelStartedAt": dr.get("startedAt"), "realTopLevelFinishedAt": dr.get("finishedAt"),
  "realOpsWallSeconds": 345.606,
  "faultHasTopLevelStartedAt": "startedAt" in df, "faultFinishedAt": df.get("finishedAt"),
  "killChecksListLength": len(dk.get("checks") or []),
  "realCasesHaveExpectedField": all("expected" in c for c in dr.get("cases", [])),
  "faultCasesHaveExpectedField": all("expected" in c for c in df.get("cases", []))}
out = os.path.join(ROOT, "logs", "34-independent-comparison.json")
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:7000])
print("WROTE", out)
