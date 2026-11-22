"""Create explicit errata; leave the worker's sealed tree unchanged."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
r6 = here.parents[1] / "deepseek-workers/DS2-after-lead16-R6"
evidence = json.loads((here / "VERIFICATION.json").read_text(encoding="utf-8"))
out = here / "corrections"
out.mkdir(exist_ok=True)
delta = json.loads((r6 / "DELTA-R6.json").read_text(encoding="utf-8"))
source_manifest = json.loads((r6 / "SHA256.json").read_text(encoding="utf-8"))["files"]
delta["qualification"] = {"classification": "FACT", "sourceDirectory": str(r6), "manifestSha256": evidence["R6"]["manifestSha256"], "meaning": "All row paths describe the original immutable R6 directory, not this correction file. Original DELTA self metadata is therefore verifiable here."}
for row in delta["added"]:
    if row["path"] == "DELTA-R6.json":
        row["bytes"] = source_manifest[row["path"]]["bytes"]
        row["afterSha256"] = source_manifest[row["path"]]["sha256"]
        row["note"] = "Metadata for the original R6 DELTA file; not this correction's own hash."
delta["parentUnlistedFiles"] = {"ASSEMBLY-SUMMARY.json": "Present outside parent manifest; absent from R6. Not counted as a removed manifest member."}
(out / "DELTA-R6-CORRECTED.json").write_text(json.dumps(delta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
records = {
    "sourceManifestSha256": evidence["R6"]["manifestSha256"],
    "sealedOriginalsChanged": False,
    "overrides": [
        {"id": "Q1-RESTORE-EVIDENCE", "source": "checks/P10-mark-late.json", "classification": "UNKNOWN", "supersedesForAcceptance": ["status: restore path GREEN", "triggerFACT", "restoredFACT", "fixtureFinalFACT", "restoreAndFinalEqual"], "reason": "The referenced 47965-byte raw stream is unavailable. These are retained historical reported summaries, not independently re-verifiable runtime proof. The file's evidenceGap already acknowledges this.", "closeWhen": "Recover original raw stream or obtain a new run with unique attempt/run/session identity, full input/results and restored/final hashes archived before further attempts."},
        {"id": "Q2-LIFECYCLE-CAUSE", "source": "REPORT.md:26", "classification": "UNKNOWN", "observableFact": "Archived UI shows an unconfirmed-stop barrier; EngineService after-image contains the exact timeout and foreground-error strings.", "reason": "The current record does not isolate product, native foreground-service channel, emulator, test sequence or host-resource causes. Do not exclude product defects or classify the observations as environment-only.", "closeWhen": "Capture generation/stopIntent/queue/effect/native FGS completion and PID/child states under fixed bytes, fixture and workload; use a discriminating controlled comparison."},
        {"id": "Q3-DEVICE-LABEL", "classification": "FACT", "serial": "02888C1205441540", "archivedIdentity": "physical tablet, model 25053RP5CC", "source": "lead/ds6-r1-review-2026-11-06/DEVICE-RESULT.md and its archived identity samples", "scope": "Historical identity only; no live device command in this review. R6 labels physical phone do not create phone-test evidence."},
        {"id": "Q4-TIME", "classification": "UNKNOWN", "source": "checks/R6-STATUS-D1-D8.json.generatedAt", "reason": "19:xx is an explicit placeholder, not a parseable actual timestamp. Use the original operation logs for time ordering."},
        {"id": "Q5-RECEIPT-VS-CLEANUP", "classification": "INFERENCE", "reason": "Accepting the sealed files does not close D1/D2/D3/D5/D6 or independently establish that the task root has no unique material. No cleanup approval or deletion is performed by this review."}
    ]
}
(out / "EVIDENCE-QUALIFICATIONS.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for rows in (delta["added"], delta["changed"]):
    for row in rows:
        expected = source_manifest[row["path"]]
        assert row.get("afterSha256", expected["sha256"]) == expected["sha256"]
        assert row.get("afterBytes", row.get("bytes", expected["bytes"])) == expected["bytes"]
print(json.dumps({"correctedDelta": str(out / "DELTA-R6-CORRECTED.json"), "qualifications": len(records["overrides"]), "sealedOriginalsChanged": False}))
