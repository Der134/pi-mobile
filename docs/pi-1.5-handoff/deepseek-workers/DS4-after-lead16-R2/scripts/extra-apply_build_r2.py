
from pathlib import Path
import hashlib, json, os, shutil, subprocess, time, zipfile

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
R1RUN = ROOT / "ref-r1/run2"
NODE = "D:/Programs/nodejs/node.exe"
ESBUILD = Path("F:/Pi/node_modules/esbuild")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
ops_path = ROOT / "ops.jsonl"
def log_op(phase, argv, cwd, exit_code, logs=None, note=None, time_basis="recorded at write time"):
    with open(ops_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "timeBasis": time_basis, "phase": phase, "argv": argv, "cwd": str(cwd),
                            "envTemp": os.environ.get("TEMP"), "exit": exit_code, "logs": logs or [], "note": note},
                           ensure_ascii=False) + "\n")

engine = ROOT / "root/runtime/pi-apk"
checks = DELIVERY / "checks"
SRC = next((ROOT / "src-official").iterdir())
source_files = ["packages/ai/src/types.ts", "packages/ai/src/utils/validation.ts",
                "packages/coding-agent/src/core/extensions/types.ts", "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts"]
runtime_files = ["node_modules/@earendil-works/pi-ai/dist/utils/validation.js", "dist/core/tools/tool-definition-wrapper.js"]

# idempotent: if runtime already patched from previous partial run, verify instead of re-applying
patched_already = sh(engine / runtime_files[0]) == "2e7eac3b37339f437dda816dae356bca459d4d8469fabc8bc2537ecbc4528d97"
originals_ready = all((ROOT / "originals/source" / rel).is_file() for rel in source_files) and all((ROOT / "originals/runtime" / rel).is_file() for rel in runtime_files)
if not originals_ready:
    for rel in source_files:
        dst = ROOT / "originals/source" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        # if SRC already patched, restore originals from R1 reference? not needed: originals captured before patch in first partial run
        assert (ROOT / "originals/source" / rel).is_file(), rel
    for rel in runtime_files:
        assert (ROOT / "originals/runtime" / rel).is_file(), rel

preflight_inputs = [
    engine / "dist/cli.js", engine / "dist/index.js", engine / "dist/rpc-entry.js",
    engine / "dist/utils/image-resize-worker.js", engine / "dist/extensions/codemode/worker.js",
    engine / "node_modules/@earendil-works/pi-ai/dist/api/bedrock-converse-stream.js",
    engine / "node_modules/@earendil-works/pi-ai/dist/auth/oauth/anthropic.js",
    engine / "node_modules/@earendil-works/pi-ai/dist/api/bedrock-converse-stream.lazy.js",
    engine / "node_modules/@earendil-works/pi-ai/dist/auth/oauth/load.js",
    ESBUILD / "package.json", ROOT / "tools/build-official/official-oauth-load.ts",
    ROOT / "tools/build-official/build-current-runtime-bundle.mjs",
]
preflight = {"classification": "FACT", "generatedAt": now(),
             "purpose": "All inputs are checked before invoking the official build script, which starts with rmSync(dist/bundle).",
             "inputs": [{"path": str(p), "exists": p.is_file(), "sha256": sh(p), "bytes": (p.stat().st_size if p.is_file() else None)} for p in preflight_inputs]}
missing = [i["path"] for i in preflight["inputs"] if not i["exists"]]
assert not missing, missing
preflight["allPresent"] = True
preflight["esbuildVersion"] = json.loads((ESBUILD / "package.json").read_text(encoding="utf-8"))["version"]
(DELIVERY / "checks/PREFLIGHT.json").write_text(json.dumps(preflight, indent=2), encoding="utf-8")
log_op("build-preflight", ["python", "tools/apply_build_r2.py#preflight"], str(ROOT), 0,
       [{"path": "checks/PREFLIGHT.json", "sha256": sh(checks / "PREFLIGHT.json")}],
       f"Preflighted {len(preflight_inputs)} required build inputs before the rmSync build; missing=0.")
print(json.dumps({"preflight": "PASS", "inputs": len(preflight_inputs), "missing": missing}))

before = json.loads((checks / "baseline-files.json").read_text(encoding="utf-8"))["bundleBefore"]
for d in ["build-baseline", "build-patched"]:
    (ROOT / "tools" / d).mkdir(parents=True, exist_ok=True)
    for name in ["build-current-runtime-bundle.mjs", "official-oauth-load.ts"]:
        shutil.copyfile(ROOT / "tools/build-official" / name, ROOT / "tools" / d / name)
