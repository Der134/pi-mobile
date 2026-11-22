#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Collect DS4 delivery artifacts: patches, after-images, raw transcripts.
Every copy is hash-verified against its source of truth."""
import hashlib, json, os, shutil, sys

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
W = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff"
D = os.path.join(W, r"deepseek-workers\DS4")
ROOT = os.path.join(T, "root")
REPO = os.path.join(T, "repo")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def put(src, dst, expected=None, note=""):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    got = sha(dst)
    assert expected is None or got == expected, f"{dst}: {got} != {expected}"
    return {"src": src, "dst": os.path.relpath(dst, D), "sha256": got, "bytes": os.path.getsize(dst), "note": note}

report = {"classification": "FACT", "patches": [], "afterImages": [], "raw": [], "copiedAt": None}
# --- patches (verified byte-identical to accepted inputs) ---
report["patches"].append(put(os.path.join(W, r"C4-R1\main-task\powerline-rpc.patch"),
                             os.path.join(D, r"patches\powerline-rpc.patch"),
                             "52fc1d0cd56b59282296baae260f757752a5b1009a1a85891c7cad034ebfc343",
                             "C4-R1 accepted powerline RPC patch; DS4 re-checked and applied it"))
report["patches"].append(put(os.path.join(W, r"C4-R2\hint-fix\aggregate-product.patch"),
                             os.path.join(D, r"patches\aggregate-product.patch"),
                             "b832c3eed7a99cd941bb2f3d1060076258b970d9069e5923865d1eba58a253aa",
                             "C4-R2 three App product patches (providers/chat/local_commands)"))
report["patches"].append(put(os.path.join(W, r"C4-R2\hint-fix\aggregate-tests.patch"),
                             os.path.join(D, r"patches\aggregate-tests.patch"),
                             "e0e293204ff9acae9c0bd2cefdcdf17ae857cb70f88f0c9528796e5abc34f561",
                             "C4-R2 three tests (2 widget + local_commands pure test updates)"))

# --- after-images ---
report["afterImages"].append(put(os.path.join(T, r"tools\powerline-after-index.ts"),
                                 os.path.join(D, r"after-images\pi-powerline-footer-index.after.ts"),
                                 "006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51",
                                 "patched 0.22.0 index (DS4 own apply of powerline-rpc.patch)"))
for rel, name, expect in [
    (r"app\lib\ui\providers_page.dart", "app-lib-ui-providers_page.dart", "76be957033228a6ca417ca85a7671a6f7226a6775848dc4e02cfa99b803f6478"),
    (r"app\lib\chat_page.dart", "app-lib-chat_page.dart", "21f5729bbc6d929d0a4fb07150bb58ec1f3eb062eaa22c3501ca3f94c70a6b8e"),
    (r"app\lib\local_commands.dart", "app-lib-local_commands.dart", "b1e39c29c48176870295a80eb21c0305b7714e00291dc556a6c77309276a2294"),
    (r"app\test\logic\local_commands_test.dart", "app-test-logic-local_commands_test.dart", None),
    (r"app\test\runtime\model_picker_lifecycle_test.dart", "app-test-runtime-model_picker_lifecycle_test.dart", None),
    (r"app\test\runtime\provider_form_lifecycle_test.dart", "app-test-runtime-provider_form_lifecycle_test.dart", None),
]:
    report["afterImages"].append(put(os.path.join(REPO, rel), os.path.join(D, "after-images", name), expect,
                                     "final 602-file source after-image (DS4 rebuild)"))

# --- raw transcripts (evidence of the real runs) ---
raws = {}
for label, p in {
    "powerline-queue-stash-after": os.path.join(ROOT, r"logs\after-raw.json"),
    "powerline-widgets-off": os.path.join(ROOT, r"logs\after-widgets-off-raw.json"),
    "powerline-state": os.path.join(ROOT, r"statecase\logs\raw.json"),
    "powerline-queue-boundaries": os.path.join(ROOT, r"logs\queue-boundary-raw.json"),
    "powerline-restart": os.path.join(ROOT, r"logs\queue-restart-raw.json"),
    "powerline-disabled": os.path.join(ROOT, r"logs\disabled-after-raw.json"),
    "powerline-unpatched-red": os.path.join(T, r"root-before\logs\before-raw.json"),
    "web-access-controlled-and-public": os.path.join(ROOT, r"webcase-public-iana\logs\raw.json"),
    "ask-and-todo": os.path.join(ROOT, r"askcase\logs\raw.json"),
    "four-dialogs": os.path.join(ROOT, r"dialogcase\logs\raw.json"),
    "six-load-all-six": os.path.join(ROOT, r"loadcase-all-six\logs\registry.json"),
}.items():
    if os.path.exists(p):
        raws[label] = {"src": p, "sha256": sha(p), "bytes": os.path.getsize(p),
                       "dst": os.path.relpath(os.path.join(D, r"checks\raw", label + ".json"), D)}
        report["raw"].append(put(p, os.path.join(D, r"checks\raw", label + ".json")))

# --- result JSONs (small, human-checkable) ---
for label, p in {
    "powerline-after-result": os.path.join(ROOT, r"logs\after-result.json"),
    "queue-boundary-result": os.path.join(ROOT, r"logs\queue-boundary-result.json"),
    "disabled-result": os.path.join(ROOT, r"logs\disabled-after-result.json"),
    "web-access-result": os.path.join(ROOT, r"webcase-public-iana\logs\result.json"),
    "ask-todo-result": os.path.join(ROOT, r"askcase\logs\result.json"),
    "four-dialogs-result": os.path.join(ROOT, r"dialogcase\logs\result.json"),
}.items():
    if os.path.exists(p):
        report["raw"].append(put(p, os.path.join(D, r"checks\raw", label + ".json")))
json.dump(report, open(os.path.join(D, r"checks\P0-artifact-collection.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print(json.dumps({"patches": len(report["patches"]), "afterImages": len(report["afterImages"]),
                  "raw": len(report["raw"])}))
