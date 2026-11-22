"""Build and verify the two DS3-R2 cumulative patches on the exact sealed 37ae baseline.

  patches/DS3-R2-baseline-narrow.patch      = fixes to existing sealed script files
  patches/DS3-R2-lifecycle-additions.patch  = new C/D/E stage files, fixtures, sample

Verification: fresh extraction of the sealed zip, git apply --check then apply for both,
resulting tree byte-identical to work/, twice (deterministic).
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
BASE = ROOT / "baseline-37ae"
PATCHES = ROOT / "patches"
CHECKS = ROOT / "checks"
ZIP37 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate-script-source.zip")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree(root: Path):
    return {p.relative_to(root).as_posix(): sha(p)
            for p in sorted(root.rglob("*"))
            if p.is_file() and "__pycache__" not in p.as_posix()}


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


def run(cmd, cwd):
    proc = subprocess.run([str(x) for x in cmd], cwd=str(cwd), capture_output=True, text=True,
                          encoding="utf8", errors="replace")
    return {"argv": [str(x) for x in cmd], "cwd": str(cwd), "exit": proc.returncode,
            "stdout": proc.stdout[-2000:], "stderr": proc.stderr[-2000:]}


def main():
    PATCHES.mkdir(parents=True, exist_ok=True)
    CHECKS.mkdir(parents=True, exist_ok=True)
    r1b_manifest = json.loads(Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/"
                                   "deepseek-workers/DS3-after-lead16-R1b/checks/"
                                   "baseline-37ae-manifest.json").read_text(encoding="utf8"))
    expected = {name: info["sha256"] for name, info in r1b_manifest["manifest"].items()}
    if tree(BASE) != expected:
        raise SystemExit("baseline-37ae tree no longer matches the sealed 37ae manifest")
    fresh = ROOT / "verify-fresh"
    if fresh.exists():
        shutil.rmtree(fresh)
    fresh.mkdir(parents=True)
    with zipfile.ZipFile(ZIP37) as archive:
        archive.extractall(fresh)
    if tree(fresh) != expected:
        raise SystemExit("fresh extraction from the sealed zip does not match the manifest")
    work_tree = tree(WORK)
    baseline_files = sorted(set(expected) & set(work_tree))
    added_files = sorted(set(work_tree) - set(expected))
    removed = sorted(set(expected) - set(work_tree))
    if removed:
        raise SystemExit("work tree dropped sealed files: %r" % (removed,))
    baseline_parts, changed = [], []
    for rel in baseline_files:
        if expected[rel] == work_tree[rel]:
            continue
        changed.append(rel)
        baseline_parts.append(unified(rel, (BASE / rel).read_text(encoding="utf8"),
                                      (WORK / rel).read_text(encoding="utf8")))
    add_parts = [new_file(rel, (WORK / rel).read_text(encoding="utf8")) for rel in added_files]
    patch_a = PATCHES / "DS3-R2-baseline-narrow.patch"
    patch_b = PATCHES / "DS3-R2-lifecycle-additions.patch"
    patch_a.write_text("".join(baseline_parts), encoding="utf8", newline="\n")
    patch_b.write_text("".join(add_parts), encoding="utf8", newline="\n")

    def cycle(label):
        target = ROOT / ("verify-" + label)
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(BASE, target)
        steps = []
        for patch in (patch_a, patch_b):
            check = run(["git", "-c", "core.autocrlf=false", "apply", "--check", patch], target)
            steps.append({"phase": "check", "patch": patch.name, **check})
            if check["exit"] != 0:
                raise SystemExit("check failed %s: %s" % (patch.name, check["stderr"]))
            applied = run(["git", "-c", "core.autocrlf=false", "apply", patch], target)
            steps.append({"phase": "apply", "patch": patch.name, **applied})
            if applied["exit"] != 0:
                raise SystemExit("apply failed %s: %s" % (patch.name, applied["stderr"]))
        result_tree = tree(target)
        return {"label": label, "target": str(target), "steps": steps,
                "treeSha256": hashlib.sha256(
                    json.dumps(result_tree, sort_keys=True).encode()).hexdigest(),
                "matchesWork": result_tree == work_tree,
                "unexpected": sorted(set(result_tree) - set(work_tree)),
                "missing": sorted(set(work_tree) - set(result_tree))}

    first = cycle("after")
    second = cycle("after2")
    evidence = {"classification": "FACT: cumulative R2 patches generated from the isolated work "
                                  "tree and applied to a fresh extraction of the sealed 37ae zip",
                "baselineZip": {"path": str(ZIP37), "sha256": sha(ZIP37),
                                "members": len(expected)},
                "baselineTreeMatchesSealedManifest": True,
                "patchBaseline": {"path": str(patch_a), "bytes": patch_a.stat().st_size,
                                  "sha256": sha(patch_a), "changedFiles": changed},
                "patchAdditions": {"path": str(patch_b), "bytes": patch_b.stat().st_size,
                                   "sha256": sha(patch_b), "addedFiles": added_files},
                "removedFiles": removed,
                "cycles": [first, second],
                "postImageMatchesWork": first["matchesWork"] and second["matchesWork"],
                "deterministic": first["treeSha256"] == second["treeSha256"],
                "allCheckAndApplyExitZero": all(step["exit"] == 0 for c in (first, second)
                                                for step in c["steps"])}
    (CHECKS / "patch-verification.json").write_text(json.dumps(evidence, indent=1),
                                                     encoding="utf8")
    post = {"classification": "FACT: sha256 of the patched work tree; equals the tree produced "
                              "by applying both R2 patches on the sealed 37ae baseline",
            "baselineZipSha256": sha(ZIP37),
            "patchBaselineSha256": evidence["patchBaseline"]["sha256"],
            "patchAdditionsSha256": evidence["patchAdditions"]["sha256"],
            "treeSha256": first["treeSha256"], "fileCount": len(work_tree), "files": work_tree}
    (CHECKS / "post-image-r2.json").write_text(json.dumps(post, indent=1), encoding="utf8")
    print(json.dumps({k: evidence[k] for k in ("postImageMatchesWork", "deterministic",
                                               "allCheckAndApplyExitZero")}, indent=1))
    print(json.dumps({"baselineFiles": changed, "addedFiles": added_files,
                      "patchBaseline": evidence["patchBaseline"]["sha256"],
                      "patchAdditions": evidence["patchAdditions"]["sha256"],
                      "files": len(work_tree)}, indent=1))
    return 0 if (evidence["postImageMatchesWork"] and evidence["deterministic"]
                 and evidence["allCheckAndApplyExitZero"]) else 1


if __name__ == "__main__":
    sys.exit(main())
