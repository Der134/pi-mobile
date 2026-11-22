"""DS3-R3 full replay entry.

Rebuilds the whole host test substrate from the sealed fixed inputs into a NEW owned
D-drive task root, then runs every R3 gate and aggregates one exit code:

  37ae zip -> R2 patches -> R3 patch         (R3 work tree)
  37ae zip -> R2 patches                     (pristine R2 tree, red side of P1)
  37ae zip -> R1b patches                    (sealed R1b tree, red side of the gates)
  real Node loopback fixture -> verifier + CLI gates

Nothing sealed is modified: all writes stay under the new task root.  The delivery's own
SHA256 manifest is verified before its bytes are used.  The historical R2 counts
(37 negatives / 41 CLI checks / 9 metadata checks / 10 equivalence pairs) are recorded
separately from the new R3 gates and are never renumbered.

Usage:
  python -B tests/run_all_r3.py [--base D:/PiAndroidTemp/workspaces/DS3-r3-replay-...]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # delivery root (when packaged)
FINAL16 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06")
ZIP37 = FINAL16 / "DS3" / "candidate-script-source.zip"
ZIP_SHA = "37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd"
R2DIR = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2")
R1BDIR = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R1b")
R2_PATCHES = ["DS3-R2-baseline-narrow.patch", "DS3-R2-lifecycle-additions.patch"]
R1B_PATCHES = ["DS3-R1-baseline-narrow.patch", "DS3-R1-lifecycle-additions.patch"]
PY = sys.executable
NODE = "node"
EXCLUDED_SEAL = {"SHA256.json", "checks/SEAL-VERIFY-FINAL.json"}


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_hashes(root: Path, skip=()):
    out = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel in skip or "__pycache__" in rel:
            continue
        out[rel] = sha_file(path)
    return out


def tree_digest(hashes: dict) -> str:
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def run(argv, cwd, timeout=2400):
    started = time.time()
    env = dict(os.environ)
    env["PYTHONPATH"] = str(cwd / "work" / "tools")
    proc = subprocess.run([str(x) for x in argv], cwd=str(cwd), env=env,
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)
    record = {"argv": [str(x) for x in argv], "cwd": str(cwd),
              "startedAtUnix": started, "exit": proc.returncode,
              "stdout": proc.stdout[-12000:], "stderr": proc.stderr[-12000:]}
    print("[%s] exit=%d %s" % (Path(str(argv[0])).name,
                               record["exit"], " ".join(Path(str(x)).name
                                                        for x in argv[1:4])))
    return record


def git_apply(patch: Path, target: Path) -> list:
    steps = []
    for phase in ("--check", None):
        argv = ["git", "-c", "core.autocrlf=false", "apply"]
        if phase:
            argv.append(phase)
        argv.append(str(patch))
        result = run(argv, target)
        result["phase"] = "check" if phase else "apply"
        result["patch"] = patch.name
        steps.append(result)
        if result["exit"] != 0:
            raise SystemExit("git apply failed: %s %s\n%s"
                             % (patch.name, phase, result["stderr"]))
    return steps


def extract_sealed(zip_path: Path, target: Path) -> dict:
    if sha_file(zip_path) != ZIP_SHA:
        raise SystemExit("sealed 37ae zip sha mismatch")
    with zipfile.ZipFile(zip_path) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit("sealed zip CRC failure: " + bad)
        unsafe = []
        for name in archive.namelist():
            info = archive.getinfo(name)
            parts = Path(name).parts
            if Path(name).is_absolute() or ".." in parts or ":" in name:
                unsafe.append({"name": name, "reason": "absolute/traversal"})
            if ((info.external_attr >> 16) & 0o170000) == 0o120000:
                unsafe.append({"name": name, "reason": "symlink"})
        if unsafe:
            raise SystemExit("unsafe sealed members: %r" % (unsafe,))
        archive.extractall(target)
    return {"path": str(zip_path), "sha256": sha_file(zip_path),
            "members": len(zipfile.ZipFile(zip_path).namelist())}


def verify_delivery_seal(allow_unsealed: bool) -> dict:
    path = ROOT / "SHA256.json"
    if not path.exists():
        return {"mode": "staging", "manifestMissing": True, "manifestSha256": None,
                "listed": 0, "problems": [], "unlistedExtras": [], "pass": False,
                "allowedUnsealed": bool(allow_unsealed),
                "note": "delivery manifest is missing: this is an UNSEALED STAGING run. "
                        "It is only allowed with --allow-unsealed and is never a final "
                        "delivery verification."}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    files = manifest["files"]
    problems = []
    for rel, info in files.items():
        target = ROOT / rel
        if not target.is_file():
            problems.append({"path": rel, "problem": "missing"})
        elif sha_file(target) != info["sha256"]:
            problems.append({"path": rel, "problem": "sha256 mismatch"})
    extras = sorted(set(tree_hashes(ROOT, skip=EXCLUDED_SEAL)) - set(files))
    return {"mode": "sealed", "manifestMissing": False,
            "manifestSha256": sha_file(path), "listed": len(files),
            "problems": problems, "unlistedExtras": extras,
            "allowedUnsealed": False,
            "pass": not problems and not extras}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path)
    parser.add_argument("--allow-unsealed", action="store_true",
                        help="STAGING ONLY: allow a run without SHA256.json; the "
                             "FINAL-CHECKS seal gate then records mode=staging / "
                             "manifestMissing=true / pass=false")
    args = parser.parse_args(argv)
    workspace = Path(os.environ.get("PI_ANDROID_WORKSPACE_ROOT",
                                   "D:/PiAndroidTemp/workspaces")).resolve()
    for key in ("TEMP", "TMP", "TMPDIR"):
        if Path(os.environ.get(key, "")).resolve() != Path("D:/PiAndroidTemp/temp").resolve():
            raise SystemExit("environment mismatch: %s (use the D-drive Run entry)" % key)
    if args.base is None:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        nonce = hashlib.sha256(os.urandom(16)).hexdigest()[:8]
        base = workspace / ("DS3-r3-replay-%s-%s" % (stamp, nonce))
    else:
        base = args.base.resolve()
        base.relative_to(workspace)
    if base.exists():
        raise SystemExit("base directory already exists; refusing to reuse: %s" % base)
    base.mkdir(parents=True)
    checks = base / "checks"
    checks.mkdir()
    print("REPLAY-BASE", base)
    operations = []

    # 0. the delivery's own seal must hold before its bytes are used.  A missing manifest
    # is a hard failure (manifestMissing=true, pass=false) unless this is an explicitly
    # labeled staging run (--allow-unsealed), which can never be a final verification.
    delivery_seal = verify_delivery_seal(args.allow_unsealed)
    seal_accepted = bool(delivery_seal["pass"] or (
        delivery_seal.get("manifestMissing") and delivery_seal.get("allowedUnsealed")))
    if not seal_accepted:
        raise SystemExit("delivery seal does not hold: %r" % delivery_seal)

    # 1. copy the delivery test code + patches into the owned root (read-only source)
    shutil.copytree(ROOT / "tests", base / "tests")
    patches_dir = base / "patches"
    patches_dir.mkdir()
    r3_patch_names = [p.name for p in (ROOT / "patches").glob("DS3-R3-*.patch")]
    if not r3_patch_names:
        raise SystemExit("the delivery has no DS3-R3-*.patch")
    for name in r3_patch_names:
        shutil.copy2(ROOT / "patches" / name, patches_dir / name)
    for name in R2_PATCHES:
        shutil.copy2(R2DIR / "patches" / name, patches_dir / name)
    for name in R1B_PATCHES:
        shutil.copy2(R1BDIR / "patches" / name, patches_dir / name)

    # 2. build the three trees
    work = base / "work"
    extract_sealed(ZIP37, work)
    steps = []
    for name in R2_PATCHES:
        steps.extend(git_apply(patches_dir / name, work))
    r2_post = json.loads((R2DIR / "checks" / "post-image-r2.json").read_text(encoding="utf-8"))
    r2_tree = tree_hashes(work)
    if r2_tree != r2_post["files"]:
        raise SystemExit("R2 post-image does not match the sealed manifest")
    pristine = base / "pristine-r2"
    shutil.copytree(work, pristine)

    r3_patches = sorted(patches_dir.glob("DS3-R3-request-contract.patch"))
    if len(r3_patches) != 1:
        raise SystemExit("expected exactly one R3 tool patch, got %r"
                         % [p.name for p in r3_patches])
    for patch in r3_patches:
        steps.extend(git_apply(patch, work))
    r3_post = json.loads((ROOT / "checks" / "post-image-r3.json").read_text(encoding="utf-8"))
    r3_tree = tree_hashes(work)
    if r3_tree != r3_post["files"]:
        raise SystemExit("R3 post-image does not match the delivered post-image")
    if tree_digest(r3_tree) != r3_post["treeSha256"]:
        raise SystemExit("R3 tree digest mismatch")

    r1b = base / "r1b"
    extract_sealed(ZIP37, r1b)
    for name in R1B_PATCHES:
        steps.extend(git_apply(patches_dir / name, r1b))
    r1b_post = json.loads((R1BDIR / "checks" / "post-image.json").read_text(encoding="utf-8"))
    r1b_expected = {rel: info["sha256"] for rel, info in r1b_post["files"].items()}
    r1b_tree = tree_hashes(r1b)
    if r1b_tree != r1b_expected:
        raise SystemExit("R1b tree does not match the sealed R1b post-image")

    # 3. run every gate against the rebuilt trees
    gates = {}

    def record(name, argv_list, cwd=base, timeout=2400):
        step = run(argv_list, cwd, timeout=timeout)
        operations.append(step)
        gates.setdefault(name, []).append(step)
        return step

    record("build-fixtures", [PY, "-X", "utf8", "-B", str(base / "tests" / "build_fixtures.py")])
    record("repro-r1b", [PY, "-X", "utf8", "-B", str(base / "tests" / "repro_r2.py"),
                         "--tree", str(r1b), "--kind", "r1b",
                         "--out", str(checks / "repro-r1b.json")])
    record("repro-r3", [PY, "-X", "utf8", "-B", str(base / "tests" / "repro_r2.py"),
                        "--tree", str(work), "--kind", "r2",
                        "--out", str(checks / "repro-r3.json")])
    record("negatives-37", [PY, "-X", "utf8", "-B", str(base / "tests" / "run_negatives.py"),
                            str(work), str(checks / "negatives-37.json")])
    record("cli-suite", [PY, "-X", "utf8", "-B", str(base / "tests" / "run_cli_suite_r2.py")])
    record("real-request-contract",
           [PY, "-X", "utf8", "-B", str(base / "tests" / "real_request_contract.py"),
            "--out", str(checks / "real-request-contract.json"),
            "--evidence-dir", str(checks / "real-server")])
    record("faux-metadata", [NODE, str(base / "tests" / "faux-metadata-check.mjs"),
                             str(checks / "metadata" / "run1")], cwd=base)
    record("faux-equivalence", [NODE, str(base / "tests" / "faux-equivalence-check.mjs"),
                                str(checks / "equivalence" / "run1")], cwd=base)

    # 4. aggregate: every gate must pass, both by exit code and by its own summary
    repro_r3 = json.loads((checks / "repro-r3.json").read_text(encoding="utf-8"))
    repro_r1b = json.loads((checks / "repro-r1b.json").read_text(encoding="utf-8"))
    negatives = json.loads((checks / "negatives-37.json").read_text(encoding="utf-8"))
    cli = json.loads((checks / "cli-suite-r3.json").read_text(encoding="utf-8"))
    real = json.loads((checks / "real-request-contract.json").read_text(encoding="utf-8"))
    meta = json.loads((checks / "metadata" / "run1" / "metadata-check.json").read_text(encoding="utf-8"))
    equiv = json.loads((checks / "equivalence" / "run1" / "equivalence.json").read_text(encoding="utf-8"))
    r2_historical = {
        "negatives37": {"total": 37, "passed": negatives.get("passed"),
                        "checks": negatives.get("tests"),
                        "failed": negatives.get("failed")},
        "cliOriginal41": cli["summary"]["originalHistorical"],
        "metadataOriginal9": {
            "total": 9,
            "rerun": "subsumed by stronger client-side checks in this R3 run",
            "carriedBy": "checks/metadata/run1/metadata-check.json",
            "failed": [c["name"] for c in meta["checks"] if not c["ok"]]},
        "equivalenceOriginal10": {
            "total": 10,
            "rerun": "re-established as 10 client-byte pairs in this R3 run",
            "carriedBy": "checks/equivalence/run1/equivalence.json",
            "failed": equiv["summary"]["failed"]},
    }
    semantic = {
        "delivery-seal-present-or-staging": seal_accepted,
        "negatives-37": negatives.get("passed") == 37 and not negatives.get("failed"),
        "repro-r1b-reds": (repro_r1b.get("meetsExpectation") == repro_r1b.get("tests")
                           and len(repro_r1b.get("defects") or []) == 6),
        "repro-r3": repro_r3.get("meetsExpectation") == repro_r3.get("tests")
                    and not repro_r3.get("failures"),
        "cli-original-41": cli["summary"]["originalHistorical"]["failed"] == [],
        "cli-all": cli["summary"]["failed"] == [],
        "real-request-contract": real.get("allExpected") is True,
        "faux-metadata": meta.get("allPassed") is True,
        "faux-equivalence": equiv.get("allPassed") is True,
    }
    exits = {}
    for name, steps in gates.items():
        exits[name] = [step["exit"] for step in steps]
    gate_pass = all(all(v == 0 for v in value) for value in exits.values()) \
        and all(semantic.values())
    delivery_hashes = {
        "tests": tree_hashes(base / "tests"),
        "patches": tree_hashes(patches_dir),
    }
    real_expected = real.get("expected") or {}
    real_groups = len(real_expected)
    real_assertions = sum(len(value) if isinstance(value, dict) else 1
                          for value in real_expected.values())
    unrun = [
        "device layer (no phone/tablet command in this round; DS6 owns device evidence)",
        "real human visual review of screenshots (host --approve-visual is a protocol "
        "simulation only)",
        "real process kill (both boundary recoveries are constructed cross-process "
        "simulations with the file-backed transport)",
        "real late old-generation frames on a device",
        "512K semantic label cost",
        "subagent status.json terminal source",
        "Android emulator host transport (not run this round)",
    ]
    final = {
        "classification": "FACT: full replay from sealed fixed inputs in a new owned D "
                          "root; all gates host-side only; no device/model operation",
        "deliveryRevision": "R3b (narrow evidence/coverage revision of R3; no product byte)",
        "base": str(base),
        "delivery": {"path": str(ROOT), "seal": delivery_seal,
                     "sealPolicy": "missing manifest => manifestMissing=true/pass=false "
                                   "unless --allow-unsealed (staging only)",
                     "testsTreeSha256": tree_digest(delivery_hashes["tests"]),
                     "patchesTreeSha256": tree_digest(delivery_hashes["patches"])},
        "inputs": {"zip37": {"path": str(ZIP37), "sha256": sha_file(ZIP37)},
                   "r2PostImageTree": r2_post["treeSha256"],
                   "r3PostImageTree": r3_post["treeSha256"],
                   "r1bTree": {
                       "treeSha256": tree_digest(r1b_tree),
                       "method": "tree_digest(): sha256 of json.dumps({rel: sha256}, "
                                 "sort_keys=True) over the 51-file R1b tree; the R1b "
                                 "delivery's own 0629addad… value uses its own method"}},
        "rebuildSteps": steps,
        "steps": operations,
        "gates": {"exits": exits, "semantic": semantic},
        "historicalR2Counts": r2_historical,
        "newR3Counts": {
            "reproR1bTests": repro_r1b.get("tests"),
            "reproR1bDefects": len(repro_r1b.get("defects") or []),
            "reproR3Tests": repro_r3.get("tests"),
            "negatives": negatives.get("tests"),
            "cliTotal": cli["summary"]["checks"],
            "cliAdded": cli["summary"]["addedR3"],
            "realRequestChecks": {"groups": real_groups, "assertions": real_assertions},
            "metadataChecks": meta["summary"]["checks"],
            "equivalenceChecks": equiv["summary"]["checks"],
            "equivalencePairs": len(equiv.get("pairs") or []),
        },
        "notRun": unrun,
        "allPassed": gate_pass,
    }
    (checks / "FINAL-CHECKS.json").write_text(json.dumps(final, indent=1, ensure_ascii=False),
                                              encoding="utf-8")
    (base / "OPERATIONS.jsonl").write_text(
        "".join(json.dumps(step, ensure_ascii=False) + "\n" for step in operations),
        encoding="utf-8")
    print(json.dumps({"base": str(base), "allPassed": gate_pass,
                      "exits": exits, "semantic": semantic,
                      "newR3Counts": final["newR3Counts"]}, indent=1))
    return 0 if gate_pass else 1


if __name__ == "__main__":
    sys.exit(main())
