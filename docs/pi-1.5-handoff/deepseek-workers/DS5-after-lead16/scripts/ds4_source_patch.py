#!/usr/bin/env python
"""Independently check the DS4 source patch against the official pi source archive and verify
after-image hashes. Read-only source; extraction happens in our own D tree."""
import hashlib
import json
import shutil
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

EV = TASKROOT / "evidence"
WORK = TASKROOT / "work" / "official-src"
ARCHIVE = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\C1-R4\archives\pi-official.tgz")
PATCH = TASKROOT / "work" / "ds4-input" / "patches" / "product-source-schema-documents.patch"
EXPECT = {
    "packages/ai/src/types.ts": "29c0c7b643cd46f8de234b5ad401b18fedc7a8980c08c6dfaf21ac1845956751",
    "packages/ai/src/utils/validation.ts": "27a097f412d90e967414dc337558455ef9e4db0a05b38401fd124b76dfab6080",
    "packages/coding-agent/src/core/extensions/types.ts": "a478e9d819f647913fe1c49651283466cf97da580aff74fc9f850b9b31879735",
    "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts": "3f87a1dd61d147dc9232e18746ee1200218870da7d5701b3ed18d34411e7fcc1",
}
BEFORE = {
    "packages/ai/src/types.ts": "cf5c45078cf8c3a3d917269d9f9f3fd2254d0a322e010c6fb81bc69fec9d9f75",
    "packages/ai/src/utils/validation.ts": "78675918c09c649aba19b6d268cc07aacb25629351ae2950d18d5b3d282867ad",
    "packages/coding-agent/src/core/extensions/types.ts": "78cfd4937aa72c02be444354ef5cb94310b9b40e20e477969630eb81c6a7391b",
    "packages/coding-agent/src/core/tools/tool-definition-wrapper.ts": "dcc1e90f646f4feff9dea53b5b22fe05f898a379b5b494b23a338a74c5247519",
}

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def main():
    problems = []
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with tarfile.open(ARCHIVE) as t:
        t.extractall(WORK)
    roots = [p for p in WORK.iterdir() if p.is_dir()]
    src = roots[0] if roots else WORK
    result = {"classification": "FACT", "generatedAt": now_iso(),
              "officialArchive": {"path": str(ARCHIVE), "sha256": sha_file(ARCHIVE), "bytes": ARCHIVE.stat().st_size},
              "extractRoot": str(src)}
    before_ok = {}
    for rel, want in BEFORE.items():
        p = src / rel
        actual = sha_file(p) if p.is_file() else None
        before_ok[rel] = {"expected": want, "actual": actual, "match": actual == want}
    if not all(v["match"] for v in before_ok.values()):
        problems.append("official source before-image mismatch")
    check = run_op("git-apply-check-source-patch", ["git", "-c", "core.autocrlf=false", "apply", "--check", str(PATCH)], cwd=str(src))
    apply = run_op("git-apply-source-patch", ["git", "-c", "core.autocrlf=false", "apply", str(PATCH)], cwd=str(src))
    after_ok = {}
    for rel, want in EXPECT.items():
        p = src / rel
        actual = sha_file(p) if p.is_file() else None
        after_ok[rel] = {"expected": want, "actual": actual, "match": actual == want}
    result["sourcePatch"] = {"path": str(PATCH), "sha256": sha_file(PATCH),
                             "checkExit": check["exit"], "applyExit": apply["exit"],
                             "beforeImages": before_ok, "afterImages": after_ok,
                             "checkLog": check["stdoutLog"], "applyLog": apply["stdoutLog"]}
    if check["exit"] != 0:
        problems.append("source patch --check exit %d" % check["exit"])
    if apply["exit"] != 0:
        problems.append("source patch apply exit %d" % apply["exit"])
    if not all(v["match"] for v in after_ok.values()):
        problems.append("source patch after-image mismatch")
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (EV / "DS4-SOURCE-PATCH.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"], "archive": result["officialArchive"]["sha256"],
                      "check": check["exit"], "apply": apply["exit"],
                      "beforeBool": all(v["match"] for v in before_ok.values()),
                      "afterBool": all(v["match"] for v in after_ok.values()),
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
