#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P1: verify DS4 task-local inputs + extract baseline source and bind hashes."""
import hashlib, json, os, sys, zipfile, time

ROOT = r"F:\workspace\pi-mobile"
TEMP = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
OUT = os.path.join(ROOT, r"docs\pi-1.5-handoff\deepseek-workers\DS4\checks")
os.makedirs(OUT, exist_ok=True)

def sha256(p, bs=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(bs)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

# --- task-local inputs to verify independently (not only via reports) ---
inputs = [
    (r"docs\pi-1.5-handoff\C3-R4\final-v2\candidate-source.zip", "9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c"),
    (r"docs\pi-1.5-handoff\C4-R1\main-task\powerline-rpc.patch", "52fc1d0cd56b59282296baae260f757752a5b1009a1a85891c7cad034ebfc343"),
    (r"docs\pi-1.5-handoff\C4-R1\main-task\powerline-index.before.ts", "17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd"),
    (r"docs\pi-1.5-handoff\C4-R1\main-task\powerline-index.ts", "006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51"),
    (r"docs\pi-1.5-handoff\C4-R2\hint-fix\aggregate-product.patch", "b832c3eed7a99cd941bb2f3d1060076258b970d9069e5923865d1eba58a253aa"),
    (r"docs\pi-1.5-handoff\C4-R2\hint-fix\aggregate-tests.patch", "e0e293204ff9acae9c0bd2cefdcdf17ae857cb70f88f0c9528796e5abc34f561"),
    (r"docs\pi-1.5-handoff\C4-R2\hint-fix\local-command-product.patch", "14be0c5ce9ac8fc175186d4348a606c746b7a4524781cf92c61666aca119b5e0"),
    (r"docs\pi-1.5-handoff\C4-R2\consumer-fix\provider-form-lifecycle.patch", "f6fbcc0a9997baa7fe57cc54fb633d30981a7a6ab37dcc8ec55eec9c07e55330"),
    (r"docs\pi-1.5-handoff\C4-R2\model-fix\model-picker-lifecycle.patch", "3711593c7f85f61360669175ea89f866e0019a75fada1e4869c8cbeeabc8f670"),
    (r"docs\pi-1.5-handoff\C4-R2\hint-fix\candidate-source.zip", "fb2889dd533be2862c390bc0d09204fa88885686dbee30b84119a4f6a889ac14"),
    (r"docs\pi-1.5-handoff\W1\W1-EXTENSIONS.md", "7e8eda7ede1b1bc9c714aa4c5d4bb4e09c184c3f8ccfccf749e47ee083d66a9b"),
    (r"docs\pi-1.5-handoff\W3\candidate\app\assets\engine\pi.tgz", "65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c"),
]
res = {"classification": "FACT", "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "inputs": []}
ok = True
for rel, want in inputs:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        res["inputs"].append({"path": rel, "status": "MISSING"}); ok = False; continue
    got = sha256(p)
    good = got == want
    ok = ok and good
    res["inputs"].append({"path": rel, "bytes": os.path.getsize(p), "sha256": got,
                          "expected": want, "match": good})
res["allMatch"] = ok

# --- extract baseline 600-file source to own TEMP ---
zs = os.path.join(ROOT, r"docs\pi-1.5-handoff\C3-R4\final-v2\candidate-source.zip")
dest = os.path.join(TEMP, "src-baseline")
if not os.path.isdir(dest) or len(os.listdir(dest)) == 0:
    os.makedirs(dest, exist_ok=True)
    with zipfile.ZipFile(zs) as z:
        bad = z.testzip()
        res["zipTest"] = "ok" if bad is None else bad
        members = z.namelist()
        # path safety
        unsafe = [n for n in members if n.startswith("/") or ".." in n.replace("\\", "/").split("/")]
        res["zipMembers"] = len(members)
        res["unsafePaths"] = unsafe
        z.extractall(dest)
else:
    res["zipTest"] = "skipped-existing"

# --- bind extracted files against R2 final manifest ---
man = json.load(open(os.path.join(ROOT, r"docs\pi-1.5-handoff\C4-R2\hint-fix\SOURCE-MANIFEST.json"), encoding="utf-8"))
final = {f["path"]: f for f in man["files"]}
extracted = {}
for dirpath, _, files in os.walk(dest):
    for fn in files:
        full = os.path.join(dirpath, fn)
        rel = os.path.relpath(full, dest).replace("\\", "/")
        extracted[rel] = sha256(full)
mismatch, missing_in_base, matched = [], [], 0
for rel, f in final.items():
    if rel not in extracted:
        missing_in_base.append(rel)
    elif extracted[rel] == f["sha256"]:
        matched += 1
    else:
        mismatch.append({"path": rel, "baseline": extracted[rel], "final": f["sha256"]})
extra_in_base = sorted(set(extracted) - set(final))
res["baseline"] = {
    "dir": dest, "files": len(extracted), "manifestFiles": len(final),
    "matchedSame": matched, "changedByPatches": mismatch,
    "addedByPatches": missing_in_base, "extraneous": extra_in_base,
    "expectedChanged": 4, "expectedAdded": 2,
}
res["pass"] = (ok and res.get("zipTest") in ("ok", "skipped-existing") and len(extracted) == 600
               and len(mismatch) == 4 and len(missing_in_base) == 2 and not extra_in_base
               and not res.get("unsafePaths"))
with open(os.path.join(OUT, "P1-inputs-and-baseline.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "allInputsMatch": ok,
                  "baselineFiles": len(extracted), "changed": [m["path"] for m in mismatch],
                  "added": missing_in_base, "zipTest": res.get("zipTest")}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)
