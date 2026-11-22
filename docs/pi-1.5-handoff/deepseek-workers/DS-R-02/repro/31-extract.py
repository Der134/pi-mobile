# -*- coding: utf-8 -*-
import os, hashlib, zipfile, json, shutil
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106135656-aa32"
R = os.path.join(ROOT, "repro", "ds1r4", "root")
ZIP = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"
REQUIRED = ["app/test/host/leader_settings_closeout_test.dart"]
LIB = []
with zipfile.ZipFile(ZIP) as zf:
    names = zf.namelist()
    lib = [n for n in names if n.startswith("app/lib/") and not n.endswith("/")]
    want = REQUIRED + lib
    out = {"zip": ZIP, "zipMembers": len(names), "appLibMembers": len(lib), "extracted": []}
    for n in want:
        tgt = os.path.join(R, "repo", n.replace("/", os.sep))
        os.makedirs(os.path.dirname(tgt), exist_ok=True)
        data = zf.read(n)
        open(tgt, "wb").write(data)
        out["extracted"].append({"path": n, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    # exact assertions for the two test files (verify recorded values)
    for n in ["app/test/host/leader_settings_closeout_test.dart", "app/test/host/ds1_r2_exception_host.dart"]:
        data = zf.read(n)
        out.setdefault("exact", {})[n] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
json.dump(out, open(os.path.join(ROOT, "logs", "31-extract-skeleton.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({"zipMembers": out["zipMembers"], "appLibMembers": out["appLibMembers"],
                  "leaderTest": out["exact"]["app/test/host/leader_settings_closeout_test.dart"],
                  "r2Exception": out["exact"]["app/test/host/ds1_r2_exception_host.dart"],
                  "extracted": len(out["extracted"])}, ensure_ascii=False))
