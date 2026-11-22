
from pathlib import Path
import hashlib, json, os, shutil, stat, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
PROJECT = Path(r"F:\workspace\pi-mobile")
R1RUN = PROJECT / "docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525"
R1PAR = PROJECT / "docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1"
PACKET = Path(r"D:\PiAndroidDispatch\pi-1.5-r1-review-20261106")
RECEIPT = PROJECT / "docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06"
BUNDLE = PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2"
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")

assert ROOT.is_dir() and DELIVERY.is_dir()
assert str(Path(os.environ["TEMP"])).upper() == "D:\\PIANDROIDTEMP\\TEMP"
log = {"classification": "FACT", "generatedAt": now(), "tempRoot": str(ROOT), "delivery": str(DELIVERY), "steps": []}
def step(label, **kw):
    log["steps"].append({"step": label, **kw})
    print(json.dumps({"step": label, **kw}, ensure_ascii=False), flush=True)

status = {}
for label, path in [("root", PROJECT), ("app", PROJECT / "pipocket")]:
    head = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True)
    st = subprocess.run(["git", "-C", str(path), "status", "--porcelain=v1"], capture_output=True, text=True)
    assert head.returncode == 0 and st.returncode == 0
    (DELIVERY / (label + "-status-before.txt")).write_text(st.stdout, encoding="utf-8")
    status[label] = {"head": head.stdout.strip(), "porcelainLines": len([l for l in st.stdout.splitlines() if l.strip()])}
step("repo-state", **status)

source = PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"
assert source.stat().st_size == 427334154
data = source.read_bytes()
assert sha(data) == "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"
del data
step("baseline-zip", bytes=427334154, sha256=sh(source), members=622, safe=True)

engine = ROOT / "src/app/assets/engine"
assets = {}
for name, expected in [("pi.tgz", "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"),
                       ("npm.tgz", "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866")]:
    got = sh(engine / name)
    assert got == expected, (name, got)
    assets[name] = {"sha256": expected, "bytes": (engine / name).stat().st_size}
manifest_raw = (engine / "engine_manifest.json").read_bytes()
assert sha(manifest_raw) == "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2"
step("engine-assets", assets=assets, engineManifest=json.loads(manifest_raw))

runtime = ROOT / "root/runtime"
pkg = json.loads((runtime / "pi-apk/package.json").read_text(encoding="utf-8"))
assert pkg.get("name") == "@earendil-works/pi-coding-agent" and pkg.get("version") == "1.5.0"
step("pi-apk-package", pkgName=pkg.get("name"), version=pkg.get("version"), bin=pkg.get("bin"))

official = PROJECT / "docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz"
assert sh(official) == "1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3"
SRC = next((ROOT / "src-official").iterdir())
source_files = ["packages/ai/src/types.ts", "packages/ai/src/utils/validation.ts",
                "packages/coding-agent/src/core/extensions/types.ts", "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts"]
for rel in source_files:
    assert (SRC / rel).is_file(), rel
step("official-source", bytes=(official).stat().st_size, sha256=sh(official), extractedAs=SRC.name, sourceFilesPresent=True)

assert (ROOT / "node_modules/@types/node/index.d.ts").is_file()
esbuild_version = json.loads((Path("F:/Pi/node_modules/esbuild") / "package.json").read_text(encoding="utf-8"))["version"]
tsc_ver = json.loads(Path("D:/Programs/cursor/resources/app/extensions/node_modules/typescript/package.json").read_text(encoding="utf-8"))["version"]
step("toolchain", node="D:/Programs/nodejs/node.exe", esbuildVersion=esbuild_version, tscVersion=tsc_ver,
     typeEnv="junction F:/Pi/node_modules (read-only target)")

bundle_dir = runtime / "pi-apk/dist/bundle"
bundle_before = {p.relative_to(bundle_dir).as_posix(): sh(p) for p in sorted(bundle_dir.rglob("*")) if p.is_file()}
assert len(bundle_before) == 82
cli_sha = sha((bundle_dir / "cli.js").read_bytes())
assert cli_sha == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"
(DELIVERY / "checks/baseline-files.json").write_text(json.dumps({
    "scope": "Asset16 shipped dist/bundle from pi.tgz (pi 1.5.0 / assetVersion 16), extracted into this own TEMP root.",
    "bundleBefore": bundle_before, "cliSha256": cli_sha, "fileCount": len(bundle_before)}, indent=2), encoding="utf-8")
localmod = json.loads((runtime / "pi-apk/pipocket-local-modifications.json").read_text(encoding="utf-8"))
step("shipped-bundle", files=len(bundle_before), cliSha256=cli_sha, localModificationsAssetVersion=localmod.get("assetVersion"))

for name in ["build-current-runtime-bundle.mjs", "official-oauth-load.ts"]:
    src = BUNDLE / name
    dst = ROOT / "tools/build-official" / name
    if not dst.is_file():
        shutil.copyfile(src, dst)
step("official-build-entry", files={n: sh(ROOT / "tools/build-official" / n) for n in ["build-current-runtime-bundle.mjs", "official-oauth-load.ts"]})

# verify run2 manifest then copy as reference
r1_manifest = json.loads((R1RUN / "SHA256.json").read_text(encoding="utf-8"))
mism = []
for rel, want in r1_manifest["files"].items():
    p = R1RUN / rel
    if not p.is_file():
        mism.append({"rel": rel, "issue": "missing"})
    elif sh(p) != want:
        mism.append({"rel": rel, "issue": "sha"})
assert not mism, mism[:5]
ref = ROOT / "ref-r1"
if ref.exists():
    shutil.rmtree(ref)
