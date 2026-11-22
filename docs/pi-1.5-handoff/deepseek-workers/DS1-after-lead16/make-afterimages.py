#!/usr/bin/env python3
"""Produce the after-images of each RFC patch in a scratch copy (never in the candidate repo),
and record the before/after hashes so the leader can inspect without applying anything."""
import hashlib, json, os, shutil, subprocess, sys, tempfile

OUT = sys.argv[1]; TEMP = sys.argv[2]
PATCHES = [
    ("product-rfc-staged-extract-flush.patch", "app/lib/engine_asset_transaction.dart"),
    ("tests-rfc-first-save-budget.patch", "app/test/host/ds1_r2_exception_host.dart"),
    ("tests-rfc-closeout-first-save-budget.patch", "app/test/host/leader_settings_closeout_test.dart"),
]
src_repo = os.path.join(TEMP, "repo")
work = os.path.join(TEMP, "rfc-afterimage")
assert os.path.dirname(os.path.normpath(work)) == os.path.normpath(TEMP)
if os.path.exists(work):
    shutil.rmtree(work)
os.makedirs(work)
rows = []
for patch, rel in PATCHES:
    target = os.path.join(work, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(os.path.join(src_repo, rel.replace("/", os.sep)), target)
    r = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--verbose",
                        os.path.join(OUT, "patches", patch)],
                       cwd=work, capture_output=True, text=True)
    assert r.returncode == 0, (patch, r.stderr)
    after = os.path.join(OUT, "patches", "after", rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(after), exist_ok=True)
    shutil.copyfile(target, after)
    rows.append({"patch": patch, "file": rel,
                 "beforeSha256": hashlib.sha256(open(os.path.join(src_repo, rel.replace("/", os.sep)), "rb").read()).hexdigest(),
                 "afterSha256": hashlib.sha256(open(after, "rb").read()).hexdigest(),
                 "afterImage": "patches/after/" + rel,
                 "applyExit": r.returncode, "applyStdout": r.stdout.strip().splitlines()[:2]})
json.dump({"scratch": work, "note": "applied only inside this worker's own TEMP scratch copy; the "
           "candidate source and the delivery's patches/ stay unapplied",
           "rows": rows}, open(os.path.join(OUT, "patches", "AFTER-IMAGES.json"), "w",
                               encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps(rows, indent=1, ensure_ascii=False))
