#!/usr/bin/env python
"""R6: verify the byte-copy of the R5 delivery into DS2-after-lead16-R6."""
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
R5 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R4"
R6 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R6"
OUT = os.path.join(ROOT, "checks", "R6-copy-verify.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    with open(os.path.join(R5, "SHA256.json"), "r", encoding="utf-8") as f:
        manifest = json.load(f)
    files = manifest.get("files") or {}
    problems = []
    for rel, meta in files.items():
        p = os.path.join(R6, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            problems.append({"path": rel, "reason": "missing"})
            continue
        if os.path.getsize(p) != meta.get("bytes") or sha256_file(p) != meta.get("sha256"):
            problems.append({"path": rel, "reason": "mismatch"})
    r6_files = set()
    for base, _dirs, names in os.walk(R6):
        for name in names:
            rel = os.path.relpath(os.path.join(base, name), R6).replace(os.sep, "/")
            r6_files.add(rel)
    unlisted = sorted(r6_files - set(files))
    out = {"r5FileCount": len(files), "r6FileCount": len(r6_files),
           "verified": len(files) - len([p for p in problems]),
           "problems": problems[:20], "problemCount": len(problems),
           "unlisted": unlisted,
           "r5ManifestSha256": sha256_file(os.path.join(R5, "SHA256.json")),
           "ok": not problems}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
