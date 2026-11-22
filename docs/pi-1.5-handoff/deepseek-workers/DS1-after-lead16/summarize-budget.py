#!/usr/bin/env python3
"""Assemble the first-save budget analysis from the recorded evidence (no new runs)."""
import json, os, sys

RAW = sys.argv[1]; DEST = sys.argv[2]

def load(name):
    p = os.path.join(RAW, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

probe1 = load("probe1.json")
probe2 = load("probe2.json")
attrib = None
pa = os.path.join(RAW, "flush-attribution-probe3-attrib.stdout.jsonl")
if os.path.exists(pa):
    for line in open(pa, encoding="utf-8", errors="replace"):
        line = line.strip()
        if line.startswith("{"):
            try:
                attrib = json.loads(line)
            except json.JSONDecodeError:
                pass
s1 = load("closeout-first-save-repro4-closeout-PARSED.json")
s2 = load("r2-fresh-repro4-r2-PARSED.json")
orphan = load("orphan-attempt-probe3-orphan.json")

def phase(probe, name):
    for t in probe["timeline"]:
        if t["phase"] == name:
            return t["tMs"]
    return None

res = {
  "question": "task items 2/4: is the 120 s red a real budget overrun, an async task that keeps "
              "running after the gate, or a guard polluted by the previous unfinished install?",
  "reproductions": {
    "case46_first_save": {
      "file": "app/test/host/leader_settings_closeout_test.dart",
      "case": "first save prepares bundled runtime then takes the common lock",
      "leaderOriginal": {"result": "error", "durationMs": 120008,
                         "error": "TimeoutException after 0:02:00.000000"},
      "thisWorker": {"visible": s1["counts"] if s1 else None,
                     "case": (s1["cases"][0] if s1 else None) and {
                        "result": s1["cases"][0]["result"], "durationMs": s1["cases"][0]["durationMs"],
                        "errorStart": s1["cases"][0]["events"][0]["error"][:60] if s1["cases"][0]["events"] else None},
                     "singleProcessNewDir": True, "gateUnchanged": "120 s"},
    },
    "case17_fresh": {
      "file": "app/test/host/ds1_r2_exception_host.dart",
      "case": "fresh case fresh keeps the common settings lock contract",
      "leaderOriginal": {"result": "error", "durationMs": 120018,
                         "error": "TimeoutException after 0:02:00.000000"},
      "thisWorker": {"visible": s2["counts"] if s2 else None,
                     "case": (s2["cases"][0] if s2 else None) and {
                        "result": s2["cases"][0]["result"], "durationMs": s2["cases"][0]["durationMs"]},
                     "note": "passed on this host with a warm file cache: the gate sits inside "
                             "the cache-noise band, it is not a stable product signal"},
    },
  },
  "measuredRealWork": {
    "noGateProbe": {
      "totalMs": probe1 and probe1["totalMs"],
      "settingsAfter": probe1 and probe1["settings"],
      "installed": probe1 and probe1["installed"],
      "lockDirLeft": probe1 and probe1["lockDirLeft"],
      "modelsStoreWritten": probe1 and probe1["modelsStoreWritten"],
      "treeFiles": probe1 and probe1["treeSupport"]["files"],
      "treeBytes": probe1 and probe1["treeSupport"]["bytes"],
      "phasesMs": {k: phase(probe1, k) for k in ("libs-present", "staging-created", "pi-extracted",
                   "npm-extracted", "dest-pi-apk", "active-marker", "transaction-returned")}
                  if probe1 else None,
    },
    "costAttribution": attrib and {
      "decodeOnlyMs": {"pi": attrib["decode_pi"]["ms"], "npm": attrib["decode_npm"]["ms"]},
      "files": {"pi": attrib["decode_pi"]["files"], "npm": attrib["decode_npm"]["files"]},
      "piFullWriteWithFlushMs": attrib["piFullFlushWriteMs"],
      "npmSample1500": {"flushMs": attrib["npmSampleFlushMs"], "noFlushMs": attrib["npmSampleNoFlushMs"],
                        "perFileFlushMs": round(attrib["npmSamplePerFileFlushMs"], 3),
                        "perFileNoFlushMs": round(attrib["npmSamplePerFileNoFlushMs"], 3)},
      "extrapolatedNpmTree": {"flushMs": round(attrib["extrapolatedNpmFlushMs"]),
                              "noFlushMs": round(attrib["extrapolatedNpmNoFlushMs"])},
      "reading": "decode is <0.5% of the wall time; per-file fsync during the staged write is "
                 "the dominant cost (about 2.6 ms per file, roughly half the unpack)",
    },
  },
  "guardLifetime": probe2 and {
    "A_startedNotAwaited": {"errorType": probe2["A_errorType"], "totalMs": probe2["A_totalMs"],
                            "settingsAfter": probe2["A_settingsAfter"],
                            "observerInterferenceNote": "A ended with a Windows rename "
                            "ACCESS_DENIED on the staging tree while this worker's own observer "
                            "was walking that same tree; the product rolled back, settings bytes "
                            "stayed at the original value. Recorded as measurement noise, not "
                            "as a product finding."},
    "B_attemptedWhileAInstalling": {"errorType": probe2["B_errorType"], "ms": probe2["B_ms"],
                                    "errorContains": "引擎资产安装正在进行",
                                    "settingsUnchanged": probe2["B_settings"] == '{"sentinel":42}',
                                    "lockLeft": probe2["B_lockLeft"]},
    "C_attemptedAfterAFutureReallyFinished": {"errorType": probe2["C_errorType"], "ms": probe2["C_ms"],
                                              "settings": probe2["C_settings"],
                                              "treeFiles": probe2["C_tree"]["files"]},
    "conclusion": "the install guard is released at the real Future end; a follow-up case only "
                  "fails while the previous install is still running, so cases 18 and 47 are "
                  "second-in-suite victims of the 120 s gate, not independent lock defects",
  },
  "interruptedInstallResidual": orphan and {
    "supportState": {"staging": orphan["stagingPresent"], "marker": orphan["markerExists"],
                     "journal": orphan["journalExists"]},
    "attempt": {"ms": orphan["attempt"]["ms"], "errorType": orphan["attempt"]["errorType"],
                "errorTail": orphan["attempt"]["error"][-60:],
                "bytesUnchanged": orphan["attempt"]["bytesUnchanged"],
                "runtimeAssetsStillTrue": orphan["attempt"]["runtimeAssets"],
                "lockLeft": orphan["attempt"]["lockDirLeft"],
                "engineStatus": orphan["attempt"]["engineStatus"]},
    "reading": "a genuinely interrupted install is refused visibly with the reset hint, keeps the "
               "original bytes, is still classified as 'has runtime assets' (so no bare write is "
               "possible) and leaves no lock behind; recovery needs the engine-page reset",
  },
  "budgetDecision": {
    "isThe120sGateAProductRequirement": "FACT: no. Nothing in AGENTS.md/PROJECT.md or the product "
        "code declares 120 s; it is the Timeout declared by the two test cases themselves. "
        "INFERENCE: derived from the measured 90 s warm / >120 s cold unpack of the same frozen "
        "asset16 trees.",
    "whatWouldActuallyFixTheRed": [
      "test-only: give the two unpacking cases a measured budget (patches/tests-rfc-*.patch) "
      "- requires leader acceptance, worker did not apply",
      "product: stop fsyncing every staged file in the bundle unpack "
      "(patches/product-rfc-staged-extract-flush.patch, measured about -50% wall) "
      "- requires a leader decision on the durability trade-off, worker did not apply",
      "design (DS5/leader): a settings save currently unpacks 21,951 files / 356 MB only to "
      "obtain the proper-lockfile dependency; installing just the helper's dependency closure, "
      "or shipping a small standalone helper, is the deeper fix",
    ],
    "notDoneOnPurpose": ["no timeout enlarged in the candidate", "no assertion removed",
                         "no asset replaced by a smaller fake", "no pre-install before the save",
                         "no installer rewrite for a Flutter test timeout"],
  },
}
json.dump(res, open(DEST, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps({"probe1TotalMs": res["measuredRealWork"]["noGateProbe"]["totalMs"],
                  "probe1Files": res["measuredRealWork"]["noGateProbe"]["treeFiles"],
                  "attrib": bool(attrib), "guard": bool(probe2), "orphan": bool(orphan)},
                 ensure_ascii=False))
