
from pathlib import Path
import hashlib, io, json, os, shutil, stat, subprocess, tarfile, time, zipfile

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
PROJECT = Path(r"F:\workspace\pi-mobile")
OLD = PROJECT / "docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1"
BUNDLE = PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2"
FIX_SRC = PROJECT / "docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/checks/fixtures/schema-registry"
ESBUILD = Path("F:/Pi/node_modules/esbuild")
NODE = Path("D:/Programs/nodejs/node.exe")
TSC = Path("D:/Programs/cursor/resources/app/extensions/node_modules/typescript/lib/_tsc.js")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")

ops_path = ROOT / "ops.jsonl"
def log_op(phase, argv, cwd, exit_code, logs=None, note=None):
    row = {"at": now(), "phase": phase, "argv": argv, "cwd": str(cwd), "envTemp": os.environ.get("TEMP"),
           "exit": exit_code, "logs": logs or [], "note": note}
    with open(ops_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

assert str(Path(os.environ["TEMP"])).upper() == "D:\\PIANDROIDTEMP\\TEMP", os.environ.get("TEMP")
assert os.environ.get("PI_ANDROID_WORKSPACE_ROOT", "").upper() == "D:\\PIANDROIDTEMP\\WORKSPACES", os.environ.get("PI_ANDROID_WORKSPACE_ROOT")
assert ROOT.is_dir(), ROOT
assert not (DELIVERY / "TEMP.json").exists(), "delivery subdir already has TEMP.json; choose a new nonce"

for d in ["checks/fixtures/schema-registry", "checks/logs", "tools/build-baseline", "tools/build-patched",
          "reused/scripts", "reused/patches", "reused/typecheck", "reused/fixtures", "reused/scenario-fixtures",
          "originals/source", "originals/runtime", "src-official", "root/agent", "root/home", "root/cwd",
          "root/logs", "root/tmp", "scripts", "patches", "after-images", "bundles", "logs"]:
    (ROOT / d).mkdir(parents=True, exist_ok=True)
DELIVERY.mkdir(parents=True, exist_ok=True)
(DELIVERY / "checks").mkdir(exist_ok=True)

log = {"classification": "FACT", "generatedAt": now(), "tempRoot": str(ROOT), "delivery": str(DELIVERY), "steps": []}
def step(label, **kw):
    log["steps"].append({"step": label, **kw})
    print(json.dumps({"step": label, **kw}, ensure_ascii=False), flush=True)

(DELIVERY / "TEMP.json").write_text(json.dumps({
    "root": str(ROOT), "delivery": str(DELIVERY),
    "owner": "DS4-after-lead16-R1 run2 worker (independent re-run) 2026-11-06",
    "createdBy": "scripts/prep2.py",
    "tempEnv": {"TEMP": os.environ["TEMP"], "TMP": os.environ.get("TMP"), "TMPDIR": os.environ.get("TMPDIR")},
    "workspaceRoot": os.environ["PI_ANDROID_WORKSPACE_ROOT"],
    "priorDeliveryReadOnly": str(OLD),
    "oldDeniedRootsTouched": False,
}, indent=2), encoding="utf-8")

status = {}
for label, path in [("root", PROJECT), ("app", PROJECT / "pipocket")]:
    head = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True)
    st = subprocess.run(["git", "-C", str(path), "status", "--porcelain=v1"], capture_output=True, text=True)
    assert head.returncode == 0 and st.returncode == 0
    (DELIVERY / (label + "-status-before.txt")).write_text(st.stdout, encoding="utf-8")
    status[label] = {"head": head.stdout.strip(), "porcelainLines": len([l for l in st.stdout.splitlines() if l.strip()])}
step("repo-state", **status)

source = PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"
assert source.stat().st_size == 427334154, source.stat().st_size
data = source.read_bytes()
assert sha(data) == "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659", sha(data)
del data
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    infos = z.infolist()
    assert len(infos) == 622, len(infos)
    for m in infos:
        p = Path(m.filename)
        assert not p.is_absolute(), m.filename
        assert ".." not in p.parts, m.filename
        assert not stat.S_ISLNK(m.external_attr >> 16), m.filename
    z.extractall(ROOT / "src")
