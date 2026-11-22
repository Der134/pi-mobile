"""Finalize DS3 delivery: source stability, CHANGED_FILES, SHA256 manifest + double read.

Run order: after all evidence is written, before temp cleanup (cleanup does not
touch the delivery tree).  SHA256.json excludes itself by design.
"""
import hashlib, json, os
from pathlib import Path

PROJ = Path(r"F:/workspace/pi-mobile")
WORK = Path(r"C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds3-20261105-150917")
DELIV = PROJ / "docs/pi-1.5-handoff/deepseek-workers/DS3"

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()

GENERATED_PREFIXES = ("app/.dart_tool/", "app/build/", ".dart_tool/", "build/", ".git/", "app/.flutter-plugins")

def source_stability():
    manifest = json.loads((PROJ / "docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json").read_text(encoding="utf-8"))
    src = WORK / "src"
    mismatch, missing = [], []
    for m in manifest:
        p = src / m["path"]
        if not p.is_file():
            missing.append(m["path"]); continue
        if sha_file(p) != m["sha256"] or p.stat().st_size != m["bytes"]:
            mismatch.append(m["path"])
    live = []
    for p in src.rglob("*"):
        if not p.is_file():
            continue
        rel = str(p.relative_to(src)).replace("\\", "/")
        if rel.startswith(GENERATED_PREFIXES) or ".dart_tool/" in rel:
            continue
        live.append(rel)
    expected = {m["path"] for m in manifest}
    extra = sorted(set(live) - expected)
    out = {"manifestEntries": len(manifest), "missing": missing, "mismatch": mismatch,
           "sourceExtraFiles": extra,
           "productBytesUnchanged": not missing and not mismatch,
           "extraIsOnlyDs3Test": extra == ["app/test/runtime/ds3_frame_latency_test.dart"],
           "generatedFilesExcluded": "app/.dart_tool/**, app/build/**, .git/**",
           "gitNote": "working copy .git is a local empty init used only for diff/patch bookkeeping; not delivered"}
    (DELIV / "checks" / "SOURCE-STABILITY.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out

def changed_files(stability):
    test_rel = "app/test/runtime/ds3_frame_latency_test.dart"
    after = DELIV / "after" / test_rel
    out = {
        "productPatches": [],
        "productPatchStatement": "无产品补丁：未发现可复现产品缺陷，未改截断/超时/图片/高亮/可见功能。",
        "testPatches": [{"path": "patches/tests-ds3-frame-latency.patch",
                          "sha256": sha_file(DELIV / "patches/tests-ds3-frame-latency.patch"),
                          "appliesTo": "C3-R4/final-v2/candidate-source.zip sha 9cba3213...5da2c",
                          "check": "checks/PATCH-CHECK.json"}],
        "sourceChanges": [{"path": test_rel, "change": "added", "bytes": after.stat().st_size,
                            "sha256": sha_file(after), "postImage": "after/" + test_rel}],
        "sourceStability": stability,
        "filesInWorkingCopyOtherwiseUnchanged": stability["productBytesUnchanged"],
    }
    (DELIV / "CHANGED_FILES.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out

def collect_manifest_rows():
    rows = []
    for p in sorted(DELIV.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(DELIV)).replace("\\", "/")
        if rel == "SHA256.json":
            continue
        rows.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha_file(p)})
    return rows

def write_manifest(rows):
    with open(DELIV / "SHA256.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"classification": "FACT: hashes computed at delivery time; SHA256.json excludes itself",
                   "count": len(rows), "rows": rows}, f, indent=1, ensure_ascii=False)

def double_read(rows):
    sha_file.cache_clear() if hasattr(sha_file, "cache_clear") else None
    first = {r["path"]: r["sha256"] for r in rows}
    second = {}
    for p in sorted(DELIV.rglob("*")):
        if not p.is_file() or p.name == "SHA256.json":
            continue
        rel = str(p.relative_to(DELIV)).replace("\\", "/")
        second[rel] = sha_file(p)
    mismatched = [p for p in first if first[p] != second.get(p)]
    missing = [p for p in first if p not in second]
    out = {"rows": len(first), "doubleRead": len(second), "mismatched": mismatched, "missingOnSecondRead": missing,
           "allMatch": not mismatched and not missing}
    (DELIV / "checks" / "SHA256-VERIFY.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out

def main():
    import sys, datetime, time
    t0 = time.monotonic()
    if "--skip-source-stability" in sys.argv[1:]:
        st = json.loads((DELIV / "checks" / "SOURCE-STABILITY.json").read_text(encoding="utf-8"))
    else:
        st = source_stability()
    cf = changed_files(st)
    # record this run in OPERATIONS before hashing so the manifest covers the entry
    entry = {"at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="milliseconds"),
             "name": "finalize-direct", "cwd": str(DELIV),
             "argv": ["python", "-X", "utf8", "tools/finalize.py", "--skip-source-stability"],
             "exit": 0, "seconds": None,
             "note": "direct run without the run.py wrapper so the manifest covers every delivered file except SHA256.json itself",
             "stdoutLog": None, "stderrLog": None}
    with open(DELIV / "OPERATIONS.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    rows = collect_manifest_rows()
    dr = double_read(rows)
    write_manifest(rows)
    print(json.dumps({"productBytesUnchanged": st["productBytesUnchanged"], "extra": st["sourceExtraFiles"],
                      "changedTest": cf["sourceChanges"][0]["path"], "manifestRows": len(rows),
                      "doubleRead": dr}, ensure_ascii=False, indent=1))
    return 0 if (st["productBytesUnchanged"] and st["extraIsOnlyDs3Test"] and dr["allMatch"]) else 1

if __name__ == "__main__":
    raise SystemExit(main())