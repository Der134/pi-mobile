
from pathlib import Path
import hashlib, json, os, shutil, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
NODE = "D:/Programs/nodejs/node.exe"
TSC_JS = Path("D:/Programs/cursor/resources/app/extensions/node_modules/typescript/lib/_tsc.js")
TSC_PKG = TSC_JS.parent.parent / "package.json"
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
ops_path = ROOT / "ops.jsonl"
def log_op(phase, argv, cwd, exit_code, logs=None, note=None):
    with open(ops_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "phase": phase, "argv": argv, "cwd": str(cwd),
                            "envTemp": os.environ.get("TEMP"), "exit": exit_code,
                            "logs": logs or [], "note": note}, ensure_ascii=False) + "\n")

SRC = next((ROOT / "src-official").iterdir())
source_files = [
    "packages/ai/src/types.ts",
    "packages/ai/src/utils/validation.ts",
    "packages/coding-agent/src/core/extensions/types.ts",
    "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts",
]
tc = ROOT / "typecheck"
src_tc = ROOT / "reused/typecheck"
for p in sorted(src_tc.rglob("*")):
    if p.is_file():
        rel = p.relative_to(src_tc)
        dst = tc / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dst)
harness = {str(p.relative_to(tc)).replace("\\", "/"): sh(p) for p in sorted(tc.rglob("*")) if p.is_file()}
assert (tc / ".." / "src-official" / SRC.name).resolve() == SRC.resolve()
assert (ROOT / "node_modules/@types/node/index.d.ts").is_file()
tsc_version = json.loads(TSC_PKG.read_text(encoding="utf-8"))["version"] if TSC_PKG.is_file() else "unknown"
logs = DELIVERY / "checks/logs"
logs.mkdir(parents=True, exist_ok=True)
patched_expected = {rel: sh(SRC / rel) for rel in source_files}
assert all(patched_expected.values())

def run_tsc(label, config):
    argv = [NODE, str(TSC_JS), "-p", str(tc / config), "--pretty", "false"]
    r = subprocess.run(argv, cwd=tc, capture_output=True, text=True, encoding="utf-8", timeout=900)
    (logs / (label + ".stdout.txt")).write_text(r.stdout, encoding="utf-8")
    (logs / (label + ".stderr.txt")).write_text(r.stderr, encoding="utf-8")
    return r, argv

def err_lines(r):
    return [l for l in r.stdout.splitlines() if ": error TS" in l]

ai, ai_argv = run_tsc("tsc-ai-strict", "tsconfig-ai.json")
assert ai.returncode == 0, (ai.returncode, ai.stdout[-3000:], ai.stderr[-2000:])
print(json.dumps({"tscAi": "PASS", "exit": ai.returncode}))

baseline = patched = None
baseline_errs = patched_errs = None
try:
    originals = ROOT / "originals/source"
    for rel in source_files:
        shutil.copyfile(originals / rel, SRC / rel)
    assert all(sh(SRC / rel) == sh(originals / rel) for rel in source_files)
    baseline, base_argv = run_tsc("tsc-coding-agent-baseline", "tsconfig-coding-agent.json")
    patch = ROOT / "reused/patches/product-source-schema-documents.patch"
    applied = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(patch)],
                             cwd=SRC, capture_output=True, text=True, encoding="utf-8")
    assert applied.returncode == 0, applied.stderr
    assert all(sh(SRC / rel) == patched_expected[rel] for rel in source_files)
    patched, patch_argv = run_tsc("tsc-coding-agent-patched", "tsconfig-coding-agent.json")
finally:
    if any(sh(SRC / rel) != patched_expected[rel] for rel in source_files):
        for rel in source_files:
            shutil.copyfile(ROOT / "originals/source" / rel, SRC / rel)
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(ROOT / "reused/patches/product-source-schema-documents.patch")],
                       cwd=SRC, capture_output=True, text=True, encoding="utf-8")
        assert all(sh(SRC / rel) == patched_expected[rel] for rel in source_files), "source tree not restored to patched"

