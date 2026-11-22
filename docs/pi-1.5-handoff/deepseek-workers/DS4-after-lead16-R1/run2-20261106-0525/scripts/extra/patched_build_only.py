
from pathlib import Path
import hashlib, json, os, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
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
runtime_files = ["node_modules/@earendil-works/pi-ai/dist/utils/validation.js", "dist/core/tools/tool-definition-wrapper.js"]
expected_runtime = {
    "node_modules/@earendil-works/pi-ai/dist/utils/validation.js": "2e7eac3b37339f437dda816dae356bca459d4d8469fabc8bc2537ecbc4528d97",
    "dist/core/tools/tool-definition-wrapper.js": "683c063dd728ff69ad55f7f5a9d63f3f2c247fab1a6f888f10120d9bc459b970",
}
for rel, want in expected_runtime.items():
    assert sh(engine / rel) == want, (rel, sh(engine / rel))

before = json.loads((checks / "baseline-files.json").read_text(encoding="utf-8"))["bundleBefore"]
baseline_meta = json.loads((ROOT / "tools/build-baseline/BUILD-METAFILES.json").read_text(encoding="utf-8"))
baseline_inputs = sorted({n for m in baseline_meta for n in m["inputs"]})
baseline_schema = sorted(n for n in baseline_inputs if "/pi-schema/" in n.replace("\\", "/"))

build_dir = ROOT / "tools/build-patched"
build_argv = [NODE, str(build_dir / "build-current-runtime-bundle.mjs"), str(engine), ESBUILD]
r = subprocess.run(build_argv, cwd=build_dir, capture_output=True, text=True, encoding="utf-8", timeout=300)
(checks / "logs/build-patched.stdout.txt").write_text(r.stdout, encoding="utf-8")
(checks / "logs/build-patched.stderr.txt").write_text(r.stderr, encoding="utf-8")
assert r.returncode == 0, (r.returncode, r.stderr[-3000:])
meta_path = build_dir / "BUILD-METAFILES.json"
metafiles = json.loads(meta_path.read_text(encoding="utf-8"))
inputs = sorted({n for m in metafiles for n in m["inputs"]})
after = {p.relative_to(engine / "dist/bundle").as_posix(): sh(p) for p in sorted((engine / "dist/bundle").rglob("*")) if p.is_file()}
changed = sorted(k for k in after if before.get(k) != after[k])
removed = sorted(k for k in before if k not in after)
added = sorted(k for k in after if k not in before)
schema_inputs = sorted(n for n in inputs if "/pi-schema/" in n.replace("\\", "/"))
rel_schema = lambda n: n.replace("\\", "/").split("pi-apk/", 1)[-1]
schema_paths_equal = sorted(rel_schema(n) for n in schema_inputs) == sorted(rel_schema(n) for n in baseline_schema)
schema_hashes = {rel_schema(n): sh(engine / n) for n in schema_inputs}
localmod = json.loads((engine / "pipocket-local-modifications.json").read_text(encoding="utf-8"))
localmod_check = {}
for rel, h in localmod["modifiedModules"].items():
    rel_actual = rel[len("pi-apk/"):] if rel.startswith("pi-apk/") else rel
    actual = sh(engine / rel_actual)
    localmod_check[rel] = {"expected": h, "actual": actual, "match": actual == h}

assert len(after) == 82, len(after)
assert len(changed) == 8, changed
assert len(added) == 5 and all(k.startswith("chunks/") for k in added), added
assert len(removed) == 5 and all(k.startswith("chunks/") for k in removed), removed
assert schema_paths_equal and len(schema_inputs) == 43, (schema_paths_equal, len(schema_inputs))
assert all(v["match"] for v in localmod_check.values()), localmod_check
cli_sha = sha((engine / "dist/bundle/cli.js").read_bytes())
assert cli_sha == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774", cli_sha
patched_meta_inputs = {n.replace("\\", "/"): sh(engine / n) for n in inputs}
patched_module_inputs = {k: v for k, v in patched_meta_inputs.items()
                         if "pi-ai/dist/utils/validation.js" in k or "tool-definition-wrapper.js" in k}
assert patched_module_inputs, patched_module_inputs

record = {
    "argv": build_argv, "cwd": str(build_dir), "exit": r.returncode,
    "files": len(after), "changedCount": len(changed), "changedFiles": changed,
    "removedCount": len(removed), "removedFiles": removed, "addedCount": len(added), "addedFiles": added,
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
(checks / "PATCHED-BUILD.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
log_op("patched-bundle-rebuild", build_argv, str(build_dir), r.returncode,
       [{"path": "checks/PATCHED-BUILD.json", "sha256": sh(checks / "PATCHED-BUILD.json")},
        {"path": "checks/logs/build-patched.stdout.txt", "sha256": sh(checks / "logs/build-patched.stdout.txt")}],
       f"Patched rebuild: {len(changed)} changed bundle members (5 new chunk names + 3 entry files), {len(removed)} old chunk names removed, 43 pi-schema inputs unchanged, 4 local modules preserved, cli {cli_sha}.")
print(json.dumps({"patchedBuild": "PASS", "files": len(after), "changed": changed,
                  "removed": removed, "added": added, "schemaInputs": len(schema_inputs),
                  "cliSha256": cli_sha, "localModsPreserved": {k: v["match"] for k, v in localmod_check.items()},
                  "buildStdout": r.stdout.strip()}, indent=2, ensure_ascii=False))
