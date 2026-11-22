
from pathlib import Path
import difflib, hashlib, json, os, shutil, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
OLD = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1")
NODE = "D:/Programs/nodejs/node.exe"
ESBUILD = "F:/Pi/node_modules/esbuild"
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

engine = ROOT / "root/runtime/pi-apk"
checks = DELIVERY / "checks"
SRC = next((ROOT / "src-official").iterdir())
source_files = [
    "packages/ai/src/types.ts",
    "packages/ai/src/utils/validation.ts",
    "packages/coding-agent/src/core/extensions/types.ts",
    "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts",
]
runtime_files = ["node_modules/@earendil-works/pi-ai/dist/utils/validation.js", "dist/core/tools/tool-definition-wrapper.js"]
runtime_patch = ROOT / "reused/patches/product-runtime-modules-schema-documents.patch"
source_patch = ROOT / "reused/patches/product-source-schema-documents.patch"
assert runtime_patch.is_file() and source_patch.is_file()

def apply_patch(name, cwd, patch):
    cmd_check = ["git", "-c", "core.autocrlf=false", "apply", "--check", str(patch)]
    cmd_apply = ["git", "-c", "core.autocrlf=false", "apply", str(patch)]
    c = subprocess.run(cmd_check, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    rec = {"name": name, "cwd": str(cwd), "patch": str(patch), "patchSha256": sh(patch),
           "checkArgv": cmd_check, "checkExit": c.returncode, "checkStderr": c.stderr,
           "applyArgv": cmd_apply, "applyExit": None, "applyStderr": None}
    assert c.returncode == 0, (name, c.stderr)
    a = subprocess.run(cmd_apply, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    rec["applyExit"] = a.returncode
    rec["applyStderr"] = a.stderr
    assert a.returncode == 0, (name, a.stderr)
    return rec

runtime_apply = apply_patch("runtime-modules", engine, runtime_patch)
source_apply = apply_patch("official-source", SRC, source_patch)

# verify after hashes against independently expected values
expected_runtime = {
    "node_modules/@earendil-works/pi-ai/dist/utils/validation.js": "2e7eac3b37339f437dda816dae356bca459d4d8469fabc8bc2537ecbc4528d97",
    "dist/core/tools/tool-definition-wrapper.js": "683c063dd728ff69ad55f7f5a9d63f3f2c247fab1a6f888f10120d9bc459b970",
}
for rel, want in expected_runtime.items():
    got = sh(engine / rel)
    assert got == want, (rel, got, want)
runtime_apply["afterSha256"] = {rel: sh(engine / rel) for rel in runtime_files}
runtime_apply["expectedAfterSha256"] = expected_runtime

# source after hashes: cross-check against prior delivery after-images (read-only reference)
source_after = {}
for rel in source_files:
    got = sh(SRC / rel)
    prior = OLD / "after-images/source" / rel
    source_after[rel] = {"after": got, "priorAfterImageSha256": sh(prior), "matchesPriorAfterImage": got == sh(prior)}
    assert source_after[rel]["matchesPriorAfterImage"], (rel, source_after[rel])
source_apply["afterSha256"] = {k: v["after"] for k, v in source_after.items()}

# regenerate unified diffs from originals -> patched and compare to reused patch bytes
def regenerate(rel_files, originals_root, patched_root):
    text = ""
    for rel in rel_files:
        a = (originals_root / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        b = (patched_root / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        body = "".join(difflib.unified_diff(a, b, fromfile="a/" + rel, tofile="b/" + rel, n=3))
        if body and not body.endswith("\n"):
            body += "\n"
        text += body
    return text
regen_runtime = regenerate(runtime_files, ROOT / "originals/runtime", engine)
regen_source = regenerate(source_files, ROOT / "originals/source", SRC)
runtime_repro = regen_runtime == runtime_patch.read_text(encoding="utf-8")
source_repro = regen_source == source_patch.read_text(encoding="utf-8")
assert runtime_repro and source_repro, (runtime_repro, source_repro)

(checks / "PATCH-APPLY.json").write_text(json.dumps({
    "runtime": runtime_apply, "source": source_apply,
    "regeneratedPatchMatchesReused": {"runtime": runtime_repro, "source": source_repro},
    "scope": "Reused candidate patches from prior DS4-R1 delivery (unreviewed) were checked against SCHEMA-DECISION.md, then applied to this own tree; regenerated diffs from this tree's originals reproduce the patch bytes.",
}, indent=2, ensure_ascii=False), encoding="utf-8")
log_op("apply-patches", ["git", "-c", "core.autocrlf=false", "apply", "<runtime-patch>"],
       str(engine), 0, [{"path": "checks/PATCH-APPLY.json", "sha256": sh(checks / "PATCH-APPLY.json")}],
       "Runtime 2 modules and official-source 4 files patched with --check+apply; after hashes match independent expected values; regenerated diffs byte-equal to reused patch.")

# ---------- patched rebuild ----------
before = json.loads((checks / "baseline-files.json").read_text(encoding="utf-8"))["bundleBefore"]
baseline_meta = json.loads((ROOT / "tools/build-baseline/BUILD-METAFILES.json").read_text(encoding="utf-8"))
baseline_inputs = sorted({n for m in baseline_meta for n in m["inputs"]})
baseline_schema = sorted(n for n in baseline_inputs if "/pi-schema/" in n.replace("\\", "/"))
assert len(baseline_schema) == 43, len(baseline_schema)

build_dir = ROOT / "tools/build-patched"
assert (build_dir / "official-oauth-load.ts").is_file()
build_argv = [NODE, str(build_dir / "build-current-runtime-bundle.mjs"), str(engine), ESBUILD]
r = subprocess.run(build_argv, cwd=build_dir, capture_output=True, text=True, encoding="utf-8", timeout=300)
(checks / "logs/build-patched.stdout.txt").write_text(r.stdout, encoding="utf-8")
(checks / "logs/build-patched.stderr.txt").write_text(r.stderr, encoding="utf-8")
assert r.returncode == 0, (r.returncode, r.stderr[-3000:])
meta_path = build_dir / "BUILD-METAFILES.json"
assert meta_path.is_file()
metafiles = json.loads(meta_path.read_text(encoding="utf-8"))
inputs = sorted({n for m in metafiles for n in m["inputs"]})
after = {p.relative_to(engine / "dist/bundle").as_posix(): sh(p) for p in sorted((engine / "dist/bundle").rglob("*")) if p.is_file()}
changed = sorted(k for k in after if before.get(k) != after[k])
removed = sorted(k for k in before if k not in after)
added = sorted(k for k in after if k not in before)
schema_inputs = sorted(n for n in inputs if "/pi-schema/" in n.replace("\\", "/"))
schema_paths_equal = sorted(n.replace("\\", "/").split("pi-apk/", 1)[-1] for n in schema_inputs) == sorted(n.replace("\\", "/").split("pi-apk/", 1)[-1] for n in baseline_schema)
schema_hashes = {n.replace("\\", "/").split("pi-apk/", 1)[-1]: sh(n) for n in schema_inputs}
localmod = json.loads((engine / "pipocket-local-modifications.json").read_text(encoding="utf-8"))
localmod_check = {}
for rel, h in localmod["modifiedModules"].items():
    rel_actual = rel[len("pi-apk/"):] if rel.startswith("pi-apk/") else rel
    actual = sh(engine / rel_actual)
    localmod_check[rel] = {"expected": h, "actual": actual, "match": actual == h}
assert all(v["match"] for v in localmod_check.values()), localmod_check
assert len(after) == 82, len(after)
assert len(changed) == 8 and sorted(added) == sorted(changed), (len(changed), added, changed)
assert len(removed) == 5, removed
assert schema_paths_equal and len(schema_inputs) == 43
cli_sha = sha((engine / "dist/bundle/cli.js").read_bytes())
assert cli_sha == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"
patched_meta_inputs = {n.replace("\\", "/"): sh(n) for n in inputs}
patched_module_inputs = {k.replace("\\", "/"): v for k, v in patched_meta_inputs.items()
                         if "pi-ai/dist/utils/validation.js" in k.replace("\\", "/") or "tool-definition-wrapper.js" in k.replace("\\", "/")}
assert patched_module_inputs, "patched modules missing from metafile inputs"
patched_record = {
    "argv": build_argv, "cwd": str(build_dir), "exit": r.returncode,
    "files": len(after), "changedFiles": changed, "removedFiles": removed, "addedFiles": added,
    "metafile": str(meta_path), "metafileSha256": sh(meta_path), "metafileInputs": len(inputs),
    "schemaInputCount": len(schema_inputs), "schemaInputPathsEqualBaseline": schema_paths_equal,
    "schemaInputs": schema_inputs, "schemaInputHashes": schema_hashes,
    "patchedModuleInputs": patched_module_inputs,
    "localModificationsPreserved": localmod_check,
    "cliSha256": cli_sha,
    "stdout": "checks/logs/build-patched.stdout.txt", "stdoutSha256": sh(checks / "logs/build-patched.stdout.txt"),
    "stderr": "checks/logs/build-patched.stderr.txt", "stderrSha256": sh(checks / "logs/build-patched.stderr.txt"),
    "scope": "Rebuilt from this own runtime tree after the two-module runtime patch, using the official BUNDLE-V2 build script; 43 pi-schema inputs unchanged; four local modification modules preserved; cli launcher unchanged.",
}
(checks / "PATCHED-BUILD.json").write_text(json.dumps(patched_record, indent=2), encoding="utf-8")
log_op("patched-bundle-rebuild", build_argv, str(build_dir), r.returncode,
       [{"path": "checks/PATCHED-BUILD.json", "sha256": sh(checks / "PATCHED-BUILD.json")},
        {"path": "checks/logs/build-patched.stdout.txt", "sha256": sh(checks / "logs/build-patched.stdout.txt")}],
       f"Patched rebuild: {len(changed)} changed bundle members, {len(removed)} old chunk names removed/{len(added)} new added, 43 pi-schema inputs unchanged, 4 local modules preserved, cli {cli_sha}.")
print(json.dumps({"patchedBuild": "PASS", "files": len(after), "changed": changed, "removed": removed,
                  "added": added, "schemaInputs": len(schema_inputs), "cliSha256": cli_sha,
                  "patchedRuntimeModules": runtime_apply["afterSha256"],
                  "sourceAfter": source_apply["afterSha256"]}, indent=2, ensure_ascii=False))
