"""Build the narrow DS3-R3 patches and the exact post-image.

  patches/DS3-R3-request-contract.patch   necessary ORIGINAL tool-code fixes, applied
                                          after the two sealed R2 patches
  patches/DS3-R3-tests-narrow.patch       delivery test-tool changes vs the R2 delivery
  patches/DS3-R3-docs-narrow.patch        delivery doc changes vs the R2 delivery

Verification: every patch is git check/apply-verified on a copy of its documented
baseline, and the resulting tree must equal the R3 tree byte for byte.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PATCHES = ROOT / "patches"
CHECKS = ROOT / "checks"
R2DIR = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2")
DISPATCH = Path("D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2")
CORRECTION = DISPATCH / "DS3-repro-owned-directory.patch"
CORRECTION_SHA = "e3ce813ac2e7d46d46184e020d8231bea29a163ca0b7c7dbbcdc026717ff18f0"
CORRECTED_REPRO_SHA = "a35a7f5b15bb9640c4e0b9316492fe71223f8a0e2cbb4dc006925ffc58eba19a"
GENERATED_ONLY = {"fixtures/faux-server-original.mjs"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree(root: Path):
    return {p.relative_to(root).as_posix(): sha(p)
            for p in sorted(root.rglob("*"))
            if p.is_file() and "__pycache__" not in p.as_posix()}


def tree_digest(manifest: dict) -> str:
    return hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()


def _fix_no_newline(lines):
    out = []
    for line in lines:
        if line.endswith("\n"):
            out.append(line)
        else:
            out.append(line + "\n")
            out.append("\\ No newline at end of file\n")
    return out


def _recount_hunks(lines):
    out = []
    index = 0
    while index < len(lines):
        line = lines[index]
        match = re.match(r"^@@ -(\d+),(\d+) \+(\d+),(\d+) @@", line)
        if not match:
            out.append(line)
            index += 1
            continue
        old_start, new_start = int(match.group(1)), int(match.group(3))
        index += 1
        body = []
        while index < len(lines) and not lines[index].startswith("@@ ") \
                and not lines[index].startswith("--- a/") \
                and not lines[index].startswith("--- /dev/null"):
            body.append(lines[index])
            index += 1
        old_count = new_count = 0
        for entry in body:
            if entry.startswith("\\"):
                continue
            if entry.startswith(" "):
                old_count += 1
                new_count += 1
            elif entry.startswith("-"):
                old_count += 1
            elif entry.startswith("+"):
                new_count += 1
        out.append("@@ -%d,%d +%d,%d @@\n" % (old_start, old_count, new_start, new_count))
        out.extend(body)
    return "".join(out)


def unified(rel: str, old: str, new: str) -> str:
    lines = list(difflib.unified_diff(old.splitlines(keepends=True),
                                      new.splitlines(keepends=True),
                                      fromfile="a/" + rel, tofile="b/" + rel, n=3))
    return _recount_hunks(_fix_no_newline(lines))


def new_file(rel: str, content: str) -> str:
    lines = list(difflib.unified_diff([], content.splitlines(keepends=True),
                                      fromfile="/dev/null", tofile="b/" + rel, n=3))
    return _recount_hunks(_fix_no_newline(lines))


def deleted_file(rel: str, content: str) -> str:
    lines = list(difflib.unified_diff(content.splitlines(keepends=True), [],
                                      fromfile="a/" + rel, tofile="/dev/null", n=3))
    return _recount_hunks(_fix_no_newline(lines))


def run(argv, cwd):
    proc = subprocess.run([str(x) for x in argv], cwd=str(cwd), capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    return {"argv": [str(x) for x in argv], "cwd": str(cwd), "exit": proc.returncode,
            "stdout": proc.stdout[-3000:], "stderr": proc.stderr[-3000:]}


def _read_raw(path: Path) -> str:
    """Read a file without newline translation so patch context matches raw bytes."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        return handle.read()


def build_patch(name: str, baseline: Path, target: Path, include, exclude=(),
                allow_delete=False) -> dict:
    base_tree = tree(baseline)
    target_tree = tree(target)
    removed = [rel for rel in sorted(set(base_tree) - set(target_tree))
               if include(rel) and rel not in exclude]
    changed = [rel for rel in sorted(set(base_tree) & set(target_tree))
               if base_tree[rel] != target_tree[rel] and include(rel) and rel not in exclude]
    added = [rel for rel in sorted(set(target_tree) - set(base_tree))
             if include(rel) and rel not in exclude]
    parts = [unified(rel, _read_raw(baseline / rel), _read_raw(target / rel))
             for rel in changed]
    parts.extend(new_file(rel, _read_raw(target / rel)) for rel in added)
    if removed and not allow_delete:
        raise SystemExit("patch would silently delete files: %r" % (removed,))
    parts.extend(deleted_file(rel, _read_raw(baseline / rel)) for rel in removed)
    PATCHES.mkdir(parents=True, exist_ok=True)
    patch = PATCHES / name
    with open(patch, "w", encoding="utf-8", newline="") as handle:
        handle.write("".join(parts))
    verify = ROOT / ("verify-" + name.replace(".patch", ""))
    if verify.exists():
        shutil.rmtree(verify)
    shutil.copytree(baseline, verify)
    steps = []
    for phase in ("--check", None):
        argv = ["git", "-c", "core.autocrlf=false", "apply"]
        if phase:
            argv.append(phase)
        argv.append(str(patch))
        result = run(argv, verify)
        result["phase"] = "check" if phase else "apply"
        steps.append(result)
        if result["exit"] != 0:
            raise SystemExit("patch verification failed: %s %s\n%s"
                             % (name, phase, result["stderr"]))
    expected = {rel: target_tree[rel] for rel in changed + added}
    actual = {rel: sha(verify / rel) for rel in changed + added}
    still_present = [rel for rel in removed if (verify / rel).exists()]
    ok = actual == expected and not still_present
    return {"path": str(patch), "bytes": patch.stat().st_size, "sha256": sha(patch),
            "changedFiles": changed, "addedFiles": added, "removedFiles": removed,
            "steps": steps, "removalDidNotApply": still_present,
            "resultMatchesTarget": ok,
            "mismatches": sorted(rel for rel in expected
                                 if expected[rel] != actual.get(rel))}