baseline_errs = err_lines(baseline)
patched_errs = err_lines(patched)
base_schema = [l for l in baseline_errs if "schemaDocuments" in l]
patch_schema = [l for l in patched_errs if "schemaDocuments" in l]
removed = [l for l in baseline_errs if l not in patched_errs]
added = [l for l in patched_errs if l not in baseline_errs]
sample_patched = [l for l in patched_errs if "sample-coding-agent.ts" in l]
summary = {
    "classification": "FACT", "generatedAt": now(), "tsc": tsc_version, "tscEntry": str(TSC_JS),
    "harness": {"path": str(tc), "files": harness,
                "tsconfigBaseOptions": "strict/verbatimModuleSyntax/erasableSyntaxOnly/NodeNext/noEmit; workspace paths mapped to official source checkout; harness configs unchanged from prior delivery (zero path adaptation needed; relative ../src-official resolves in this own TEMP)"},
    "typeEnvironment": {"path": "node_modules/@types/node", "packageSha256": sh(ROOT / "node_modules/@types/node/package.json"), "evidence": "checks/TYPE-ENV.json", "note": "offline @types/node so tsconfig types:[node] resolves; same for baseline and patched runs"},
    "aiSide": {"argv": ai_argv, "cwd": str(tc), "exit": ai.returncode,
               "log": "checks/logs/tsc-ai-strict.stdout.txt", "logSha256": sh(logs / "tsc-ai-strict.stdout.txt"),
               "note": "pi-ai patched types + strict sample compile clean; sample includes @ts-expect-error negative assertion for a non-schema document value."},
    "codingAgentSide": {
        "argv": patch_argv, "cwd": str(tc),
        "baselineExit": baseline.returncode, "patchedExit": patched.returncode,
        "baselineErrors": len(baseline_errs), "patchedErrors": len(patched_errs),
        "baselineSchemaDocumentsErrors": len(base_schema), "patchedSchemaDocumentsErrors": len(patch_schema),
        "removedErrors": removed, "addedErrors": added, "sampleErrorsInPatchedRun": len(sample_patched),
        "baselineLog": "checks/logs/tsc-coding-agent-baseline.stdout.txt", "baselineLogSha256": sh(logs / "tsc-coding-agent-baseline.stdout.txt"),
        "patchedLog": "checks/logs/tsc-coding-agent-patched.stdout.txt", "patchedLogSha256": sh(logs / "tsc-coding-agent-patched.stdout.txt"),
        "note": "Full coding-agent graph cannot compile offline because the official tarball omits generated provider data JSONs and some @types packages; those gaps are identical in baseline and patched runs.",
    },
    "conclusion": "The patch introduces no new type errors; the strict extension-type sample fails on the baseline because schemaDocuments does not exist on ToolDefinition/AgentTool and has zero errors after the patch.",
}
assert ai.returncode == 0
assert len(base_schema) == 5, base_schema
assert len(patch_schema) == 0, patch_schema
assert len(added) == 0, added
assert len(removed) == 5, removed
assert len(sample_patched) == 0, sample_patched
(DELIVERY / "checks/TSC-SUMMARY.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
log_op("tsc-typecheck", ai_argv, str(tc), 0,
       [{"path": "checks/TSC-SUMMARY.json", "sha256": sh(DELIVERY / "checks/TSC-SUMMARY.json")},
        {"path": "checks/logs/tsc-coding-agent-baseline.stdout.txt", "sha256": sh(logs / "tsc-coding-agent-baseline.stdout.txt")},
        {"path": "checks/logs/tsc-coding-agent-patched.stdout.txt", "sha256": sh(logs / "tsc-coding-agent-patched.stdout.txt")}],
       f"tsc {tsc_version}: ai strict exit 0; coding-agent baseline {len(baseline_errs)} errors incl {len(base_schema)} schemaDocuments; patched {len(patched_errs)} errors with 0 schemaDocuments and 0 added; sample clean.")
print(json.dumps({"tsc": "PASS", "tscVersion": tsc_version, "aiExit": ai.returncode,
                  "baselineErrors": len(baseline_errs), "patchedErrors": len(patched_errs),
                  "baselineSchemaDocs": len(base_schema), "patchedSchemaDocs": len(patch_schema),
                  "removed": len(removed), "added": len(added), "sampleErrorsPatched": len(sample_patched),
                  "sourceTreeFinalHashes": {rel: sh(SRC / rel) for rel in source_files}}, indent=2))
