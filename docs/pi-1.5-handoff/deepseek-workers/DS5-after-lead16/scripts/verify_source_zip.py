#!/usr/bin/env python
"""Verify FINAL16 candidate-source.zip identity, ZIP safety, and extract it.

Checks: full SHA256, size, testzip, member count, unsafe members (absolute / '..' /
symlink / drive-letter / backslash-absolute), then extracts into <taskroot>/source.
Also verifies the three fixed engine assets inside the extraction and writes a manifest.
"""
import hashlib
import json
import os
import stat
import sys
import zipfile
from pathlib import Path

TASKROOT = Path(r"D:\PiAndroidTemp\workspaces\DS5-2c1ac9e16e347716")
ZIP = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\candidate-source.zip")
EXPECT = {
    "sha256": "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659",
    "bytes": 427334154,
    "members": 622,
}
FIXED_ASSETS = {
    "app/assets/engine/pi.tgz": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
    "app/assets/engine/npm.tgz": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866",
    "app/assets/engine/engine_manifest.json": "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2",
}

def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()

def main():
    ev = TASKROOT / "evidence"
    ev.mkdir(parents=True, exist_ok=True)
    result = {"classification": "FACT", "zip": str(ZIP), "expected": EXPECT}
    size = ZIP.stat().st_size
    digest = sha256_file(ZIP)
    result["observedBytes"] = size
    result["observedSha256"] = digest
    problems = []
    if size != EXPECT["bytes"]:
        problems.append(f"size mismatch: {size} != {EXPECT['bytes']}")
    if digest != EXPECT["sha256"]:
        problems.append(f"sha256 mismatch: {digest} != {EXPECT['sha256']}")
    with zipfile.ZipFile(ZIP, "r") as zf:
        members = zf.infolist()
        result["memberCount"] = len(members)
        bad_test = zf.testzip()
        result["testzip"] = "clean" if bad_test is None else f"BAD:{bad_test}"
        if bad_test is not None:
            problems.append(f"testzip bad member: {bad_test}")
        if len(members) != EXPECT["members"]:
            problems.append(f"member count {len(members)} != {EXPECT['members']}")
        unsafe = []
        for info in members:
            name = info.filename
            unix_mode = (info.external_attr >> 16) & 0xFFFF
            is_link = stat.S_ISLNK(info.external_attr >> 16)
            norm = name.replace("\\", "/")
            reasons = []
            if is_link:
                reasons.append("symlink")
            if norm.startswith("/"):
                reasons.append("absolute")
            if len(norm) >= 2 and norm[1] == ":":
                reasons.append("drive-letter")
            parts = [p for p in norm.split("/") if p not in ("", ".")]
            if any(p == ".." for p in parts):
                reasons.append("parent-traversal")
            if reasons:
                unsafe.append({"member": name, "reasons": reasons, "unixMode": oct(unix_mode)})
        result["unsafeMembers"] = unsafe
        if unsafe:
            problems.append(f"unsafe members: {len(unsafe)}")
        result["listEqualsActual"] = "pending-extraction"
    result["problems"] = problems
    if problems:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        (ev / "INPUTS-VERIFY.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1
    dest = TASKROOT / "source"
    if dest.exists():
        print("source dir already exists; refusing to overwrite: " + str(dest))
        return 2
    dest.mkdir(parents=True)
    with zipfile.ZipFile(ZIP, "r") as zf:
        zf.extractall(dest)
    # post-extraction: files on disk, no symlinks, fixed assets
    disk_files = sorted(p for p in dest.rglob("*") if p.is_file())
    rel = [p.relative_to(dest).as_posix() for p in disk_files]
    result["extractedFiles"] = len(rel)
    result["extractedBytes"] = sum(p.stat().st_size for p in disk_files)
    if len(rel) != EXPECT["members"]:
        problems.append(f"extracted file count {len(rel)} != {EXPECT['members']}")
    links = []
    for p in dest.rglob("*"):
        if p.is_symlink():
            links.append(p.relative_to(dest).as_posix())
    result["symlinksAfterExtract"] = links
    if links:
        problems.append("symlinks after extract")
    local_props = [r for r in rel if r.endswith("local.properties")]
    result["localPropertiesInSource"] = local_props
    assets = {}
    for relpath, expected in FIXED_ASSETS.items():
        p = dest / relpath
        if not p.is_file():
            problems.append(f"missing fixed asset: {relpath}")
            continue
        actual = sha256_file(p)
        assets[relpath] = {"expected": expected, "actual": actual, "bytes": p.stat().st_size,
                           "match": actual == expected}
        if actual != expected:
            problems.append(f"fixed asset mismatch: {relpath}")
    result["fixedAssets"] = assets
    # manifest of the extracted tree: sorted "relpath\tsha256\tbytes\tmode"
    import stat as st
    lines = []
    for p in disk_files:
        r = p.relative_to(dest).as_posix()
        mode = st.S_IMODE(p.stat().st_mode)
        lines.append(f"{r}\t{sha256_file(p)}\t{p.stat().st_size}\t{mode:04o}")
    lines.sort()
    manifest_text = "\n".join(lines) + "\n"
    manifest_hash = hashlib.sha256(manifest_text.encode("utf-8")).hexdigest()
    (ev / "SOURCE-MANIFEST.tsv").write_text(manifest_text, encoding="utf-8")
    result["sourceManifestRules"] = "sorted lines 'relpath<TAB>sha256<TAB>bytes<TAB>octal-mode', sha256 of UTF-8 text"
    result["sourceManifestSha256"] = manifest_hash
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (ev / "INPUTS-VERIFY.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("verdict", "observedSha256", "observedBytes", "memberCount",
                                             "testzip", "unsafeMembers", "extractedFiles", "sourceManifestSha256",
                                             "localPropertiesInSource", "problems")}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    sys.exit(main())
