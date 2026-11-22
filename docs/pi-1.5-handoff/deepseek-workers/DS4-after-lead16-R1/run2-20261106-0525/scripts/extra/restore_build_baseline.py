
from pathlib import Path
import hashlib, io, json, os, shutil, subprocess, tarfile, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
BUNDLE = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\BUNDLE-V2")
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

# 1) copy build companion file required by scriptDir lookup
companion = BUNDLE / "official-oauth-load.ts"
assert companion.is_file()
companions = {}
for d in ["build-baseline", "build-patched"]:
    dst = ROOT / "tools" / d / "official-oauth-load.ts"
    shutil.copyfile(companion, dst)
    companions[d] = sh(dst)

# 2) restore shipped bundle from own extracted pi.tgz (same fixed input)
pi_tgz = ROOT / "src/app/assets/engine/pi.tgz"
assert sh(pi_tgz) == "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"
raw = pi_tgz.read_bytes()
target = ROOT / "root/runtime"
with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
    for m in tar.getmembers():
        assert (target / m.name).resolve().is_relative_to(target.resolve()), m.name
    tar.extractall(target, filter="data")
bundle_dir = engine / "dist/bundle"
before = json.loads((checks / "baseline-files.json").read_text(encoding="utf-8"))["bundleBefore"]
restored = {p.relative_to(bundle_dir).as_posix(): sh(p) for p in sorted(bundle_dir.rglob("*")) if p.is_file()}
assert restored == before, sorted(k for k in set(restored) | set(before) if restored.get(k) != before.get(k))[:10]
print(json.dumps({"restore": "PASS", "files": len(restored), "cliSha256": restored["cli.js"]}))

# 3) baseline rebuild again
build_dir = ROOT / "tools/build-baseline"
assert (build_dir / "official-oauth-load.ts").is_file()
build_argv = [NODE, str(build_dir / "build-current-runtime-bundle.mjs"), str(engine), ESBUILD]
r = subprocess.run(build_argv, cwd=build_dir, capture_output=True, text=True, encoding="utf-8", timeout=300)
(checks / "logs").mkdir(parents=True, exist_ok=True)
(checks / "logs/build-baseline.stdout.txt").write_text(r.stdout, encoding="utf-8")
(checks / "logs/build-baseline.stderr.txt").write_text(r.stderr, encoding="utf-8")
assert r.returncode == 0, (r.returncode, r.stderr[-3000:])
meta_path = build_dir / "BUILD-METAFILES.json"
assert meta_path.is_file(), meta_path
metafiles = json.loads(meta_path.read_text(encoding="utf-8"))
inputs = sorted({name for m in metafiles for name in m["inputs"]})
after = {p.relative_to(bundle_dir).as_posix(): sh(p) for p in sorted(bundle_dir.rglob("*")) if p.is_file()}
diffs = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
schema_inputs = sorted(n for n in inputs if "/pi-schema/" in n.replace("\\", "/"))
assert not diffs, diffs[:20]
assert len(after) == 82, len(after)
cli_sha = sha((bundle_dir / "cli.js").read_bytes())
assert cli_sha == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774", cli_sha
baseline_record = {
    "argv": build_argv, "cwd": str(build_dir), "exit": r.returncode,
    "files": len(after), "unchanged": len(after) - len(diffs), "diffs": diffs,
    "metafile": str(meta_path), "metafileSha256": sh(meta_path), "metafileInputs": len(inputs),
    "schemaInputCount": len(schema_inputs), "schemaInputs": schema_inputs,
    "companionFiles": {"official-oauth-load.ts": sh(BUNDLE / "official-oauth-load.ts")},
    "cliSha256": cli_sha,
    "stdout": "checks/logs/build-baseline.stdout.txt", "stdoutSha256": sh(checks / "logs/build-baseline.stdout.txt"),
    "stderr": "checks/logs/build-baseline.stderr.txt", "stderrSha256": sh(checks / "logs/build-baseline.stderr.txt"),
    "scope": "Rebuild of asset16 runtime tree with BUNDLE-V2 official build-current-runtime-bundle.mjs + official-oauth-load.ts companion; must be byte-identical to shipped bundle.",
}
(checks / "BASELINE-BUILD.json").write_text(json.dumps(baseline_record, indent=2), encoding="utf-8")
log_op("baseline-bundle-rebuild", build_argv, str(build_dir), r.returncode,
       [{"path": "checks/BASELINE-BUILD.json", "sha256": sh(checks / "BASELINE-BUILD.json")},
        {"path": "checks/logs/build-baseline.stdout.txt", "sha256": sh(checks / "logs/build-baseline.stdout.txt")}],
       f"Baseline rebuild byte-identical to asset16: {len(after)}/{len(after)} files; cli e79626f2...; metafile inputs {len(inputs)}; pi-schema inputs {len(schema_inputs)}; companion official-oauth-load.ts copied ({companions}).")
print(json.dumps({"baselineBuild": "PASS", "files": len(after), "unchanged": len(after) - len(diffs),
                  "metafileInputs": len(inputs), "schemaInputCount": len(schema_inputs),
                  "cliSha256": cli_sha, "buildStdout": r.stdout.strip()}, ensure_ascii=False))
