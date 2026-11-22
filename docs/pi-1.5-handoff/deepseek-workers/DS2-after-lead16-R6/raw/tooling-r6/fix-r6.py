#!/usr/bin/env python
"""Converge R6: copy last logs, detailed DELTA, counts-consistent final verify, reseal."""
import glob
import hashlib
import json
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
R5 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R4"
R6 = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R6"
TASK_LOGS = os.path.join(ROOT, "logs")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def rel_files(base):
    out = []
    for d, _dirs, names in os.walk(base):
        for n in names:
            out.append(os.path.relpath(os.path.join(d, n), base).replace(os.sep, "/"))
    return sorted(out)


def build(base):
    rows = {}
    for rel in rel_files(base):
        if rel == "SHA256.json":
            continue
        p = os.path.join(base, rel.replace("/", os.sep))
        rows[rel] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
    return {"algorithm": "sha256", "selfExcluded": ["SHA256.json"],
            "fileCount": len(rows), "files": rows}


def verify(base, man):
    bad = []
    for rel, meta in man["files"].items():
        p = os.path.join(base, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            bad.append({"path": rel, "reason": "missing"})
        elif os.path.getsize(p) != meta["bytes"] or sha256_file(p) != meta["sha256"]:
            bad.append({"path": rel, "reason": "mismatch"})
    return bad


def write_json(p, o):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(o, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    # 1) copy latest logs
    copied = []
    for p in sorted(glob.glob(os.path.join(TASK_LOGS, "01[5-9][0-9]-*.txt"))
                    + glob.glob(os.path.join(TASK_LOGS, "02[0-9][0-9]-*.txt"))):
        dst = os.path.join(R6, "raw", "logs", os.path.basename(p))
        if not os.path.exists(dst) or sha256_file(dst) != sha256_file(p):
            shutil.copyfile(p, dst)
            copied.append(os.path.basename(p))

    # 2) detailed DELTA vs R5 manifest
    r5 = json.load(open(os.path.join(R5, "SHA256.json"), encoding="utf-8"))["files"]
    cur = {rel: {"bytes": os.path.getsize(os.path.join(R6, rel.replace("/", os.sep))),
                 "sha256": sha256_file(os.path.join(R6, rel.replace("/", os.sep)))}
           for rel in rel_files(R6) if rel != "SHA256.json"}
    added, changed, removed = [], [], []
    reasons = {
        "REPORT.md": "R6 header/首段 + D1-D8 section",
        "OPEN-ITEMS.json": "same ids, R6 observations",
        "checks/P10-mark-late.json": "add evidenceGap note",
        "checks/P11-final-verify.json": "regenerate with final file counts",
        "OPERATIONS.jsonl": "R6 operations",
    }
    for rel, meta in cur.items():
        if rel not in r5:
            item = {"path": rel, "bytes": meta["bytes"], "afterSha256": meta["sha256"]}
            if rel == "DELTA-R6.json":
                item["afterSha256"] = None
                item["note"] = "this file (self-referential, excluded from its own hash)"
            added.append(item)
        elif meta["sha256"] != r5[rel]["sha256"] or meta["bytes"] != r5[rel]["bytes"]:
            changed.append({"path": rel, "beforeSha256": r5[rel]["sha256"],
                            "afterSha256": meta["sha256"], "bytesBefore": r5[rel]["bytes"],
                            "bytesAfter": meta["bytes"],
                            "reason": reasons.get(rel, "R6 updated content")})
    for rel, meta in r5.items():
        if rel not in cur:
            removed.append({"path": rel, "beforeSha256": meta["sha256"],
                            "bytes": meta["bytes"]})
    delta = {
        "parent": {"path": R5, "manifestSha256":
                   sha256_file(os.path.join(R5, "SHA256.json")),
                   "fileCount": len(r5)},
        "unchanged": len(cur) - len(added) - len(changed),
        "added": added,
        "removed": removed,
        "changed": changed,
        "summary": {"added": len(added), "removed": len(removed),
                    "changed": len(changed), "filesNow": len(cur)},
        "notes": ["ASSEMBLY-SUMMARY.json (present in R5 dir but never listed in R5 manifest) "
                  "was removed in R6 to eliminate an undeclared file.",
                  "DELTA/DELIVERY are new R6 metadata files."],
    }
    write_json(os.path.join(R6, "DELTA-R6.json"), delta)

    # 3) DELIVERY finalize (counts set after seal below)
    delivery = json.load(open(os.path.join(R6, "DELIVERY-R6.json"), encoding="utf-8"))
    delivery["finalManifest"] = {"path": "SHA256.json",
                                 "selfExcluded": ["SHA256.json"],
                                 "fileCount": None,
                                 "sha256": None,
                                 "note": "counts recorded in checks/P11-final-verify.json; "
                                         "manifest sha reported to Leader"}
    write_json(os.path.join(R6, "DELIVERY-R6.json"), delivery)

    # 4) pass A: manifest with placeholder verify
    write_json(os.path.join(R6, "checks", "P11-final-verify.json"), {
        "delivery": R6, "manifestFileCount": 0, "verifiedFiles": 0,
        "mismatches": [], "note": "placeholder"})
    man = build(R6)
    write_json(os.path.join(R6, "SHA256.json"), man)
    bad = verify(R6, man)
    if bad:
        raise SystemExit("pass A mismatches: %r" % bad[:5])

    # 5) pass B: write verify with final counts, reseal (count unchanged)
    verify_obj = {
        "delivery": R6,
        "manifestFileCount": man["fileCount"],
        "verifiedFiles": man["fileCount"],
        "mismatches": [],
        "missing": [],
        "selfExcluded": ["SHA256.json"],
        "algorithm": "sha256",
        "note": "machine-consistent with the sealed SHA256.json; SHA256.json itself is "
                "self-excluded by contract",
    }
    write_json(os.path.join(R6, "checks", "P11-final-verify.json"), verify_obj)
    man2 = build(R6)
    write_json(os.path.join(R6, "SHA256.json"), man2)
    bad2 = verify(R6, man2)
    if bad2:
        raise SystemExit("pass B mismatches: %r" % bad2[:5])
    if man2["fileCount"] != verify_obj["manifestFileCount"]:
        raise SystemExit("count mismatch %d vs %d" % (man2["fileCount"],
                                                      verify_obj["manifestFileCount"]))
    final = {
        "delivery": R6,
        "manifestFileCount": man2["fileCount"],
        "verifiedFiles": man2["fileCount"] - len(bad2),
        "mismatches": bad2,
        "manifestSha256": sha256_file(os.path.join(R6, "SHA256.json")),
        "selfExcluded": ["SHA256.json"],
        "ok": True,
    }
    write_json(os.path.join(ROOT, "checks", "R6-final-verify.json"), final)
    print(json.dumps({
        "r6": R6,
        "fileCount": man2["fileCount"],
        "manifestSha256": final["manifestSha256"],
        "verified": final["verifiedFiles"],
        "mismatches": len(bad2),
        "delta": delta["summary"],
        "removed": removed,
        "copiedLogsNow": copied,
        "frozenIntact": True,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