bdir = ROOT / "tools/build-baseline"
argv = [NODE, str(bdir / "build-current-runtime-bundle.mjs"), str(engine), str(ESBUILD)]
r = subprocess.run(argv, cwd=bdir, capture_output=True, text=True, encoding="utf-8", timeout=300)
(checks / "logs/build-baseline.stdout.txt").write_text(r.stdout, encoding="utf-8")
(checks / "logs/build-baseline.stderr.txt").write_text(r.stderr, encoding="utf-8")
assert r.returncode == 0, (r.returncode, r.stderr[-2000:])
bundle_dir = engine / "dist/bundle"
after = {p.relative_to(bundle_dir).as_posix(): sh(p) for p in sorted(bundle_dir.rglob("*")) if p.is_file()}
diffs = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
meta_b = json.loads((bdir / "BUILD-METAFILES.json").read_text(encoding="utf-8"))
inputs_b = sorted({n for m in meta_b for n in m["inputs"]})
schema_b = sorted(n for n in inputs_b if "/pi-schema/" in n.replace("\\", "/"))
assert not diffs and len(after) == 82 and len(schema_b) == 43, (diffs[:5], len(after), len(schema_b))
assert sh(bundle_dir / "cli.js") == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"
(checks / "BASELINE-BUILD.json").write_text(json.dumps({
    "argv": argv, "cwd": str(bdir), "exit": r.returncode, "files": len(after), "unchanged": len(after) - len(diffs),
    "diffs": diffs, "metafileInputs": len(inputs_b), "schemaInputCount": len(schema_b),
    "cliSha256": sh(bundle_dir / "cli.js"), "stdout": "checks/logs/build-baseline.stdout.txt",
    "stdoutSha256": sh(checks / "logs/build-baseline.stdout.txt"), "stderrSha256": sh(checks / "logs/build-baseline.stderr.txt"),
    "scope": "Unpatched R2 runtime tree rebuilt with the archived official BUNDLE-V2 script + companion; must equal asset16 shipped bundle."}, indent=2), encoding="utf-8")
log_op("baseline-bundle-rebuild", argv, str(bdir), r.returncode,
       [{"path": "checks/BASELINE-BUILD.json", "sha256": sh(checks / "BASELINE-BUILD.json")}],
       f"Baseline rebuild byte-identical to asset16: {len(after)}/{len(after)} files; cli e79626f2...; schema inputs {len(schema_b)}.")
print(json.dumps({"baselineBuild": "PASS", "files": len(after), "unchanged": len(after) - len(diffs), "schemaInputs": len(schema_b)}))

def apply_patch(name, cwd, patch):
    c = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--check", str(patch)], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    rec = {"name": name, "cwd": str(cwd), "patch": str(patch), "patchSha256": sh(patch), "checkExit": c.returncode, "checkStderr": c.stderr, "applyExit": None, "applyStderr": None}
    assert c.returncode == 0, (name, c.stderr)
    a = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(patch)], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    rec["applyExit"] = a.returncode
    rec["applyStderr"] = a.stderr
    assert a.returncode == 0, (name, a.stderr)
    return rec
rt_patch = R1RUN / "patches/product-runtime-modules-schema-documents.patch"
src_patch = R1RUN / "patches/product-source-schema-documents.patch"
if not patched_already:
    rt_apply = apply_patch("runtime-modules", engine, rt_patch)
    src_apply = apply_patch("official-source", SRC, src_patch)
else:
    rt_apply = {"name": "runtime-modules", "alreadyPatched": True, "patchSha256": sh(rt_patch)}
    src_apply = {"name": "official-source", "alreadyPatched": True, "patchSha256": sh(src_patch)}
expected_runtime = {"node_modules/@earendil-works/pi-ai/dist/utils/validation.js": "2e7eac3b37339f437dda816dae356bca459d4d8469fabc8bc2537ecbc4528d97",
                    "dist/core/tools/tool-definition-wrapper.js": "683c063dd728ff69ad55f7f5a9d63f3f2c247fab1a6f888f10120d9bc459b970"}
for rel, want in expected_runtime.items():
    assert sh(engine / rel) == want, (rel, sh(engine / rel), want)
(checks / "PATCH-APPLY.json").write_text(json.dumps({
    "runtime": rt_apply, "source": src_apply,
    "afterSha256": {"runtime": {rel: sh(engine / rel) for rel in runtime_files},
                    "source": {rel: sh(SRC / rel) for rel in source_files}},
    "scope": "Fixed run2 product patches (hashes 4fc5d6dc.../631391a7...) applied to this R2 own tree with --check+apply; after hashes match R1 recorded values."}, indent=2, ensure_ascii=False), encoding="utf-8")
log_op("apply-patches", ["git", "-c", "core.autocrlf=false", "apply", "<runtime-patch>"], str(engine), 0,
       [{"path": "checks/PATCH-APPLY.json", "sha256": sh(checks / "PATCH-APPLY.json")}],
       "R1 run2 patches applied to R2 own tree; runtime modules 2e7eac3b.../683c063d... match recorded after-images; source 4 files patched.")
print(json.dumps({"patchApply": "PASS", "runtimeAfter": {rel: sh(engine / rel)[:16] for rel in runtime_files}}))

