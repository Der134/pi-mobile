
from pathlib import Path
import hashlib, json, os, shutil, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
NODE = "D:/Programs/nodejs/node.exe"
TSC_JS = Path("D:/Programs/cursor/resources/app/extensions/node_modules/typescript/lib/_tsc.js")
TSC_PKG = TSC_JS.parent.parent / "package.json"
P = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
ops_path = ROOT / "ops.jsonl"
def log_op(phase, argv, cwd, exit_code, logs=None, note=None):
    with open(ops_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "phase": phase, "argv": argv, "cwd": str(cwd), "envTemp": os.environ.get("TEMP"),
                            "exit": exit_code, "logs": logs or [], "note": note}, ensure_ascii=False) + "\n")

SRC = next((ROOT / "src-official").iterdir())
source_files = ["packages/ai/src/types.ts", "packages/ai/src/utils/validation.ts",
                "packages/coding-agent/src/core/extensions/types.ts", "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts"]
tc = ROOT / "typecheck"
if tc.exists():
    shutil.rmtree(tc)
shutil.copytree(DELIVERY / "tests/typecheck", tc)
assert (tc / ".." / "src-official" / SRC.name).resolve() == SRC.resolve()
assert (ROOT / "node_modules/@types/node/index.d.ts").is_file()
tsc_version = json.loads(TSC_PKG.read_text(encoding="utf-8"))["version"]
logs = DELIVERY / "checks/logs"
logs.mkdir(parents=True, exist_ok=True)

patched_expected = {rel: sh(SRC / rel) for rel in source_files}
def run_tsc(label, config):
    argv = [NODE, str(TSC_JS), "-p", str(tc / config), "--pretty", "false"]
    r = subprocess.run(argv, cwd=tc, capture_output=True, text=True, encoding="utf-8", timeout=900)
    (logs / (label + ".stdout.txt")).write_text(r.stdout, encoding="utf-8")
    (logs / (label + ".stderr.txt")).write_text(r.stderr, encoding="utf-8")
    return r, argv
def err_lines(r):
    return [l for l in r.stdout.splitlines() if ": error TS" in l]

ai, ai_argv = run_tsc("tsc-ai-strict", "tsconfig-ai.json")
assert ai.returncode == 0, (ai.returncode, ai.stdout[-3000:])
baseline = patched = base_argv = None
try:
    for rel in source_files:
        shutil.copyfile(ROOT / "originals/source" / rel, SRC / rel)
    baseline, base_argv = run_tsc("tsc-coding-agent-baseline", "tsconfig-coding-agent.json")
    applied = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(ROOT / "ref-r1/run2/patches/product-source-schema-documents.patch")],
                             cwd=SRC, capture_output=True, text=True, encoding="utf-8")
    assert applied.returncode == 0, applied.stderr
    assert all(sh(SRC / rel) == patched_expected[rel] for rel in source_files)
    patched, patch_argv = run_tsc("tsc-coding-agent-patched", "tsconfig-coding-agent.json")
finally:
    if any(sh(SRC / rel) != patched_expected[rel] for rel in source_files):
        for rel in source_files:
            shutil.copyfile(ROOT / "originals/source" / rel, SRC / rel)
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(ROOT / "ref-r1/run2/patches/product-source-schema-documents.patch")],
                       cwd=SRC, capture_output=True, text=True, encoding="utf-8")
        assert all(sh(SRC / rel) == patched_expected[rel] for rel in source_files), "source tree not restored to patched"

base_errs = err_lines(baseline)
patch_errs = err_lines(patched)
removed = [l for l in base_errs if l not in patch_errs]
added = [l for l in patch_errs if l not in base_errs]
def classify(errs):
    import re
    by_code = {}
    for line in errs:
        m = re.search(r"error (TS\d+):", line)
        code = m.group(1) if m else "unknown"
        by_code[code] = by_code.get(code, 0) + 1
    return by_code
base_codes = classify(base_errs)
patch_codes = classify(patch_errs)
base_schema = [l for l in base_errs if "schemaDocuments" in l]
patch_schema = [l for l in patch_errs if "schemaDocuments" in l]
ts2307 = [l for l in patch_errs if "TS2307" in l]
non_2307 = [l for l in patch_errs if "TS2307" not in l and "error TS" in l]
strict_files = {}
for name in ["package.json", "sample-ai.ts", "sample-coding-agent.ts", "tsconfig-ai.json", "tsconfig-coding-agent.json", "tsconfig.base.json"]:
    p = DELIVERY / "tests/typecheck" / name
    assert p.is_file()
    strict_files["tests/typecheck/" + name] = {"sha256": sh(p), "bytes": p.stat().st_size, "absolutePath": str(p)}
