import hashlib, json, os
from pathlib import Path
OLD = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3")
DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

man = json.loads((OLD / "SHA256.json").read_text(encoding="utf-8"))
rows = {r["path"]: r for r in man["rows"]}
actual = {}
for p in OLD.rglob("*"):
    if p.is_file():
        rel = str(p.relative_to(OLD)).replace("\\", "/")
        if rel == "SHA256.json":
            continue
        actual[rel] = {"bytes": p.stat().st_size, "sha256": sha(p)}
mismatch, missing, unlisted = [], [], []
for rel, rec in rows.items():
    if rel not in actual:
        missing.append(rel)
    elif actual[rel]["sha256"] != rec["sha256"]:
        mismatch.append({"path": rel, "manifestSha256": rec["sha256"],
                         "actualSha256": actual[rel]["sha256"],
                         "sameBytes": actual[rel]["bytes"] == rec["bytes"],
                         "manifestBytes": rec["bytes"], "actualBytes": actual[rel]["bytes"]})
for rel in actual:
    if rel not in rows:
        unlisted.append(rel)
pyc = [p for p in OLD.rglob("*.pyc")]
pyc_rows = [{"path": str(p.relative_to(OLD)).replace("\\", "/"), "sha256": sha(p),
             "bytes": p.stat().st_size,
             "inManifest": str(p.relative_to(OLD)).replace("\\", "/") in rows}
            for p in pyc]
out = {"classification": "FACT: old DS3 delivery re-hashed read-only at the start of DS3-R1",
       "oldManifestSha256": sha(OLD / "SHA256.json"), "manifestRows": len(rows),
       "actualMembersExcludingManifest": len(actual),
       "missingListed": missing, "unlisted": unlisted,
       "mismatched": mismatch, "pycFiles": pyc_rows,
       "onlyKnownMismatch": [m["path"] for m in mismatch] == ["checks/SHA256-VERIFY.json"]
                             and not missing and not unlisted,
       "note": "the old delivery was not modified; its stale manifest is explained in EXPLAIN-SHA256-VERIFY-MISMATCH.json"}
(DELIV / "checks").mkdir(parents=True, exist_ok=True)
(DELIV / "checks" / "OLD-DELIVERY-VERIFICATION.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")

# explain the mismatch with the exact write order
verify = mismatch[0] if mismatch else {}
ops = [json.loads(l) for l in (OLD / "OPERATIONS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
final_ops = [o for o in ops if o.get("name", "").startswith("finalize")]
explain = {
  "classification": "FACT for hashes/timestamps; INFERENCE for the causal write order stated below",
  "question": "Why does checks/SHA256-VERIFY.json in the old delivery not match its own manifest row?",
  "observed": verify,
  "oldManifestRowForVerify": rows.get("checks/SHA256-VERIFY.json"),
  "oldManifestRowForManifest": None,
  "timestamps": {"SHA256VERIFYmtime": None, "SHA256mtime": None},
  "rootCause": ("The old finalize.py collected manifest rows BEFORE double_read() rewrote "
                "checks/SHA256-VERIFY.json, then wrote SHA256.json from that earlier snapshot. "
                "So the manifest recorded the previous run's VERIFY hash (content derived from a "
                "different row count), while the file on disk was overwritten in the same run "
                "4 ms before the manifest was written. This is a self-check ordering bug in the "
                "tool, not a changed expectation."),
  "sequenceInOldFinalize": [
    "rows = collect_manifest_rows()  # hashes existing VERIFY (from the previous finalize run)",
    "double_read(rows)               # rewrites checks/SHA256-VERIFY.json",
    "write_manifest(rows)            # writes SHA256.json with the pre-overwrite VERIFY hash"],
  "whyNotSilentlyFixed": ("The old delivery is preserved byte-for-byte; DS3-R1 does not edit it "
                          "or change its expected hash. The fix is in the new finalize.py ordering "
                          "and the new manifest is self-consistent by construction."),
  "events": [{"name": o["name"], "at": o.get("at"), "exit": o.get("exit"), "seconds": o.get("seconds")}
             for o in final_ops],
}
import datetime
for key, path in (("SHA256VERIFYmtime", OLD / "checks/SHA256-VERIFY.json"), ("SHA256mtime", OLD / "SHA256.json")):
    explain["timestamps"][key] = datetime.datetime.fromtimestamp(path.stat().st_mtime).isoformat()
(DELIV / "checks" / "EXPLAIN-SHA256-VERIFY-MISMATCH.json").write_text(
    json.dumps(explain, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"onlyKnownMismatch": out["onlyKnownMismatch"], "mismatch": mismatch,
                  "unlisted": unlisted, "missing": missing, "pyc": pyc_rows}, ensure_ascii=False)[:2000])