step("baseline-zip", bytes=427334154, sha256=sh(source), members=622, safe=True)

engine = ROOT / "src/app/assets/engine"
assets = {}
for name, expected in [
    ("pi.tgz", "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"),
    ("npm.tgz", "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866"),
]:
    raw = (engine / name).read_bytes()
    assert sha(raw) == expected, (name, sha(raw))
    target = ROOT / "root/runtime"
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            assert (target / m.name).resolve().is_relative_to(target.resolve()), m.name
            assert m.isfile() or m.isdir() or m.issym() or m.islnk(), m.name
        tar.extractall(target, filter="data")
    assets[name] = {"sha256": expected, "bytes": len(raw)}
manifest_raw = (engine / "engine_manifest.json").read_bytes()
assert sha(manifest_raw) == "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2"
step("engine-assets", assets=assets, engineManifest=json.loads(manifest_raw))

runtime = ROOT / "root/runtime"
pkg = json.loads((runtime / "pi-apk/package.json").read_text(encoding="utf-8"))
assert pkg.get("name") == "@earendil-works/pi-coding-agent" and pkg.get("version") == "1.5.0", pkg.get("version")
step("pi-apk-package", pkgName=pkg.get("name"), version=pkg.get("version"), bin=pkg.get("bin"))

official = PROJECT / "docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz"
raw = official.read_bytes()
assert sha(raw) == "1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3", sha(raw)
with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
    for m in tar.getmembers():
        assert not Path(m.name).is_absolute() and ".." not in Path(m.name).parts, m.name
    tar.extractall(ROOT / "src-official", filter="data")
tops = [p for p in (ROOT / "src-official").iterdir() if p.is_dir()]
assert len(tops) == 1, [str(p) for p in tops]
SRC = tops[0]
source_files = [
    "packages/ai/src/types.ts",
    "packages/ai/src/utils/validation.ts",
    "packages/coding-agent/src/core/extensions/types.ts",
    "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts",
]
for rel in source_files:
    assert (SRC / rel).is_file(), rel
step("official-source", bytes=len(raw), sha256=sh(official), extractedAs=SRC.name, sourceFilesPresent=True)

assert NODE.is_file(), NODE
assert ESBUILD.is_dir() and (ESBUILD / "package.json").is_file(), ESBUILD
esbuild_version = json.loads((ESBUILD / "package.json").read_text(encoding="utf-8"))["version"]
assert esbuild_version == "0.28.2", esbuild_version
assert TSC.is_file(), TSC
step("toolchain", node=str(NODE), esbuild=str(ESBUILD), esbuildVersion=esbuild_version, tsc=str(TSC))

originals_source, originals_runtime = {}, {}
runtime_files = ["node_modules/@earendil-works/pi-ai/dist/utils/validation.js", "dist/core/tools/tool-definition-wrapper.js"]
for rel in source_files:
    dst = ROOT / "originals/source" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / rel, dst)
    originals_source[rel] = sh(dst)
for rel in runtime_files:
    dst = ROOT / "originals/runtime" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(runtime / "pi-apk" / rel, dst)
    originals_runtime[rel] = sh(dst)
step("originals-snapshot", source=originals_source, runtime=originals_runtime)

bundle_dir = runtime / "pi-apk/dist/bundle"
bundle_before = {p.relative_to(bundle_dir).as_posix(): sh(p) for p in sorted(bundle_dir.rglob("*")) if p.is_file()}
assert len(bundle_before) == 82, len(bundle_before)
cli_sha = sha((bundle_dir / "cli.js").read_bytes())
assert cli_sha == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774", cli_sha
(DELIVERY / "checks/baseline-files.json").write_text(json.dumps({
    "scope": "Asset16 shipped dist/bundle from pi.tgz (pi 1.5.0 / assetVersion 16), extracted into this own TEMP root; authoritative before-image for rebuild comparison.",
    "bundleBefore": bundle_before, "cliSha256": cli_sha, "fileCount": len(bundle_before),
}, indent=2), encoding="utf-8")
localmod = json.loads((runtime / "pi-apk/pipocket-local-modifications.json").read_text(encoding="utf-8"))
step("shipped-bundle", files=len(bundle_before), cliSha256=cli_sha, localModificationsAssetVersion=localmod.get("assetVersion"))