official_tar = P / "C1-R4/archives/pi-official.tgz"
summary = {
    "classification": "FACT",
    "generatedAt": now(),
    "scope": "Type evidence with accurate layering. The strict pi-ai sample and the same-offline-environment coding-agent delta passed; the full coding-agent tsc did NOT pass and is not claimed.",
    "tsc": {"version": tsc_version, "entry": str(TSC_JS), "entrySha256": sh(TSC_JS)},
    "typeEnvironment": {"kind": "directory junction to local offline dependency tree (test harness only, not shipped)",
                        "junction": str(ROOT / "node_modules"), "target": r"F:\Pi\node_modules",
                        "packages": {"@types/node": "26.6.5", "openai": "7.19.0", "partial-json": "0.1.7", "typebox": "1.3.27", "undici-types": "8.9.0"},
                        "sameEnvironmentForBaselineAndPatched": True},
    "standaloneReplay": {
        "typecheckFilesCopied": strict_files,
        "officialSource": {"tar": str(official_tar), "tarSha256": sh(official_tar), "commit": "f9a26365568127461c47a07a37dcb42c140a3ac5",
                            "expectedExtractDir": "pi-f9a26365568127461c47a07a37dcb42c140a3ac5",
                            "patchedFileHashes": patched_expected},
        "commands": {
            "aiStrict": ai_argv,
            "codingAgentBaseline": base_argv,
            "codingAgentPatched": patch_argv,
        },
        "note": "tests/typecheck configs use relative ../src-official/<commit>/ paths; with the official tarball extracted beside the typecheck dir and the same offline type environment, the six copied files replay these commands. No path editing is needed.",
    },
    "labels": {
        "aiStrictSamplePassed": ai.returncode == 0 and not err_lines(ai),
        "codingAgentSameEnvironmentDeltaPassed": len(added) == 0 and len(removed) == 5,
        "fullCodingAgentTscPassed": False,
        "meaning": "Only the strict ai sample and the same-environment delta (5 schemaDocuments errors removed, 0 added) are claimed. The remaining 91 coding-agent errors are pre-existing offline environment gaps and are not claimed as passing.",
    },
    "aiSide": {"argv": ai_argv, "cwd": str(tc), "exit": ai.returncode, "errors": len(err_lines(ai)),
               "log": "checks/logs/tsc-ai-strict.stdout.txt", "logSha256": sh(logs / "tsc-ai-strict.stdout.txt")},
    "codingAgentSide": {
        "baselineExit": baseline.returncode, "patchedExit": patched.returncode,
        "baselineErrors": len(base_errs), "patchedErrors": len(patch_errs),
        "baselineSchemaDocumentsErrors": len(base_schema), "patchedSchemaDocumentsErrors": len(patch_schema),
        "removedErrors": removed, "removedCount": len(removed), "addedErrors": added, "addedCount": len(added),
        "patchedErrorLayers": {
            "TS2307": len(ts2307),
            "TS2307Meaning": "Cannot find module — offline tarball omits generated provider data JSONs and some @types packages",
            "nonTS2307": [{"line": l} for l in non_2307],
            "nonTS2307ByCode": classify(non_2307),
            "total": len(patch_errs),
        },
        "baselineErrorLayers": {"byCode": base_codes, "total": len(base_errs)},
        "logs": {"baseline": "checks/logs/tsc-coding-agent-baseline.stdout.txt", "baselineSha256": sh(logs / "tsc-coding-agent-baseline.stdout.txt"),
                 "patched": "checks/logs/tsc-coding-agent-patched.stdout.txt", "patchedSha256": sh(logs / "tsc-coding-agent-patched.stdout.txt")},
    },
    "conclusion": "Strict ai sample passes. In the same offline environment the patch removes exactly five schemaDocuments errors and adds none (96->91); the remaining 91 errors are pre-existing offline gaps (87 TS2307 plus four others). Full coding-agent tsc is NOT passed and remains an environment/UNKNOWN item.",
}
assert summary["labels"]["aiStrictSamplePassed"] is True
assert len(base_schema) == 5 and len(patch_schema) == 0 and len(added) == 0 and len(removed) == 5
assert len(patch_errs) == 91 and len(base_errs) == 96, (len(base_errs), len(patch_errs))
assert len(ts2307) == 87, len(ts2307)
(DELIVERY / "checks/TSC-SUMMARY.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
log_op("tsc-typecheck-r2", ai_argv, str(tc), 0,
       [{"path": "checks/TSC-SUMMARY.json", "sha256": sh(DELIVERY / "checks/TSC-SUMMARY.json")},
        {"path": "checks/logs/tsc-coding-agent-baseline.stdout.txt", "sha256": sh(logs / "tsc-coding-agent-baseline.stdout.txt")},
        {"path": "checks/logs/tsc-coding-agent-patched.stdout.txt", "sha256": sh(logs / "tsc-coding-agent-patched.stdout.txt")}],
       f"tsc {tsc_version}: ai strict sample exit 0 (no errors); coding-agent same-env delta baseline {len(base_errs)} -> patched {len(patch_errs)}, removed 5 schemaDocuments, added 0; full tsc NOT passed (87 TS2307 + {len(non_2307)} others remain); accurate layering recorded.")
print(json.dumps({"tscR2": "done", "labels": summary["labels"], "base": len(base_errs), "patched": len(patch_errs),
                  "baseSchema": len(base_schema), "patchSchema": len(patch_schema), "ts2307": len(ts2307),
                  "nonTS2307": non_2307, "nonByCode": classify(non_2307)}, indent=2, ensure_ascii=False))
