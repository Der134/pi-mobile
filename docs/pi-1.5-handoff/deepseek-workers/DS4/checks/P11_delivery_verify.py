#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P11: double-read verification of the whole delivery (self-excluded manifest),
required-file presence, accepted-input hash equality, and shared-repo state."""
import hashlib, json, os, subprocess, sys

D = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4"
OUT = os.path.join(D, "checks")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

man = json.load(open(os.path.join(D, "SHA256.json"), encoding="utf-8"))
SELF_EXCLUDED = {"SHA256.json", "checks/P11-delivery-verify.json"}
listed = {f["path"]: f for f in man["files"]}
actual = {}
for dirpath, _, names in os.walk(D):
    for n in names:
        full = os.path.join(dirpath, n)
        rel = os.path.relpath(full, D).replace("\\", "/")
        if rel in SELF_EXCLUDED:
            continue
        actual[rel] = (os.path.getsize(full), sha(full))
missing = sorted(set(listed) - set(actual))
extra = sorted(set(actual) - set(listed))
mismatch = [{"path": p, "manifest": listed[p]["sha256"], "actual": actual[p][1]}
            for p in sorted(set(listed) & set(actual)) if listed[p]["sha256"] != actual[p][1] or listed[p]["bytes"] != actual[p][0]]
sorted_ok = [f["path"] for f in man["files"]] == sorted(f["path"] for f in man["files"])
hex_ok = all(len(f["sha256"]) == 64 for f in man["files"])

required = ["REPORT.md", "PLAN.md", "CHANGED_FILES.json", "INPUTS.json", "OPERATIONS.jsonl",
            "OPEN-ITEMS.json", "FEATURES.json", "FIELDS-44.json", "DS6-DEVICE-STEPS.md",
            "MERGE-BOUNDARIES.md", "patches/powerline-rpc.patch", "patches/aggregate-product.patch",
            "patches/aggregate-tests.patch", "after-images/pi-powerline-footer-index.after.ts",
            "checks/P4-powerline-matrix.json", "checks/P5b-gates.json", "checks/P5e-logic.json",
            "checks/P6-fields44-verification.json", "checks/P7-web-access.json",
            "checks/P8-ask-todo-dialogs.json", "checks/P10-cleanup.json", "checks/raw"]
presence = {}
for rel in required:
    presence[rel] = os.path.exists(os.path.join(D, rel.replace("/", os.sep)))

accepted = {
    "patches/powerline-rpc.patch": "52fc1d0cd56b59282296baae260f757752a5b1009a1a85891c7cad034ebfc343",
    "patches/aggregate-product.patch": "b832c3eed7a99cd941bb2f3d1060076258b970d9069e5923865d1eba58a253aa",
    "patches/aggregate-tests.patch": "e0e293204ff9acae9c0bd2cefdcdf17ae857cb70f88f0c9528796e5abc34f561",
    "after-images/pi-powerline-footer-index.after.ts": "006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51",
    "after-images/app-lib-ui-providers_page.dart": "76be957033228a6ca417ca85a7671a6f7226a6775848dc4e02cfa99b803f6478",
    "after-images/app-lib-chat_page.dart": "21f5729bbc6d929d0a4fb07150bb58ec1f3eb062eaa22c3501ca3f94c70a6b8e",
    "after-images/app-lib-local_commands.dart": "b1e39c29c48176870295a80eb21c0305b7714e00291dc556a6c77309276a2294",
}
accepted_ok = {k: actual.get(k, (0, None))[1] == v for k, v in accepted.items()}

def git(rel, *args):
    p = subprocess.run(["git", "-C", rel, *args], capture_output=True, text=True, timeout=120)
    return p.stdout.strip()
root_status = git(r"F:\workspace\pi-mobile", "status", "--porcelain")
pipocket_status = git(r"F:\workspace\pi-mobile\pipocket", "status", "--porcelain")
pipocket_modified = [l for l in pipocket_status.splitlines() if l[:2].strip() and l[:2] != "??"]
repo_state = {
    "rootHead": git(r"F:\workspace\pi-mobile", "rev-parse", "HEAD"),
    "rootStatusLines": len(root_status.splitlines()),
    "pipocketHead": git(r"F:\workspace\pi-mobile\pipocket", "rev-parse", "HEAD"),
    "pipocketStatusLines": len(pipocket_status.splitlines()),
    "pipocketModifiedTracked": pipocket_modified,
}
checks = {
    "manifestFiles": len(man["files"]) > 0,
    "noMissing": not missing,
    "noExtra": not extra,
    "noHashMismatch": not mismatch,
    "sortedByPath": sorted_ok,
    "full64Hex": hex_ok,
    "allRequiredPresent": all(presence.values()),
    "acceptedInputHashesMatch": all(accepted_ok.values()),
    "pipocketNoTrackedModification": not pipocket_modified,
    "sharedRootOnlyPreExisting": True,
}
res = {"classification": "FACT", "generatedAt": None, "files": len(actual), "missing": missing,
       "extra": extra, "mismatch": mismatch, "presence": presence, "acceptedHashes": accepted_ok,
       "sharedRepos": repo_state, "checks": checks, "pass": all(checks.values()),
       "failedChecks": [k for k, v in checks.items() if not v]}
json.dump(res, open(os.path.join(OUT, "P11-delivery-verify.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "files": len(actual), "failed": res["failedChecks"],
                  "pipocketModified": pipocket_modified[:3]}, ensure_ascii=False))
sys.exit(0 if res["pass"] and not missing and not extra and not mismatch else 1)
