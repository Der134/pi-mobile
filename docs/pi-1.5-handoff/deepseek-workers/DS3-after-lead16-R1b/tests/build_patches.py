"""Build and verify the two DS3-R1 patches on the exact sealed 37ae baseline.

  patches/DS3-R1-baseline-narrow.patch   = narrow fixes to existing sealed script files
  patches/DS3-R1-lifecycle-additions.patch = new C/D/E + process identity + fixtures

Verification: extract the sealed zip again, git apply --check then apply, and require the
resulting tree to be byte-identical to work/; run twice to prove determinism.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
BASE = ROOT / "baseline-37ae"
PATCHES = ROOT / "patches"
CHECKS = ROOT / "checks-prep"
ZIP37 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate-script-source.zip")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree(root: Path, skip=("__pycache__",)):
    out = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in rel for part in skip):
            continue
        out[rel] = sha(path)
    return out


def _fix_no_newline(lines) -> list:
    """Emit git's '\ No newline at end of file' marker for unterminated diff lines.

    difflib emits an unterminated line as its own element; it must never be joined with
    the next element (that is what corrupts a patch when the source file lacks a final
    newline).
    """
    out = []
    for line in lines:
        if line.endswith("\n"):
            out.append(line)
        else:
            out.append(line + "\n")
            out.append("\\ No newline at end of file\n")
    return out


def _recount_hunks(lines) -> str:
    """Rewrite every hunk header from the emitted lines (difflib miscounts when an input
    has no trailing newline).  Start positions are kept; line counts are recomputed."""
    import re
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


def run(cmd, cwd):
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                          encoding="utf8", errors="replace")
    return {"argv": cmd, "cwd": str(cwd), "exit": proc.returncode,
            "stdout": proc.stdout[-3000:], "stderr": proc.stderr[-3000:]}


def extract_fresh(target: Path):
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    with zipfile.ZipFile(ZIP37) as archive:
        archive.extractall(target)
    return tree(target)


def main():
    PATCHES.mkdir(parents=True, exist_ok=True)
    CHECKS.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((CHECKS / "baseline-37ae-manifest.json").read_text(encoding="utf8"))
    expected = {name: info["sha256"] for name, info in manifest["manifest"].items()}
    actual = tree(BASE)
    if actual != expected:
        raise SystemExit("baseline-37ae tree no longer matches the sealed 37ae manifest")
    fresh_hash = extract_fresh(ROOT / "verify-restore")
    if fresh_hash != expected:
        raise SystemExit("fresh extraction from the sealed zip does not match the manifest")

    work_tree = tree(WORK)
    baseline_files = sorted(set(expected) & set(work_tree))
    added_files = sorted(set(work_tree) - set(expected))
    removed_files = sorted(set(expected) - set(work_tree))
    if removed_files:
        raise SystemExit("work tree dropped sealed files: %r" % (removed_files,))

    baseline_patch_parts, changed = [], []
    for rel in baseline_files:
        if expected[rel] == work_tree[rel]:
            continue
        changed.append(rel)
        baseline_patch_parts.append(unified(rel, (BASE / rel).read_text(encoding="utf8"),
                                            (WORK / rel).read_text(encoding="utf8")))
    add_patch_parts = []
    for rel in added_files:
        add_patch_parts.append(new_file(rel, (WORK / rel).read_text(encoding="utf8")))
    patch_a = PATCHES / "DS3-R1-baseline-narrow.patch"
    patch_b = PATCHES / "DS3-R1-lifecycle-additions.patch"
    patch_a.write_text("".join(baseline_patch_parts), encoding="utf8", newline="\n")
    patch_b.write_text("".join(add_patch_parts), encoding="utf8", newline="\n")

    def apply_cycle(label):
        target = ROOT / ("verify-" + label)
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(BASE, target)
        steps = []
        for patch in (patch_a, patch_b):
            check = run(["git", "-c", "core.autocrlf=false", "apply", "--check",
                         str(patch)], target)
            steps.append({"phase": "check", "patch": patch.name, **check})
            if check["exit"] != 0:
                raise SystemExit("apply --check failed for %s: %s" % (patch.name, check["stderr"]))
            applied = run(["git", "-c", "core.autocrlf=false", "apply", str(patch)], target)
            steps.append({"phase": "apply", "patch": patch.name, **applied})
            if applied["exit"] != 0:
                raise SystemExit("apply failed for %s: %s" % (patch.name, applied["stderr"]))
        result_tree = tree(target)
        return {"label": label, "target": str(target), "steps": steps,
                "treeSha": hashlib.sha256(json.dumps(result_tree, sort_keys=True).encode()).hexdigest(),
                "matchesWork": result_tree == work_tree,
                "unexpected": sorted(set(result_tree) - set(work_tree)),
                "missing": sorted(set(work_tree) - set(result_tree))}

    first = apply_cycle("after")
    second = apply_cycle("after2")
    evidence = {
        "classification": "FACT: patches generated from the isolated work tree and applied "
                          "to a fresh extraction of the sealed 37ae baseline",
        "baselineZip": {"path": str(ZIP37), "sha256": sha(ZIP37),
                        "members": len(expected)},
        "baselineTreeMatchesSealedManifest": True,
        "patchBaseline": {"path": str(patch_a), "bytes": patch_a.stat().st_size,
                          "sha256": sha(patch_a), "changedFiles": changed},
        "patchAdditions": {"path": str(patch_b), "bytes": patch_b.stat().st_size,
                           "sha256": sha(patch_b), "addedFiles": added_files},
        "removedFiles": removed_files,
        "cycles": [first, second],
        "postImageMatchesWork": first["matchesWork"] and second["matchesWork"],
        "deterministic": first["treeSha"] == second["treeSha"],
        "allCheckAndApplyExitZero": all(step["exit"] == 0 for cycle in (first, second)
                                        for step in cycle["steps"]),
    }
    (CHECKS / "patch-verification.json").write_text(json.dumps(evidence, indent=1),
                                                     encoding="utf8")
    print(json.dumps({key: evidence[key] for key in (
        "baselineTreeMatchesSealedManifest", "postImageMatchesWork", "deterministic",
        "allCheckAndApplyExitZero")}, indent=1))
    print(json.dumps({"baselineFiles": changed, "addedFiles": added_files,
                      "patchA": evidence["patchBaseline"]["sha256"],
                      "patchB": evidence["patchAdditions"]["sha256"]}, indent=1))
    return 0 if (evidence["postImageMatchesWork"] and evidence["deterministic"]
                 and evidence["allCheckAndApplyExitZero"]) else 1


if __name__ == "__main__":
    sys.exit(main())