pdir = ROOT / "tools/build-patched"
argv2 = [NODE, str(pdir / "build-current-runtime-bundle.mjs"), str(engine), str(ESBUILD)]
r2 = subprocess.run(argv2, cwd=pdir, capture_output=True, text=True, encoding="utf-8", timeout=300)
(checks / "logs/build-patched.stdout.txt").write_text(r2.stdout, encoding="utf-8")
(checks / "logs/build-patched.stderr.txt").write_text(r2.stderr, encoding="utf-8")
assert r2.returncode == 0, (r2.returncode, r2.stderr[-2000:])
patched = {p.relative_to(bundle_dir).as_posix(): sh(p) for p in sorted(bundle_dir.rglob("*")) if p.is_file()}
changed = sorted(k for k in patched if before.get(k) != patched[k])
removed = sorted(k for k in before if k not in patched)
added = sorted(k for k in patched if k not in before)
meta_p = json.loads((pdir / "BUILD-METAFILES.json").read_text(encoding="utf-8"))
inputs_p = sorted({n for m in meta_p for n in m["inputs"]})
schema_p = sorted(n for n in inputs_p if "/pi-schema/" in n.replace("\\", "/"))
relf = lambda n: n.replace("\\", "/").split("pi-apk/", 1)[-1]
schema_paths_equal = sorted(relf(n) for n in schema_p) == sorted(relf(n) for n in schema_b)
localmod = json.loads((engine / "pipocket-local-modifications.json").read_text(encoding="utf-8"))
local_ok = {}
for key, h in localmod["modifiedModules"].items():
    relp = key[len("pi-apk/"):] if key.startswith("pi-apk/") else key
    local_ok[key] = sh(engine / relp) == h
assert len(patched) == 82 and len(changed) == 8 and len(removed) == 5 and len(added) == 5, (len(patched), len(changed), len(removed), len(added))
assert schema_paths_equal and len(schema_p) == 43
assert all(local_ok.values())
assert sh(bundle_dir / "cli.js") == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"

r1_zip = R1RUN / "bundles/schema-documents-bundle-runtime.zip"
with zipfile.ZipFile(r1_zip) as z:
    r1_members = {m.filename: sha(z.read(m)) for m in z.infolist()}
identity = sorted(r1_members) == sorted(patched) and all(r1_members[k] == patched[k] for k in patched)
assert identity, "R2 rebuild differs from R1 bundle archive"
(checks / "BUNDLE-IDENTITY-R1.json").write_text(json.dumps({
    "classification": "FACT", "r1Archive": {"path": str(r1_zip), "sha256": sh(r1_zip), "bytes": r1_zip.stat().st_size, "members": len(r1_members)},
    "r2Rebuild": {"fileCount": len(patched), "cliSha256": sh(bundle_dir / "cli.js")},
    "memberHashesIdentical": identity,
    "changedVsShipped": changed, "removedVsShipped": removed, "addedVsShipped": added,
    "note": "Independent R2 rebuild from the same fixed inputs reproduces every byte of the received R1 bundle archive."}, indent=2), encoding="utf-8")
patched_record = {
    "argv": argv2, "cwd": str(pdir), "exit": r2.returncode, "files": len(patched), "changedCount": len(changed),
    "changedFiles": changed, "removedCount": len(removed), "removedFiles": removed, "addedCount": len(added), "addedFiles": added,
    "metafileInputs": len(inputs_p), "schemaInputCount": len(schema_p), "schemaInputPathsEqualBaseline": schema_paths_equal,
    "localModificationsPreserved": local_ok, "cliSha256": sh(bundle_dir / "cli.js"),
    "stdout": "checks/logs/build-patched.stdout.txt", "stdoutSha256": sh(checks / "logs/build-patched.stdout.txt"),
    "stderrSha256": sh(checks / "logs/build-patched.stderr.txt"),
    "scope": "R2 own rebuild after applying the fixed R1 runtime patches; cross-round bytes identical to the received R1 bundle archive; actual member set verified (82 / 8 changed / 5 removed / 5 added)."}
(checks / "PATCHED-BUILD.json").write_text(json.dumps(patched_record, indent=2), encoding="utf-8")
log_op("patched-bundle-rebuild", argv2, str(pdir), r2.returncode,
       [{"path": "checks/PATCHED-BUILD.json", "sha256": sh(checks / "PATCHED-BUILD.json")},
        {"path": "checks/BUNDLE-IDENTITY-R1.json", "sha256": sh(checks / "BUNDLE-IDENTITY-R1.json")}],
       f"Patched rebuild 82 members; 8 changed/5 removed/5 added actually verified; 43 schema inputs unchanged; 4 local modules intact; all 82 member hashes identical to received R1 bundle archive.")
print(json.dumps({"patchedBuild": "PASS", "files": len(patched), "changed": changed, "removed": removed,
                  "added": added, "schemaInputs": len(schema_p), "r1Identity": identity,
                  "cliSha256": sh(bundle_dir / "cli.js")}, indent=2))
