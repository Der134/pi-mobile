#!/usr/bin/env python3
"""Remove only this worker's own superseded experiment directories.

Every target is resolved to an absolute real path and must be a direct child of this
worker's own TEMP root (created by this worker in this session). Any other path is refused.
No wildcard deletion of any prefix outside that root, no retry after a refusal.
"""
import json, os, sys

TEMP = os.path.realpath(os.path.normpath(sys.argv[1]))
NAMES = sys.argv[2:]
assert os.path.basename(TEMP).startswith("pipocket-ds1-after-lead16"), TEMP
report = {"tempRoot": TEMP, "targets": []}
for name in NAMES:
    p = os.path.realpath(os.path.join(TEMP, name))
    entry = {"name": name, "resolved": p}
    if os.path.dirname(p) != TEMP:
        entry["action"] = "REFUSED-not-a-direct-child-of-my-own-temp-root"
    elif not os.path.isdir(p):
        entry["action"] = "absent"
    else:
        try:
            import shutil
            shutil.rmtree(p)
            entry["action"] = "removed"
        except OSError as exc:
            entry["action"] = "failed"
            entry["error"] = str(exc)
    entry["stillExists"] = os.path.exists(p)
    report["targets"].append(entry)
print(json.dumps(report, indent=2))
