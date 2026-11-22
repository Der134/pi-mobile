#!/usr/bin/env python3
"""DS6-R2 controlled canary evidence.

The old device canary counted session/lens-state paths and hashed path lists: a content
change with the same paths was invisible and the claim "content unchanged" was unsupported.
DS6-R2 canaries are files this script creates itself with known bytes; the before/after
claim is a real per-file byte digest. Real user auth/settings/models/mcp contents are never
read: user areas are only inspected as stat metadata and that limit is stated in the report.
"""
import os
import posixpath
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds6_common as common

CANARY_DIR = "ds6-probe-canaries"
CANARY_FILES = {
    "canary-a.bin": b"DS6R2 canary A: controlled synthetic bytes, no user data.\n",
    "canary-b.txt": b"DS6R2 canary B: second controlled sample.\n",
    "canary-c.ts": b"// DS6R2 canary C\nconst canaryValue = 41;\n",
}


def canary_dir(files_root, run_id):
    return posixpath.join(files_root, CANARY_DIR, run_id)


def create(dev, files_root, run_id):
    directory = canary_dir(files_root, run_id)
    dev.run_as("mkdir -p %s && chmod 700 %s" % (shlex.quote(directory), shlex.quote(directory)))
    record = {
        "classification": "FACT",
        "kind": "controlled-canary",
        "runId": run_id,
        "dir": directory,
        "files": {},
        "contentSource": "created by ds6_canary.py; no user data",
    }
    for name, data in CANARY_FILES.items():
        path = posixpath.join(directory, name)
        dev.run_as("cat > " + shlex.quote(path), stdin=data)
        readback = dev.run_as("cat " + shlex.quote(path)).stdout
        if readback != data:
            raise common.Blocked("controlled canary readback mismatch for %s" % name)
        record["files"][name] = {
            "path": path,
            "bytes": len(readback),
            "sha256": common.sha256_bytes(readback),
        }
    return record


def verify(dev, record, run_id):
    if not isinstance(record, dict):
        raise common.InputRejected("canary record must be an object")
    if record.get("runId") != run_id:
        raise common.InputRejected("canary record belongs to another run")
    expected_dir = record.get("dir")
    if expected_dir != canary_dir_for(record, run_id):
        raise common.InputRejected("canary record dir is not this run's controlled canary dir")
    files = record.get("files") or {}
    if not files:
        raise common.InputRejected("canary record has no files")
    diffs = []
    for name, before in files.items():
        path = posixpath.join(expected_dir, name)
        raw = dev.run_as("cat %s 2>/dev/null || true" % shlex.quote(path)).stdout
        after = {"bytes": len(raw), "sha256": common.sha256_bytes(raw)}
        if after["sha256"] != before.get("sha256") or after["bytes"] != before.get("bytes"):
            diffs.append({"file": name, "before": before, "after": after})
    checks = {
        "controlledCanariesPresent": bool(files),
        "controlledCanaryBytesUnchanged": not diffs,
        "contentClaimScope": "controlled canary files only (script-created synthetic bytes)",
    }
    return {
        "classification": "FACT",
        "kind": "controlled-canary-check",
        "runId": run_id,
        "dir": expected_dir,
        "checks": checks,
        "diffs": diffs,
        "verdict": "PASS" if checks["controlledCanaryBytesUnchanged"] else "FAILED",
    }


def canary_dir_for(record, run_id):
    # The record carries the directory; validate it is the tail this module would create.
    directory = record.get("dir") or ""
    if not isinstance(directory, str) or not directory.startswith("/"):
        raise common.InputRejected("canary record dir is not absolute")
    tail = "/" + CANARY_DIR + "/" + run_id
    if not directory.endswith(tail):
        raise common.InputRejected("canary record dir does not end with %r" % tail)
    return directory


def _stat_metadata(dev, path):
    out = dev.run_as(
        "stat -c '%%n|%%s|%%Y' %s 2>/dev/null || true" % shlex.quote(path)
    ).stdout.decode("utf-8", "replace").strip()
    return out or None


def _dir_file_metadata(dev, path):
    """Per-file size/mtime only (no content read), capped for bounded output."""
    listing = dev.run_as(
        "ls -1 %s 2>/dev/null | sort | head -50" % shlex.quote(path)
    ).stdout.decode("utf-8", "replace")
    files = []
    for name in [line for line in listing.splitlines() if line.strip()]:
        files.append({"name": name, "stat": _stat_metadata(dev, posixpath.join(path, name))})
    return files


def user_metadata(dev, paths):
    """Metadata-only snapshot of user-visible areas (no file content is read)."""
    areas = {
        "pihomeSettings": paths["piHome"] + "/settings.json",
        "sessions": paths["piHome"] + "/sessions",
        "piLensState": paths["piHome"] + "/pi-lens-state",
        "userExtensions": paths["piHome"] + "/extensions",
        "modelsStore": paths["piHome"] + "/models-store.json",
    }
    entries = {}
    for name, path in areas.items():
        is_dir = dev.run_as("test -d %s && echo yes || echo no" % shlex.quote(path)).stdout.decode(
            "utf-8", "replace"
        ).strip() == "yes"
        entries[name] = {
            "path": path,
            "isDirectory": is_dir,
            "stat": _stat_metadata(dev, path),
            "files": _dir_file_metadata(dev, path) if is_dir else [],
        }
    return {
        "classification": "FACT",
        "kind": "user-metadata-only",
        "areas": entries,
        "contentRead": False,
        "limit": "name/size/mtime only (max 50 files per area); user auth/settings/models/mcp content is NOT read or claimed",
    }


def diff_user_metadata(before, after):
    diffs = []
    if not isinstance(before, dict) or not isinstance(after, dict):
        return [{"area": "*", "before": before, "after": after}]
    left = before.get("areas") or {}
    right = after.get("areas") or {}
    for key in sorted(set(left) | set(right)):
        if left.get(key) != right.get(key):
            diffs.append({"area": key, "before": left.get(key), "after": right.get(key)})
    return diffs
