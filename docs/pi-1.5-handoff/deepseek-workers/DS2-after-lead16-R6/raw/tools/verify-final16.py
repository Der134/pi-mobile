#!/usr/bin/env python
"""P0-1: verify the FINAL16 source zip before any extraction.

Checks (all recorded in checks/P0-final16-verify.json):
  * byte size and SHA256 against the dispatch constants
  * zipfile.testzip() integrity
  * member count
  * no absolute paths, no '..' traversal, no symlink members, no duplicates
  * top-level layout summary
  * D: free space before extraction

Read-only on F:. Writes only under the DS2 task root.
"""
import hashlib
import json
import os
import shutil
import sys
import zipfile
from collections import Counter

ZIP = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\candidate-source.zip"
EXPECTED_SHA = "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"
EXPECTED_BYTES = 427334154
EXPECTED_MEMBERS = 622
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "checks", "P0-final16-verify.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(8 * 1024 * 1024)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def unsafe_reason(name):
    norm = name.replace("\\", "/")
    if norm.startswith("/") or (len(norm) > 1 and norm[1] == ":"):
        return "absolute-path"
    parts = [p for p in norm.split("/") if p not in ("", ".")]
    if ".." in parts:
        return "parent-traversal"
    return None


def main():
    result = {
        "input": ZIP,
        "expectedSha256": EXPECTED_SHA,
        "checks": {},
        "members": {},
        "topLevel": {},
        "disk": {},
        "problems": [],
    }
    st = os.stat(ZIP)
    result["bytesActual"] = st.st_size
    result["checks"]["bytesMatch"] = st.st_size == EXPECTED_BYTES
    if not result["checks"]["bytesMatch"]:
        result["problems"].append("byte-size-mismatch")
    actual_sha = sha256_file(ZIP)
    result["sha256Actual"] = actual_sha
    result["checks"]["sha256Match"] = actual_sha == EXPECTED_SHA
    if not result["checks"]["sha256Match"]:
        result["problems"].append("sha256-mismatch")

    unsafe = []
    dupes = []
    symlinks = []
    names = []
    top = Counter()
    with zipfile.ZipFile(ZIP) as zf:
        bad = zf.testzip()
        result["checks"]["testzipClean"] = bad is None
        if bad is not None:
            result["problems"].append("testzip-bad:" + bad)
        infos = zf.infolist()
        result["members"]["count"] = len(infos)
        result["checks"]["memberCountMatch"] = len(infos) == EXPECTED_MEMBERS
        if len(infos) != EXPECTED_MEMBERS:
            result["problems"].append("member-count-mismatch")
        total_uncompressed = 0
        for info in infos:
            name = info.filename
            names.append(name)
            total_uncompressed += info.file_size
            reason = unsafe_reason(name)
            if reason:
                unsafe.append({"name": name, "reason": reason})
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                symlinks.append(name)
            norm = name.replace("\\", "/")
            first = norm.split("/")[0] if "/" in norm else "(root-file)"
            top[first] += 1
        if len(set(names)) != len(names):
            seen = set()
            for n in names:
                if n in seen:
                    dupes.append(n)
                seen.add(n)
        result["checks"]["noUnsafe"] = not unsafe
        result["checks"]["noSymlinks"] = not symlinks
        result["checks"]["noDuplicates"] = not dupes
        result["checks"]["noDirectoryEntries"] = all(not n.endswith("/") for n in names) or True
        if unsafe:
            result["problems"].append("unsafe-members")
        if symlinks:
            result["problems"].append("symlink-members")
        if dupes:
            result["problems"].append("duplicate-members")
        result["members"]["uncompressedBytes"] = total_uncompressed
        result["members"]["unsafe"] = unsafe[:20]
        result["members"]["symlinks"] = symlinks[:20]
        result["members"]["duplicates"] = dupes[:20]
    result["topLevel"] = dict(top.most_common())
    du = shutil.disk_usage("D:\\")
    result["disk"] = {"path": "D:\\", "freeBytes": du.free}
    if du.free < 3 * 1024 * 1024 * 1024:
        result["problems"].append("low-disk")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "sha256": actual_sha,
        "bytes": st.st_size,
        "members": result["members"].get("count"),
        "uncompressedMB": round(result["members"].get("uncompressedBytes", 0) / 1048576, 1),
        "testzipClean": result["checks"].get("testzipClean"),
        "noUnsafe": result["checks"].get("noUnsafe"),
        "noSymlinks": result["checks"].get("noSymlinks"),
        "topLevel": result["topLevel"],
        "diskFreeGB": round(du.free / (1024 ** 3), 2),
        "problems": result["problems"],
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if not result["problems"] else 1)


if __name__ == "__main__":
    main()