build_src = BUNDLE / "build-current-runtime-bundle.mjs"
assert build_src.is_file()
for d in ["build-baseline", "build-patched"]:
    shutil.copyfile(build_src, ROOT / "tools" / d / "build-current-runtime-bundle.mjs")
step("bundle-build-script", sha256=sh(build_src), copies=["tools/build-baseline", "tools/build-patched"])

fixtures = {}
for name in ["vocabulary.json", "metaschema-no-validation.json", "format-assertion.json", "format-assertion-false.json", "format-assertion-true.json"]:
    rawf = (FIX_SRC / name).read_bytes()
    (ROOT / "checks/fixtures/schema-registry" / name).write_bytes(rawf)
    fixtures[name] = {"sha256": sha(rawf), "bytes": len(rawf)}
step("schema-fixtures", files=fixtures)

reuse = {}
for name in ["prep.py", "probe_red.py", "probe_green.py", "probe_modules.mjs", "run_schema_cli.py",
             "P2_six_package_load.py", "P4_run_matrix.py", "P8_run_ask_todo_dialogs.py", "assemble.py",
             "write_metadata.py", "cli-hook.mjs", "schema-cli-env.json"]:
    src = OLD / "scripts" / name
    assert src.is_file(), name
    dst = ROOT / "reused/scripts" / name
    shutil.copyfile(src, dst)
    reuse["scripts/" + name] = sh(dst)
for name in ["product-source-schema-documents.patch", "product-runtime-modules-schema-documents.patch"]:
    src = OLD / "patches" / name
    dst = ROOT / "reused/patches" / name
    shutil.copyfile(src, dst)
    reuse["patches/" + name] = sh(dst)
for p in sorted((OLD / "tests/typecheck").rglob("*")):
    if p.is_file():
        rel = p.relative_to(OLD / "tests/typecheck")
        dst = ROOT / "reused/typecheck" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dst)
        reuse["typecheck/" + rel.as_posix()] = sh(dst)
shutil.copyfile(OLD / "checks/baseline-files.json", ROOT / "reused/baseline-files-prior.json")
reuse["checks/baseline-files-prior.json"] = sh(ROOT / "reused/baseline-files-prior.json")
for name in ["SCHEMA-MAIN-CLI.json", "run-cli-schema.py", "cli-hook.mjs", "schema-extension-fixture.mjs", "run-cli-probes.py"]:
    src = BUNDLE / name
    if src.is_file():
        dst = ROOT / "reused" / name
        shutil.copyfile(src, dst)
        reuse["BUNDLE-V2/" + name] = sh(dst)
step("reuse-prior-inputs", use="reference only; adapted copies to be generated with recorded diffs", files=reuse)

scen_src = PROJECT / "docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/scenario-fixtures"
scen = {}
for p in sorted(scen_src.rglob("*")):
    if p.is_file():
        rel = p.relative_to(scen_src)
        dst = ROOT / "reused/scenario-fixtures" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dst)
        scen[rel.as_posix()] = sh(dst)
step("scenario-fixtures", files=scen)

(DELIVERY / "checks/prep.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
log_op("prep-verify-extract", ["python", "tools/prep2.py"], str(ROOT), 0,
       [{"path": "checks/prep.json", "sha256": sh(DELIVERY / "checks/prep.json")}],
       "Candidate zip (7deca59b...)/622 members/ZIP safety; pi+npm+manifest hashes; extracted engine (pi-apk 1.5.0) and official source f9a2636; pristine 4+2 originals; shipped bundle 82-file snapshot; BUNDLE-V2 build script and fixtures copied; prior delivery inputs copied as reference.")
print(json.dumps({"prep": "done", "tempRoot": str(ROOT), "delivery": str(DELIVERY),
                  "officialSource": SRC.name, "bundleFiles": len(bundle_before), "cliSha256": cli_sha}, indent=2))
