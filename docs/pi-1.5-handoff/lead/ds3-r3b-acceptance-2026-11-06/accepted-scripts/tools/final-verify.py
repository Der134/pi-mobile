import hashlib, json, os
from pathlib import Path
DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1")
OLD = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

man = json.loads((DELIV / "SHA256.json").read_text(encoding="utf-8"))
rows = {r["path"]: r for r in man["rows"]}
files = sorted(str(p.relative_to(DELIV)).replace("\\", "/") for p in DELIV.rglob("*") if p.is_file())
listed = sorted(rows)
missing = [f for f in listed if f not in files]
unlisted = [f for f in files if f not in rows and f != "SHA256.json"]
mismatch = [f for f in listed if sha(DELIV / f) != rows[f]["sha256"] or (DELIV / f).stat().st_size != rows[f]["bytes"]]
pyc = [f for f in files if f.endswith(".pyc")]
verify = json.loads((DELIV / "checks/SHA256-VERIFY.json").read_text(encoding="utf-8"))
checks = json.loads((DELIV / "checks/CHECKS.json").read_text(encoding="utf-8"))
neg = json.loads((DELIV / "checks/NEGATIVES.json").read_text(encoding="utf-8"))
shapes = json.loads((DELIV / "checks/ARCHIVED-UI-SHAPES.json").read_text(encoding="utf-8"))
src = json.loads((DELIV / "checks/SOURCE-VERIFICATION.json").read_text(encoding="utf-8"))
oldver = json.loads((DELIV / "checks/OLD-DELIVERY-VERIFICATION.json").read_text(encoding="utf-8"))
report = (DELIV / "REPORT.md").read_text(encoding="utf-8")
out = {
 "manifestRows": len(rows), "treeFiles": len(files),
 "treeEqualsManifestPlusSelf": len(files) == len(rows) + 1,
 "missingFromTree": missing, "unlistedFiles": unlisted, "hashMismatch": mismatch,
 "pycInDelivery": pyc,
 "verifyAllMatch": verify.get("allMatch"), "postWrite": verify.get("writtenBeforeManifest"),
 "negatives": {"tests": neg.get("tests"), "passed": neg.get("passed"),
               "realSubprocessCalls": neg.get("realSubprocessCalls")},
 "archivedShapesAllPass": shapes.get("allAssertionsPass"),
 "sourceAllMatch": src.get("allMatch"), "sourceMembers": src.get("members"),
 "oldDeliveryOnlyKnownMismatch": oldver.get("onlyKnownMismatch"),
 "logicExit": next((c.get("exit") for c in checks["commands"] if c["name"] == "full logic runner"), None),
 "logicTail": next((c.get("tail") for c in checks["commands"] if c["name"] == "full logic runner"), None),
 "runtimeTail": next((c.get("tail") for c in checks["commands"] if c["name"] == "affected runtime suite"), None),
 "analyzeTail": next((c.get("tail") for c in checks["commands"] if c["name"] == "dart analyze"), None),
 "reportHas63": "63/63" in report,
 "tempRootsLeft": [p.name for p in Path(os.environ["TEMP"]).glob("pipocket-ds3r1-*")],
}
out["allGood"] = (out["treeEqualsManifestPlusSelf"] and not missing and not unlisted and not mismatch and not pyc
                  and verify.get("allMatch") and neg.get("passed") == neg.get("tests")
                  and shapes.get("allAssertionsPass") and src.get("allMatch")
                  and oldver.get("onlyKnownMismatch") and out["logicExit"] == 0)
print(json.dumps(out, ensure_ascii=False, indent=1))