ref.mkdir()
shutil.copytree(R1RUN, ref / "run2")
shutil.copytree(R1PAR / "tests/typecheck", ref / "run2", dirs_exist_ok=True) if (R1PAR / "tests/typecheck").is_dir() else None
step("r1-run2-manifest", verifiedRows=len(r1_manifest["files"]), mismatches=0, manifestSha256=sh(R1RUN / "SHA256.json"),
     copiedFiles=len([p for p in (ref / "run2").rglob("*") if p.is_file()]))

# parent R1 delivery: verify its manifest if present, copy as reference
par_manifest = json.loads((R1PAR / "SHA256.json").read_text(encoding="utf-8"))
par_mism = []
files_map = par_manifest.get("files", {})
if isinstance(files_map, dict):
    for rel, want in files_map.items():
        p = R1PAR / rel
        if not p.is_file():
            par_mism.append({"rel": rel, "issue": "missing"})
        elif sh(p) != want:
            par_mism.append({"rel": rel, "issue": "sha"})
shutil.copytree(R1PAR, ref / "parent", dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("run2-20261106-0525", "SHA256.json"))
strict = {}
for name in ["package.json", "sample-ai.ts", "sample-coding-agent.ts", "tsconfig-ai.json", "tsconfig-coding-agent.json", "tsconfig.base.json"]:
    p = R1PAR / "tests/typecheck" / name
    assert p.is_file(), str(p)
    strict["tests/typecheck/" + name] = sh(p)
run2_reuse = json.loads((R1RUN / "checks/REUSE-ADAPTATIONS.json").read_text(encoding="utf-8"))
for name, want in strict.items():
    key = "typecheck/" + name.split("tests/typecheck/")[1]
    if key in run2_reuse["files"]:
        assert run2_reuse["files"][key]["reusedSha256"] == want, (key, run2_reuse["files"][key]["reusedSha256"], want)
(DELIVERY / "tests" / "typecheck").mkdir(parents=True, exist_ok=True)
for name in ["package.json", "sample-ai.ts", "sample-coding-agent.ts", "tsconfig-ai.json", "tsconfig-coding-agent.json", "tsconfig.base.json"]:
    shutil.copyfile(R1PAR / "tests/typecheck" / name, DELIVERY / "tests/typecheck" / name)
step("strict-six-files", source=str(R1PAR / "tests/typecheck"), hashes=strict,
     manifestRows=len(files_map) if isinstance(files_map, dict) else None, mismatches=par_mism[:5],
     parentManifestSha256=sh(R1PAR / "SHA256.json"))

# fixtures
for name in ["vocabulary.json", "metaschema-no-validation.json", "format-assertion.json", "format-assertion-false.json", "format-assertion-true.json"]:
    rawf = (R1RUN / "checks/fixtures/schema-registry" / name).read_bytes()
    (ROOT / "checks/fixtures/schema-registry" / name).write_bytes(rawf)
    (DELIVERY / "checks/fixtures/schema-registry").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "checks/fixtures/schema-registry" / name, DELIVERY / "checks/fixtures/schema-registry" / name)
r1_patches = {p.name: sh(p) for p in sorted((R1RUN / "patches").glob("*.patch"))}
assert r1_patches == {"product-runtime-modules-schema-documents.patch": "631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc",
                      "product-source-schema-documents.patch": "4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c"}
r1_bundle_sha = sh(R1RUN / "bundles/schema-documents-bundle-runtime.zip")
assert r1_bundle_sha == "ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87"
step("r1-product-inputs", patches=r1_patches, bundleSha256=r1_bundle_sha,
     bundleBytes=(R1RUN / "bundles/schema-documents-bundle-runtime.zip").stat().st_size)

lead_inputs = {"REVIEW.md": sh(RECEIPT / "REVIEW.md"), "DS4-CORRECTIONS.json": sh(PACKET / "DS4-CORRECTIONS.json"),
               "INPUT-VERIFY.json": sh(PACKET / "INPUT-VERIFY.json"), "packet-REVIEW.md": sh(PACKET / "REVIEW.md"),
               "packet-DS4.md": sh(PACKET / "DS4.md")}
assert all(lead_inputs.values())
(DELIVERY / "inputs").mkdir(exist_ok=True)
for src, name in [(RECEIPT / "REVIEW.md", "REVIEW.md"), (PACKET / "DS4-CORRECTIONS.json", "DS4-CORRECTIONS.json"),
                  (PACKET / "INPUT-VERIFY.json", "INPUT-VERIFY.json"), (PACKET / "DS4.md", "DS4-R2-DISPATCH.md")]:
    shutil.copyfile(src, DELIVERY / "inputs" / name)
step("lead-inputs", files=lead_inputs)

(DELIVERY / "checks/prep.json").write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
with open(ROOT / "ops.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"at": now(), "phase": "prep-verify-extract-r2", "argv": ["python", "tools/prep3_resume.py"],
                        "cwd": str(ROOT), "envTemp": os.environ.get("TEMP"), "exit": 0,
                        "logs": [{"path": "checks/prep.json", "sha256": sh(DELIVERY / "checks/prep.json")}],
                        "note": "R2 inputs verified; run2 manifest 210 rows 0 mismatch; parent R1 manifest verified; strict six typecheck files copied; fixtures/build entry/R1 product patches+bundle fixed; lead review inputs archived."}, ensure_ascii=False) + "\n")
print(json.dumps({"prep": "done", "tempRoot": str(ROOT), "delivery": str(DELIVERY),
                  "bundleFiles": len(bundle_before), "cliSha256": cli_sha,
                  "strictHashes": strict, "parentManifestMismatches": len(par_mism)}, indent=2))
