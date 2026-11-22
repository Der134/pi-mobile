#!/usr/bin/env python3
"""Build INPUTS.json, CHANGED_FILES.json and OPEN-ITEMS.json from the recorded evidence."""
import hashlib, json, os, subprocess, sys, datetime

OUT = sys.argv[1]; TEMP = sys.argv[2]; PROJECT = sys.argv[3]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def stat(p):
    return {"path": p, "exists": os.path.exists(p),
            "bytes": os.path.getsize(p) if os.path.exists(p) else None,
            "sha256": sha(p) if os.path.exists(p) else None}

def git(repo, *args):
    try:
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                              timeout=60).stdout.strip()
    except Exception as exc:  # noqa: BLE001
        return "UNKNOWN: " + str(exc)

FINAL16 = os.path.join(PROJECT, "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16")
DS1 = os.path.join(PROJECT, "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS1")
BUNDLE = os.path.join(PROJECT, "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2")
repo_app = os.path.join(TEMP, "repo", "app")
before = json.load(open(os.path.join(OUT, "checks", "SOURCE-BEFORE.json"), encoding="utf-8"))
after = json.load(open(os.path.join(OUT, "checks", "SOURCE-CHECK-final.json"), encoding="utf-8"))
bmap = {r["path"]: r["sha256"] for r in before}
amap = {r["path"]: r["sha256"] for r in after}

inputs = {
  "worker": "DS1-after-lead16 (executed in the Team Lead session)",
  "model": {"requested": "DeepSeek V4.1 Flash 1017, thinking on",
            "actuallyServed": "auto/deepseek-v4.1-flash (harness route label recorded in this "
                              "session); no separate reasoning-effort selector was exposed",
            "note": "the model label and the absence of an effort selector are recorded, not verified "
                    "against a provider console"},
  "generatedAt": datetime.datetime.now().astimezone().isoformat(),
  "prompt": "docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16 = this delivery; the task text "
            "is the user message for this session",
  "commonSource": stat(os.path.join(FINAL16, "candidate-source.zip")),
  "commonSourceExpected": {"sha256": "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659",
                           "bytes": 427334154, "files": 622},
  "innerAssets": [stat(os.path.join(repo_app, "assets", "engine", "pi.tgz")),
                  stat(os.path.join(repo_app, "assets", "engine", "npm.tgz")),
                  stat(os.path.join(repo_app, "assets", "engine", "engine_manifest.json"))],
  "innerAssetsExpected": {
      "assets/engine/pi.tgz": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
      "assets/engine/npm.tgz": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866",
      "assets/engine/engine_manifest.json": "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2"},
  "directPredecessors": [
      stat(os.path.join(DS1, "REPORT.md")),
      stat(os.path.join(FINAL16, "host-RESULT.json")),
      stat(os.path.join(FINAL16, "host.stdout.jsonl")),
      stat(os.path.join(FINAL16, "FIXTURE-PREP.json")),
      stat(os.path.join(FINAL16, "REPORT.md")),
      stat(os.path.join(FINAL16, "OPEN-ITEMS.json")),
      stat(os.path.join(FINAL16, "GATE.json")),
      stat(os.path.join(BUNDLE, "CLI-green.json")),
      stat(os.path.join(os.path.dirname(FINAL16), "MCP-LOCK-exact-green.json")),
  ],
  "reusedProbeSources": [
      stat(os.path.join(os.path.dirname(FINAL16), "BUNDLE-V2", "run-cli-probes.py")),
      stat(os.path.join(os.path.dirname(FINAL16), "BUNDLE-V2", "cli-hook.mjs")),
      stat(os.path.join(os.path.dirname(FINAL16), "BUNDLE-V2", "actual-app-settings-helper.cjs")),
      stat(os.path.join(os.path.dirname(FINAL16), "mcp-lock-probe-exact.py")),
      stat(os.path.join(PROJECT, "docs/pi-1.5-handoff/deepseek-workers/DS1-R2/checks/fixtures/prep_cases.py")),
      stat(os.path.join(PROJECT, "docs/pi-1.5-handoff/deepseek-workers/DS1-R2/checks/fixtures/holder.mjs")),
  ],
  "projectDocs": [stat(os.path.join(PROJECT, n)) for n in
                  ("AGENTS.md", "PROJECT.md", "TODO.md", "MEMORY.md")],
  "toolchain": {"python": "3.14.7", "node": "v24.21.0", "flutter": "3.47.5 (stable, 6a19cca564)",
                "dart": "3.13.4", "git": git(PROJECT, "--version"),
                "freeBytesBeforeRun": None},
  "repositories": {
      "root": {"path": PROJECT, "head": git(PROJECT, "rev-parse", "HEAD"),
               "statusLines": len(git(PROJECT, "status", "--porcelain").splitlines())},
      "pipocket": {"path": os.path.join(PROJECT, "pipocket"),
                   "head": git(os.path.join(PROJECT, "pipocket"), "rev-parse", "HEAD"),
                   "statusLines": len(git(os.path.join(PROJECT, "pipocket"),
                                          "status", "--porcelain").splitlines())},
      "note": "this worker wrote neither repository; the status line counts are recorded not enforced",
  },
  "ownedTemp": {"root": TEMP, "owner": "DS1-after-lead16 only",
                "rule": "every deleted path was resolved absolute and had to be a direct child of "
                        "this root; nothing outside it was touched"},
  "sourceIntegrity": {
      "filesHashed": len(before),
      "aggregateBefore": hashlib.sha256("".join(bmap[k] for k in sorted(bmap)).encode()).hexdigest(),
      "aggregateAfter": hashlib.sha256("".join(amap[k] for k in sorted(amap)).hexdigest().encode()).hexdigest()
                         if False else hashlib.sha256("".join(amap[k] for k in sorted(amap)).encode()).hexdigest(),
      "candidateFilesChanged": sorted([k for k in bmap if k in amap and bmap[k] != amap[k]]),
      "candidateFilesRemoved": sorted([k for k in bmap if k not in amap]),
      "workerAddedFiles": sorted([k for k in amap if k not in bmap]),
  },
  "externalDeletion": json.load(open(os.path.join(OUT, "checks", "EXTERNAL-DELETION.json"),
                                     encoding="utf-8")),
}
json.dump(inputs, open(os.path.join(OUT, "INPUTS.json"), "w", encoding="utf-8"), indent=2,
          ensure_ascii=False)