def corrected_tests_baseline() -> dict:
    """R2 delivery tests + the leader's owned-directory correction (documented chain)."""
    if not CORRECTION.is_file() or sha(CORRECTION) != CORRECTION_SHA:
        raise SystemExit("leader correction patch missing or sha mismatch")
    wrapper = OUT / "tests-baseline-corrected"
    if wrapper.exists():
        shutil.rmtree(wrapper)
    shutil.copytree(R2DIR / "tests", wrapper / "tests")
    steps = []
    for phase in ("--check", None):
        argv = ["git", "-c", "core.autocrlf=false", "apply"]
        if phase:
            argv.append(phase)
        argv.append(str(CORRECTION))
        result = run(argv, wrapper)
        result["phase"] = "check" if phase else "apply"
        steps.append(result)
        if result["exit"] != 0:
            raise SystemExit("leader correction apply failed: %s\n%s"
                             % (phase, result["stderr"]))
    repro_sha = sha(wrapper / "tests" / "repro_r2.py")
    if repro_sha != CORRECTED_REPRO_SHA:
        raise SystemExit("corrected repro_r2.py sha mismatch")
    return {"path": wrapper, "steps": steps, "repro_r2_sha256": repro_sha}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--staging", type=Path,
                        help="optional delivery staging dir for the docs patch")
    args = parser.parse_args(argv)
    work = ROOT / "work"
    pristine = ROOT / "pristine-r2"
    tool_patch = build_patch("DS3-R3-request-contract.patch", pristine, work,
                             include=lambda rel: rel.startswith("tools/"))
    work_tree = tree(work)
    tools_tree = {rel: digest for rel, digest in work_tree.items()
                  if rel not in GENERATED_ONLY}
    post = {
        "classification": "FACT: exact R3 post-image = sealed 37ae + two R2 patches + the "
                          "R3 tool patch; hashes are of the rebuilt tree",
        "baselineZipSha256": "37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd",
        "r2Patches": {"baseline": "9b5ab0e2dbb135ce2916ba43dbd5a8f0326122c289a35885eb9a13da980d0793",
                      "additions": "a167672a7bda356579dc060d63c5a50e8b3f0616cb7d5cfdf53f33789b77f3b5"},
        "r3Patch": {"path": "patches/DS3-R3-request-contract.patch",
                    "bytes": tool_patch["bytes"], "sha256": tool_patch["sha256"],
                    "changedFiles": tool_patch["changedFiles"]},
        "treeSha256": tree_digest(tools_tree),
        "fileCount": len(tools_tree),
        "files": tools_tree,
    }
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "post-image-r3.json").write_text(json.dumps(post, indent=1),
                                               encoding="utf-8")
    tests_base = corrected_tests_baseline()
    tests_target_root = args.staging if args.staging else ROOT
    tests_patch = build_patch("DS3-R3-tests-narrow.patch", tests_base["path"],
                              tests_target_root,
                              include=lambda rel: rel.startswith("tests/"),
                              allow_delete=True)
    result = {"toolPatch": tool_patch, "postImage": {
        "fileCount": post["fileCount"], "treeSha256": post["treeSha256"],
        "changedFiles": tool_patch["changedFiles"]},
        "testsPatchBaseline": {"correctionSha256": CORRECTION_SHA,
                               "steps": tests_base["steps"],
                               "correctedReproSha256": tests_base["repro_r2_sha256"]},
        "testsPatch": tests_patch}
    if args.staging and (args.staging / "docs").is_dir():
        docs_patch = build_patch("DS3-R3-docs-narrow.patch", R2DIR, args.staging,
                                 include=lambda rel: rel.startswith("docs/"),
                                 allow_delete=True)
        result["docsPatch"] = docs_patch
    (OUT / "patch-build-r3.json").write_text(json.dumps(result, indent=1),
                                             encoding="utf-8")
    if args.staging:
        patches_target = args.staging / "patches"
        patches_target.mkdir(parents=True, exist_ok=True)
        for name in ("DS3-R3-request-contract.patch", "DS3-R3-tests-narrow.patch",
                     "DS3-R3-docs-narrow.patch"):
            source = PATCHES / name
            if source.is_file():
                shutil.copy2(source, patches_target / name)
        shutil.copy2(CHECKS / "post-image-r3.json",
                     args.staging / "checks" / "post-image-r3.json")
    print(json.dumps({
        "toolPatch": {"sha256": tool_patch["sha256"],
                      "files": tool_patch["changedFiles"],
                      "resultMatchesTarget": tool_patch["resultMatchesTarget"]},
        "postImage": {"treeSha256": post["treeSha256"], "fileCount": post["fileCount"]},
        "testsPatch": {"sha256": tests_patch["sha256"],
                       "changed": tests_patch["changedFiles"],
                       "added": tests_patch["addedFiles"],
                       "resultMatchesTarget": tests_patch["resultMatchesTarget"]},
        "docsPatch": {k: v for k, v in (result.get("docsPatch") or {}).items()
                      if k in ("sha256", "changedFiles", "addedFiles",
                               "resultMatchesTarget")},
    }, indent=1))
    ok = all(item["resultMatchesTarget"] for key, item in result.items()
             if isinstance(item, dict) and "resultMatchesTarget" in item)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
