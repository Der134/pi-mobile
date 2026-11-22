from pathlib import Path
import difflib, hashlib, json, shutil, subprocess, zipfile

DELIVERY = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525")
T = Path(json.loads((DELIVERY / "TEMP.json").read_text(encoding="utf-8"))["root"])
SRC = T / "src-official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5"
APK = T / "root/runtime/pi-apk"
sha = lambda b: hashlib.sha256(b).hexdigest()
sh = lambda p: sha(Path(p).read_bytes())

for d in ["patches", "after-images/source", "after-images/runtime", "after-images/bundle", "bundles", "tests"]:
    (DELIVERY / d).mkdir(parents=True, exist_ok=True)

source_files = [
    "packages/ai/src/types.ts",
    "packages/ai/src/utils/validation.ts",
    "packages/coding-agent/src/core/extensions/types.ts",
    "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts",
]
runtime_files = [
    "node_modules/@earendil-works/pi-ai/dist/utils/validation.js",
    "dist/core/tools/tool-definition-wrapper.js",
]

def unified(original: Path, patched: Path, rel: str) -> str:
    a = original.read_text(encoding="utf-8").splitlines(keepends=True)
    b = patched.read_text(encoding="utf-8").splitlines(keepends=True)
    body = list(difflib.unified_diff(a, b, fromfile="a/" + rel, tofile="b/" + rel, n=3))
    text = "".join(body)
    if text and not text.endswith("\n"):
        text += "\n"
    return text

source_patch = "".join(unified(T / "originals/source" / rel, SRC / rel, rel) for rel in source_files)
runtime_patch = "".join(unified(T / "originals/runtime" / rel, APK / rel, rel) for rel in runtime_files)
(DELIVERY / "patches/product-source-schema-documents.patch").write_text(source_patch, encoding="utf-8", newline="\n")
(DELIVERY / "patches/product-runtime-modules-schema-documents.patch").write_text(runtime_patch, encoding="utf-8", newline="\n")

# verify both patches apply on pristine copies and produce the patched bytes
def verify_patch(name: str, root: Path, files: list[str], original_root: Path, patched_root: Path, patch_rel: str):
    base = T / "patchtest" / name
    if base.exists():
        shutil.rmtree(base)
    for rel in files:
        dst = base / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original_root / rel, dst)
    patch = DELIVERY / patch_rel
    check = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--check", str(patch)], cwd=base, capture_output=True, text=True)
    applied = None
    if check.returncode == 0:
        applied = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(patch)], cwd=base, capture_output=True, text=True)
    matches = {}
    if applied is not None and applied.returncode == 0:
        for rel in files:
            matches[rel] = sh(base / rel) == sh(patched_root / rel)
    return {"patch": patch_rel, "checkExit": check.returncode, "checkStderr": check.stderr, "applyExit": None if applied is None else applied.returncode, "applyStderr": None if applied is None else applied.stderr, "afterImageMatchesPatched": matches, "allMatch": bool(matches) and all(matches.values())}

source_verify = verify_patch("source", SRC, source_files, T / "originals/source", SRC, "patches/product-source-schema-documents.patch")
runtime_verify = verify_patch("runtime", APK, runtime_files, T / "originals/runtime", APK, "patches/product-runtime-modules-schema-documents.patch")

# after-images
after_source = {}
for rel in source_files:
    dst = DELIVERY / "after-images/source" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / rel, dst)
    after_source[rel] = {"before": sh(T / "originals/source" / rel), "after": sh(dst), "bytes": dst.stat().st_size}
after_runtime = {}
for rel in runtime_files:
    dst = DELIVERY / "after-images/runtime" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(APK / rel, dst)
    after_runtime[rel] = {"before": sh(T / "originals/runtime" / rel), "after": sh(dst), "bytes": dst.stat().st_size}

# bundle archive + manifests
bundle_dir = APK / "dist/bundle"
bundle_files = {}
for p in sorted(bundle_dir.rglob("*")):
    if p.is_file():
        bundle_files[p.relative_to(bundle_dir).as_posix()] = sh(p)
archive = DELIVERY / "bundles/schema-documents-bundle-runtime.zip"
if archive.exists():
    archive.unlink()
with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for rel in bundle_files:
        entry = zipfile.ZipInfo(rel, (2026, 11, 6, 0, 0, 0))
        entry.compress_type = zipfile.ZIP_DEFLATED
        entry.external_attr = (0o100755 if rel.endswith(("/cli.js", "/rpc-entry.js")) else 0o100644) << 16
        z.writestr(entry, (bundle_dir / rel).read_bytes())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    readback = {m.filename: sha(z.read(m)) for m in z.infolist()}