changed = {
  "product": [],
  "productNote": "no product file of the candidate was modified by this worker; the two RFC "
                 "product/test patches sit in patches/ and are NOT applied",
  "testsInCandidate": [],
  "testsNote": "no candidate test was modified; the original 120 s gates are untouched",
  "workerAddedFilesUnderOwnTemp": sorted([k for k in amap if k not in bmap]),
  "rfcPatches": json.load(open(os.path.join(OUT, "patches", "RFC-PATCHES.json"),
                               encoding="utf-8")),
  "deliveryFiles": sorted(os.path.relpath(os.path.join(b, f), OUT).replace(os.sep, "/")
                          for b, _d, fs in os.walk(OUT) for f in fs),
  "scope": "delivery directory only; shared repos, sealed handoff and other workers' TEMP untouched",
}
json.dump(changed, open(os.path.join(OUT, "CHANGED_FILES.json"), "w", encoding="utf-8"),
          indent=2, ensure_ascii=False)

open_items = [
  {"id": "HOST-FIRST-SAVE-BUDGET", "owner": "leader", "status": "OPEN",
   "observation": "cases 17 and 46 unpack the real asset16 bundle (21,951 files / 356 MB); the "
                  "120 s gate they declare sits inside the cache-noise band (81.8-118.2 s warm, "
                  ">120 s cold), so the red is a budget overrun, not a defect",
   "evidence": ["checks/BUDGET-ANALYSIS.json", "checks/raw/probe1.json",
                "checks/raw/host-PARSED.json", "patches/RFC-PATCHES.json"],
   "closeWhen": "leader decides between the two RFC patches (test budget only, or the product "
                "staged-flush change) or accepts a third option; the worker does not self-approve"},
  {"id": "PRODUCT-STAGED-FSYNC", "owner": "leader + DS5", "status": "OPEN",
   "observation": "EngineAssetTransaction._extract fsyncs every staged file; measured ~2.6 ms/file, "
                  "about half the unpack. Commit-point flushes are separate",
   "evidence": ["checks/raw/flush-attribution-probe3-attrib.stdout.jsonl",
                "patches/product-rfc-staged-extract-flush.patch"],
   "closeWhen": "accept or reject the durability trade-off, then re-run the affected host/runtime "
                "suites on the changed bytes"},
  {"id": "FIRST-SAVE-DEPENDENCY-BLOAT", "owner": "DS5/leader", "status": "OPEN",
   "observation": "a settings save unpacks pi+npm only to obtain proper-lockfile for the helper",
   "closeWhen": "decide whether the helper dependency closure ships separately"},
  {"id": "ANDROID-FIRST-SAVE", "owner": "DS6", "status": "OPEN",
   "observation": "no Android evidence in this round; the Windows 90 s figure must not be reused",
   "closeWhen": "device measurement of first save, reset and visible error on the final package"},
  {"id": "CSOURCE-EXTERNAL-DELETION", "owner": "leader", "status": "OPEN",
   "observation": "an external process removed <TEMPROOT>/fixtures/pristine/pi-apk and the case "
                  "trees mid-run (rebuilt from frozen assets; recorded in checks/EXTERNAL-DELETION.json)",
   "closeWhen": "the leader decides whether to attribute it; this worker does not blame another "
                "agent or the App"},
]
json.dump(open_items, open(os.path.join(OUT, "OPEN-ITEMS.json"), "w", encoding="utf-8"), indent=2,
          ensure_ascii=False)
print(json.dumps({"inputs": len(inputs), "changedProduct": 0, "openItems": len(open_items),
                  "sourceFiles": len(before)}, ensure_ascii=False))
