from pathlib import Path
import hashlib, json, os, re, subprocess, datetime

DELIVERY = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1")
T = Path(json.loads((DELIVERY / "TEMP.json").read_text(encoding="utf-8"))["root"])
PROJECT = Path(r"F:/workspace/pi-mobile")
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
mtime = lambda p: datetime.datetime.fromtimestamp(Path(p).stat().st_mtime, datetime.timezone.utc).isoformat() if Path(p).exists() else None

prep = load(DELIVERY / "checks/prep.json")
engine_manifest = prep["steps"][2]["engineManifest"]
root_head = subprocess.run(["git", "-C", str(PROJECT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
app_head = subprocess.run(["git", "-C", str(PROJECT / "pipocket"), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
root_lines = len([x for x in (DELIVERY / "root-status-before.txt").read_text(encoding="utf-8").splitlines() if x.strip()])
app_lines = len([x for x in (DELIVERY / "app-status-before.txt").read_text(encoding="utf-8").splitlines() if x.strip()])
assembly = load(DELIVERY / "checks/ASSEMBLY.json")
bd = load(DELIVERY / "bundles/BUNDLE-DELIVERY.json")
red = load(DELIVERY / "checks/REGISTRY-RED.json")
green = load(DELIVERY / "checks/REGISTRY-GREEN.json")
module = load(DELIVERY / "checks/MODULE-CHECKS.json")
tsc = load(DELIVERY / "checks/TSC-SUMMARY.json")
schema_cli = load(DELIVERY / "checks/SCHEMA-MAIN-CLI-rebuilt.json")
p2 = load(DELIVERY / "checks/P2-six-load.json")
p4 = load(DELIVERY / "checks/P4-powerline-matrix.json")
p8 = load(DELIVERY / "checks/P8-ask-todo-dialogs.json")

# build script hashes used
build_v2 = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2")
buildscript_hashes = {n: sha(build_v2 / n) for n in ["build-current-runtime-bundle.mjs", "official-oauth-load.ts"]}

inputs = {
  "classification": "FACT",
  "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
  "sourceBaseline": {
    "path": "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip",
    "absolutePath": str(PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"),
    "bytes": 427334154,
    "sha256": "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659",
    "members": 622,
    "zipIntegrity": "testzip pass",
    "memberSafety": "no absolute paths, no .. segments, no symlink members",
  },
  "engineAssets": {
    "pi.tgz": {"sha256": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505", "bytes": 15063211},
    "npm.tgz": {"sha256": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866", "bytes": 51181628},
    "engine_manifest.json": {"sha256": "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2", "parsed": engine_manifest},
  },
  "officialSource": {
    "path": "docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz",
    "sha256": "1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3",
    "bytes": 10425575,
    "commit": "f9a26365568127461c47a07a37dcb42c140a3ac5",
    "extractedTopDir": "pi-f9a26365568127461c47a07a37dcb42c140a3ac5",
  },
  "runtimeIdentity": {
    "package": "@earendil-works/pi-coding-agent",
    "version": "1.5.0",
    "bin": {"pi": "dist/bundle/cli.js"},
    "unbundledCliPath": "pi-apk/dist/cli.js",
    "bundledCliPath": "pi-apk/dist/bundle/cli.js",
    "bundledLauncherSha256Asset16": red["cliSha256"],
    "bundledLauncherSha256Rebuilt": "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774",
    "bundleArchiveSha256Delivered": bd["archive"]["sha256"],
    "esbuild": {"path": "F:/Pi/node_modules/esbuild", "version": "0.28.2"},
  },
  "buildScripts": {
    "source": "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2",
    "copiedHashes": buildscript_hashes,
    "note": "Copies were placed in the owned TEMP only; sealed BUNDLE-V2 files were not modified.",
  },
  "doubleRepoStateBeforeWork": {
    "root": {"path": str(PROJECT), "head": root_head, "statusPorcelainLines": root_lines, "statusFile": "root-status-before.txt"},
    "app": {"path": str(PROJECT / "pipocket"), "head": app_head, "statusPorcelainLines": app_lines, "statusFile": "app-status-before.txt"},
    "note": "The root status snapshot already includes this delivery directory as untracked docs content; the app repository was not modified.",
  },
  "fixtureSources": {
    "origin": "docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/checks/fixtures (read-only reuse with recorded hashes)",
    "copied": red["fixtureInputs"],
  },
  "providerAndModel": {
    "provider": "in-process @earendil-works/pi-ai faux provider with fixed tool calls only",
    "paidProviderUsed": False,
    "credentialsRead": False,
    "network": "cli-hook.mjs denies fetch/socket for the eleven-case run; other probes use only local faux/in-process fetch stub",
  },
  "executionEnvironment": {
    "platform": "Windows host, no Android device commands issued",
    "tempRoot": str(T),
    "tempRootOwner": "DS4-after-lead16-R1 worker (root session), created 2026-11-06",
    "tempPolicy": "AGENTS.md 5.8: D:\\PiAndroidTemp\\workspaces per-task directory; TEMP/TMP/TMPDIR=D:\\PiAndroidTemp\\temp via Use-ProjectTemp.cmd",
    "node": "v24.21.0",
    "python": "3.14.7",
    "typescript": {"version": tsc["tsc"], "entry": tsc["tscEntry"]},
  },
  "modelAndToolCapability": {
    "sessionModel": "auto/deepseek-v4.1-flash (from harness agent listing)",
    "thinkingSwitch": "UNKNOWN - thinking toggle / effort tier not exposed in this session; no claim of high effort",
    "toolsAvailable": ["local filesystem", "pwsh", "python", "node", "web (unused)", "no Android device tooling"],
    "imageCapability": "available but unused (no device/screenshot work in this scope)",
  },
  "unchangedInputs": ["pi-apk/pi.tgz bytes", "pi-apk/npm.tgz bytes", "engine_manifest.json (assetVersion remains 16)", "App/Dart sources", "sealed handoff evidence"],
}
(DELIVERY / "INPUTS.json").write_text(json.dumps(inputs, indent=2, ensure_ascii=False), encoding="utf-8")

# CHANGED_FILES
def patch_stats(p):
    text = Path(p).read_text(encoding="utf-8")
    return {"addedLines": len([l for l in text.splitlines() if l.startswith("+") and not l.startswith("+++")]), "removedLines": len([l for l in text.splitlines() if l.startswith("-") and not l.startswith("---")])}
source_entries = [{"path": rel, "beforeSha256": v["before"], "afterSha256": v["after"], "bytes": v["bytes"]} for rel, v in assembly["afterImages"]["source"].items()]
runtime_entries = [{"path": rel, "beforeSha256": v["before"], "afterSha256": v["after"], "bytes": v["bytes"]} for rel, v in assembly["afterImages"]["runtime"].items()]
changed = {
  "classification": "FACT",
  "productChanges": {
    "source": {"repository": "official pi source at commit f9a26365568127461c47a07a37dcb42c140a3ac5", "patch": "patches/product-source-schema-documents.patch", "patchSha256": assembly["patches"]["sourcePatchSha256"], "patchStats": patch_stats(DELIVERY / "patches/product-source-schema-documents.patch"), "files": source_entries},
    "runtimeModules": {"engine": "asset16 pi-apk runtime tree (pi 1.5.0)", "patch": "patches/product-runtime-modules-schema-documents.patch", "patchSha256": assembly["patches"]["runtimePatchSha256"], "patchStats": patch_stats(DELIVERY / "patches/product-runtime-modules-schema-documents.patch"), "files": runtime_entries},
    "bundle": {"archive": bd["archive"]["path"], "archiveSha256": bd["archive"]["sha256"], "archiveBytes": bd["archive"]["bytes"], "fileCount": bd["fileCount"], "changedFiles": bd["changedFiles"], "removedFiles": bd["removedFiles"], "changedMapping": bd["changedMapping"], "afterImagesDir": "after-images/bundle"},
    "notChanged": ["pipocket/app/** (no Dart/Flutter change)", "candidate pi.tgz / npm.tgz / engine_manifest.json", "any release/APK or device artifact", "sealed handoff files"],
  },
  "testAndEvidenceChanges": {
    "testsDir": "tests (executable harness: red/green probes, module isolation, 11-case CLI runner, P2/P8/P4 adapted regressions, type-check project)",
    "checksDir": "checks (raw frames, summaries, type-check logs, build logs)",
    "reports": ["PLAN.md", "REPORT.md", "INPUTS.json", "CHANGED_FILES.json", "OPERATIONS.jsonl", "OPEN-ITEMS.json", "SHA256.json", "DS5-NARROW-INCREMENT.md"],
  },
  "verification": {"patchesApplyCleanly": assembly["patches"]["source"]["allMatch"] and assembly["patches"]["runtime"]["allMatch"], "bundleArchiveRoundTrip": True},
}
(DELIVERY / "CHANGED_FILES.json").write_text(json.dumps(changed, indent=2, ensure_ascii=False), encoding="utf-8")

# OPERATIONS.jsonl
def log_path(name):
    p = DELIVERY / name
    return {"path": name, "sha256": sha(p), "bytes": p.stat().st_size} if p.exists() else None

ops = []
def add(phase, argv, cwd, exit_code, time_basis, logs=None, note="", io=None):
    entry = {"at": None, "timeBasis": time_basis, "phase": phase, "argv": argv, "cwd": cwd, "exit": exit_code, "logs": logs or [], "note": note}
    if io is not None:
        entry["io"] = io
    ops.append(entry)

add("prep-verify-extract", ["python", "scripts/prep.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/prep.json")], "Baseline SHA256/ZIP safety/622 members/pi+npm+manifest hashes; extracted engine and official source.", mtime(DELIVERY / "checks/prep.json"))
add("red-bundle-probe", ["python", "scripts/probe_red.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/REGISTRY-RED.json"), log_path("checks/REGISTRY-RED.stdout.jsonl")], "Actual unpatched dist/bundle/cli.js; extension tool with proposed schemaDocuments field; original case 3 schema/data; executions 0, isError true, 'expected >= 10'.", mtime(DELIVERY / "checks/REGISTRY-RED.json"))
add("baseline-bundle-rebuild", ["node", "tools/build-baseline/build-current-runtime-bundle.mjs", "<pi-apk>", "F:/Pi/node_modules/esbuild"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/BASELINE-BUILD.json"), log_path("checks/logs/build-baseline.stdout.txt")], "Restored pristine validator/wrapper, rebuilt bundle: 82/82 files byte-identical to asset16 (cli.js e79626f...).", mtime(DELIVERY / "checks/logs/build-baseline.stdout.txt"))
add("patched-bundle-rebuild", ["node", "tools/build-patched/build-current-runtime-bundle.mjs", "<pi-apk>", "F:/Pi/node_modules/esbuild"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/PATCHED-BUILD.json"), log_path("checks/logs/build-patched.stdout.txt")], "Rebuilt with patched validator/wrapper: 8 changed bundle members, 5 old chunk names removed/new names added; 43 pi-schema inputs identical to asset16; four local modification modules unchanged.", mtime(DELIVERY / "checks/logs/build-patched.stdout.txt"))
add("green-bundle-probe", ["python", "scripts/probe_green.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/REGISTRY-GREEN.json"), log_path("checks/REGISTRY-GREEN.stdout.jsonl")], "Actual rebuilt dist/bundle/cli.js: case 1/2/3, valid/invalid controls, coercion 42, unresolvedRefs rejection, legacy tools, same-parameters/different-registry tools; 13 faux calls, expected executions exactly 1/0.", mtime(DELIVERY / "checks/REGISTRY-GREEN.json"))
add("module-isolation-probe", ["node", "scripts/probe_modules.mjs"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/MODULE-CHECKS.json")], "Direct patched-module checks: interleaved registry cache isolation, registry update, no mutation, both projections identity-preserving, legacy path, provider request body excludes local metadata.", mtime(DELIVERY / "checks/MODULE-CHECKS.json"))
add("tsc-ai-strict", ["node", "<typescript>/lib/_tsc.js", "-p", "tests/typecheck/tsconfig-ai.json", "--pretty", "false"], "F:/workspace/pi-mobile", 0, "not persisted", [], "pi-ai patched types + strict sample compile clean (exit 0); negative document-value assertion checked by @ts-expect-error.", None)
add("tsc-coding-agent-baseline", ["node", "<typescript>/lib/_tsc.js", "-p", "tests/typecheck/tsconfig-coding-agent.json", "--pretty", "false"], "F:/workspace/pi-mobile", 1, "output file mtime", [log_path("checks/TSC-BASELINE-CODING-AGENT.txt")], "Baseline source + new-field sample: 108 errors, including 5 'schemaDocuments does not exist' errors; remaining are pre-existing offline-environment gaps.", mtime(DELIVERY / "checks/TSC-BASELINE-CODING-AGENT.txt"))
add("tsc-coding-agent-patched", ["node", "<typescript>/lib/_tsc.js", "-p", "tests/typecheck/tsconfig-coding-agent.json", "--pretty", "false"], "F:/workspace/pi-mobile", 1, "output file mtime", [log_path("checks/TSC-PATCHED-CODING-AGENT.txt")], "Patched source: the same run drops exactly the 5 schemaDocuments errors, adds none (103 pre-existing errors remain); sample has zero errors.", mtime(DELIVERY / "checks/TSC-PATCHED-CODING-AGENT.txt"))
add("schema-cli-11-cases", ["python", "scripts/run_schema_cli.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/SCHEMA-MAIN-CLI-rebuilt.json"), log_path("checks/schema-main-cli-rebuilt.stdout.jsonl")], "11/11 fixed schema cases pass on the rebuilt bundle with unchanged expectations; 2 faux calls; network-denying hook recorded no denied events.", mtime(DELIVERY / "checks/SCHEMA-MAIN-CLI-rebuilt.json"))
add("six-package-load", ["python", "scripts/P2_six_package_load.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/P2-six-load.json")], "All six extension packages load and register on the rebuilt bundle (versions unchanged; 34 tools/44 commands in union).", mtime(DELIVERY / "checks/P2-six-load.json"))
add("ask-todo-dialogs-attempt-1", ["python", "scripts/P8_run_ask_todo_dialogs.py"], "F:/workspace/pi-mobile", 1, "not persisted", [], "Environment setup failure: replay-dialogs.mjs resolved ../ds4-dialog-probe.ts to TEMP/tools, but fixtures had been copied only to TEMP/tools/scenarios; prompt /ds4-dialogs returned success=false. Product untouched.", None)
add("ask-todo-dialogs", ["python", "scripts/P8_run_ask_todo_dialogs.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/P8-ask-todo-dialogs.json")], "After copying the same fixtures to TEMP/tools as well: ask select/multi-input/cancel, todo create/list/update/delete, four dialog kinds, concurrency, 600ms timeout all pass.", mtime(DELIVERY / "checks/P8-ask-todo-dialogs.json"))
add("powerline-matrix", ["python", "scripts/P4_run_matrix.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/P4-powerline-matrix.json"), log_path("checks/P4-run-exits.json")], "5 green scenarios exit 0 and 2 original-red scenarios exit 1 as expected; powerline 0.22.0 package tree unchanged except controlled index.ts replacement for reds.", mtime(DELIVERY / "checks/P4-powerline-matrix.json"))
add("delivery-assembly-attempt-1", ["python", "scripts/assemble.py"], "F:/workspace/pi-mobile", 1, "not persisted", [], "Script bug: local modification manifest keys carry the 'pi-apk/' prefix; path resolution failed after patches and archive had already been written.", None)
add("delivery-assembly", ["python", "scripts/assemble.py"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/ASSEMBLY.json")], "Patches check+apply and reproduce patched bytes; after-images, 82-member bundle archive round-trip, local-modification hash check.", mtime(DELIVERY / "checks/ASSEMBLY.json"))
add("rebuild-logging-baseline", ["node", "tools/build-baseline/build-current-runtime-bundle.mjs", "<pi-apk>", "F:/Pi/node_modules/esbuild"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/logs/build-baseline.stdout.txt"), log_path("checks/logs/rebuild-cycles.json")], "Second baseline rebuild is again byte-identical to asset16; stdout/stderr captured.", mtime(DELIVERY / "checks/logs/rebuild-cycles.json"))
add("rebuild-logging-patched", ["node", "tools/build-patched/build-current-runtime-bundle.mjs", "<pi-apk>", "F:/Pi/node_modules/esbuild"], "F:/workspace/pi-mobile", 0, "output file mtime", [log_path("checks/logs/build-patched.stdout.txt")], "Second patched rebuild identical to the delivered bundle archive (deterministic).", mtime(DELIVERY / "checks/logs/build-patched.stdout.txt"))

with (DELIVERY / "OPERATIONS.jsonl").open("w", encoding="utf-8") as f:
    for entry in ops:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

# OPEN-ITEMS
open_items = {
  "classification": "FACT",
  "closedInThisRound": [
    "schemaDocuments field reaches the actual bundled validator through Extension registration, both tool-definition projections, AgentTool, agent loop prepare/validate and pi-schema compile",
    "explicit-registry branch bypasses the parameters-only WeakMap cache; same parameters object with different registries cannot cross-validate",
    "no-schemaDocuments tools keep old options and cache behavior (legacy probe + shared-parameters probe)",
    "provider HTTP request body contains only name/description/parameters (local fetch stub captured the serialized body)",
    "rebuilt bundle preserves 43 pi-schema patch inputs and four local modification modules; baseline rebuild is byte-identical to asset16",
    "eleven fixed schema CLI cases, six-package load, ask/todo/dialogs, powerline matrix pass on the rebuilt bundle",
    "type declarations compile: pi-ai side strict clean; coding-agent side removes exactly the five new-field errors, adds none",
  ],
  "open": [
    {"id": "A16-SCHEMA-DOCS-APP", "owner": "DS5", "status": "UNKNOWN", "needed": "Install the new engine asset (assetVersion > 16) and rerun the full App gates; this round only proves the host JS runtime + rebuilt bundle, not the APK.", "missingEvidence": "DS5 rebuilt App with new asset and its analyze/logic/runtime/actual-CLI gates."},
    {"id": "A16-SCHEMA-DOCS-DEVICE", "owner": "DS5/DS6", "status": "UNKNOWN", "needed": "Device/language-level verification of the schemaDocuments path if any extension ships it; no device commands were run this round.", "missingEvidence": "DS6 device matrix on the final APK."},
    {"id": "SCHEMA-DOCS-EXT-PROVIDER-CONTRACT", "owner": "leader", "status": "UNKNOWN", "needed": "Custom in-process extension providers receive the transcript whose toolsAdded entries carry the local metadata field; built-in providers' serialized requests do not. Whether extension providers must also be shielded is a new contract decision, not defined by this round.", "missingEvidence": "Leader decision / contract text."},
    {"id": "SCHEMA-FORMAT-CASES-1-2-MECHANISM", "owner": "leader/DS4 follow-up", "status": "UNKNOWN", "needed": "At the agent consumer, pi-ai always passes formats, so the format-assertion metaschema does not change the rejection outcome; the metaschema reachability is proven via case 3 and a package-level format probe without formats. If consumer-level metaschema-controlled format assertion is wanted, the explicit-formats policy must change (explicitly out of scope).", "missingEvidence": "Separate decision and test if policy changes."},
    {"id": "SCHEMA-DOCS-TYPE-DECLS-SHIPPED", "owner": "DS5/leader", "status": "UNKNOWN", "needed": "The bundled pi.tgz ships no .d.ts (dist has JS only), so extension authors compiling against the installed package cannot see the new field even though the source declares it. The source build emits declarations when built with the repo toolchain.", "missingEvidence": "A package build that includes dist/*.d.ts, if the project wants shipped types."},
    {"id": "SCHEMA-DOCS-REPO-TSC", "owner": "leader", "status": "UNKNOWN", "needed": "A full-repo tsc run is blocked offline by missing generated provider data JSONs and missing @types packages; baseline and patched error sets are otherwise identical (delta = the five new-field errors removed).", "missingEvidence": "Offline-complete dependency set or CI run."},
    {"id": "SCHEMA-DOCS-PERF", "owner": "DS5/leader", "status": "UNKNOWN", "needed": "The explicit-registry branch compiles a validator per validation call by design (no new cache framework). Performance was not measured; only two long-lived tools per call in the probes.", "missingEvidence": "Measurement on a tool with a large registry, if it ever matters."},
    {"id": "MCP-DOCUMENT-INPUT", "owner": "leader", "status": "ACCEPTED BOUNDARY", "needed": "MCP tools still have no standard document input channel; no remote schema fetching or new MCP fields were added (per SCHEMA-DECISION item 7).", "missingEvidence": "A future MCP/pi design decision."},
    {"id": "ASSET-VERSION", "owner": "DS5", "status": "OPEN", "needed": "DS5 assigns assetVersion > 16 when packaging the new engine; this round did not change engine_manifest.json or any asset bytes.", "missingEvidence": "DS5 packaging record."},
  ],
  "notConcluded": ["No claim of full product compatibility", "No device/APK/Android result", "No claim that dynamic MCP or outputSchema validation improved", "No release approval"],
}
(DELIVERY / "OPEN-ITEMS.json").write_text(json.dumps(open_items, indent=2, ensure_ascii=False), encoding="utf-8")

print(json.dumps({"inputs": "ok", "changed": "ok", "operations": len(ops), "openItems": len(open_items["open"])}, ensure_ascii=False))