assert readback == bundle_files
for rel in bundle_files:
    dst = DELIVERY / "after-images/bundle" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(bundle_dir / rel, dst)

before_manifest = json.loads((DELIVERY / "checks/baseline-files.json").read_text(encoding="utf-8"))
before_bundle = before_manifest["bundleBefore"]
changed = sorted([rel for rel in bundle_files if before_bundle.get(rel) != bundle_files[rel]])
removed = sorted([rel for rel in before_bundle if rel not in bundle_files])

# map changed outputs to inputs through the build metafile
meta = json.loads((T / "tools/build-patched/BUILD-METAFILES.json").read_text(encoding="utf-8"))
output_inputs = {}
for m in meta:
    for output, info in m["outputs"].items():
        output_inputs[output.replace("\\", "/")] = [i.replace("\\", "/") for i in info["inputs"]]
def rel_engine(p: str) -> str:
    p = p.replace("\\", "/")
    idx = p.find("pi-apk/")
    return p[idx + len("pi-apk/"):] if idx >= 0 else p
changed_mapping = {}
for out in output_inputs:
    rel_out = rel_engine(out)
    if rel_out in changed:
        changed_mapping[rel_out] = sorted({rel_engine(i) for i in output_inputs[out] if "pi-ai/dist/utils/validation.js" in rel_engine(i) or "tool-definition-wrapper.js" in rel_engine(i)})

# verify four local modifications preserved (hash equals asset16 manifest)
localmod = json.loads((APK / "pipocket-local-modifications.json").read_text(encoding="utf-8"))
localmod_check = {}
for rel, h in localmod["modifiedModules"].items():
    rel_actual = rel[len("pi-apk/"):] if rel.startswith("pi-apk/") else rel
    actual = sh(APK / rel_actual)
    localmod_check[rel] = {"actualPath": rel_actual, "expected": h, "actual": actual, "match": actual == h}

bundle_delivery = {
    "archive": {"path": "bundles/schema-documents-bundle-runtime.zip", "sha256": sh(archive), "bytes": archive.stat().st_size},
    "fileCount": len(bundle_files),
    "beforeFileCount": len(before_bundle),
    "changedFiles": changed,
    "changedMapping": changed_mapping,
    "removedFiles": removed,
    "beforeFiles": before_bundle,
    "afterFiles": bundle_files,
    "instructions": "Replace all 82 members of pi-apk/dist/bundle with this exact set; do not mix old chunks. dist/bundle/cli.js is the launcher and is unchanged as a file hash, but cli-runtime/index/rpc-entry chunks changed.",
    "scope": "Rebuilt from the patched runtime with the official BUNDLE-V2 build-current-runtime-bundle.mjs; 43 pi-schema inputs identical to asset16; four local modification modules unchanged.",
}
(DELIVERY / "bundles/BUNDLE-DELIVERY.json").write_text(json.dumps(bundle_delivery, indent=2), encoding="utf-8")

# copy executable test harness
for f in ["probe_red.py","probe_green.py","probe_modules.mjs","run_schema_cli.py","P2_six_package_load.py","P8_run_ask_todo_dialogs.py","P4_run_matrix.py","cli-hook.mjs","schema-cli-env.json"]:
    shutil.copyfile(DELIVERY / "scripts" / f, DELIVERY / "tests" / f)
shutil.copytree(DELIVERY / "checks/fixtures", DELIVERY / "tests/fixtures", dirs_exist_ok=True)

summary = {
    "patches": {
        "source": source_verify,
        "runtime": runtime_verify,
        "sourcePatchSha256": sh(DELIVERY / "patches/product-source-schema-documents.patch"),
        "runtimePatchSha256": sh(DELIVERY / "patches/product-runtime-modules-schema-documents.patch"),
    },
    "afterImages": {"source": after_source, "runtime": after_runtime},
    "bundle": {"fileCount": len(bundle_files), "changedCount": len(changed), "changed": changed, "removed": removed, "changedMapping": changed_mapping, "archive": bundle_delivery["archive"]},
    "localModificationsPreserved": localmod_check,
}
(DELIVERY / "checks/ASSEMBLY.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps({"patches": {"source": {k: source_verify[k] for k in ("checkExit","applyExit","allMatch")}, "runtime": {k: runtime_verify[k] for k in ("checkExit","applyExit","allMatch")}}, "bundle": {"files": len(bundle_files), "changed": changed, "removed": removed, "changedMapping": changed_mapping}, "localModificationsPreserved": {k: v["match"] for k,v in localmod_check.items()}}, indent=2))
