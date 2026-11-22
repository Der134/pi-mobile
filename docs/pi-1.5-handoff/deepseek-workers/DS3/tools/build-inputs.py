"""Build DS3 INPUTS.json: dispatch-level fixed inputs (49) plus task-local evidence
inputs used by this worker.  Every row has a full 64-hex sha256 and byte size.
"""
import hashlib, json, os
from pathlib import Path

PROJ = Path(r"F:/workspace/pi-mobile")
HANDOFF = PROJ / "docs/pi-1.5-handoff"
DELIV = HANDOFF / "deepseek-workers/DS3"

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def row(rel, note=""):
    path = PROJ / rel if not rel.startswith("docs/") and not rel.startswith("F:/") else Path(rel)
    if not path.is_absolute():
        path = PROJ / rel
    rec = {"path": str(path.relative_to(PROJ)).replace("\\", "/") if str(path).startswith(str(PROJ)) else str(path),
           "bytes": path.stat().st_size, "sha256": sha(path)}
    if note:
        rec["note"] = note
    return rec

def main():
    dispatch = json.loads((HANDOFF / "deepseek-dispatch-2026-11-05/INPUTS.json").read_text(encoding="utf-8"))
    dispatch_rows = [{"path": f["path"], "bytes": f["bytes"], "sha256": f["sha256"]} for f in dispatch["files"]]
    local = [
        row("docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip", "common baseline source"),
        row("docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json", "600-member manifest used for extraction acceptance"),
        row("docs/pi-1.5-handoff/C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk", "main APK, asset13, hash checked only"),
        row("docs/pi-1.5-handoff/lead/C3-R4-latest-review/structured/diagnostic-leaf-fix.patch", "canonical diagnostic leaf patch"),
        row("docs/pi-1.5-handoff/lead/C3-R4-latest-review/large/original-summary.json", "original 185.17s large summary"),
        row("docs/pi-1.5-handoff/lead/C3-R4-latest-review/large/agent-result.json", "host Agent layer"),
        row("docs/pi-1.5-handoff/lead/C3-R4-latest-review/large/rpc-result.json", "host CLI RPC layer"),
        row("docs/pi-1.5-handoff/lead/C3-R4-latest-review/pipeline/PIPELINE-RESULT.json", "host pipeline result"),
        row("docs/pi-1.5-handoff/C3-R4/final-v2/phone-recovery-and-cases/large-observation.json", "185.17s observation"),
        row("docs/pi-1.5-handoff/C3-R4/large-followup-tool-evidence.json", "serial7 three tool ids"),
        row("docs/pi-1.5-handoff/C3-R4/input-check/trace-verification.json", "provenance of recovered 96-row traces"),
        row("docs/pi-1.5-handoff/C3-R3/phone-c1-trace-abort/engine-rpc-trace.jsonl", "recovered abort trace (sha d00f00ae)"),
        row("docs/pi-1.5-handoff/C3-R3/phone-c1-trace-success/engine-rpc-trace.jsonl", "recovered success trace (sha 983cd844)"),
        row("docs/pi-1.5-handoff/lead/direct-fixes/phone/server/requests.jsonl", "leader phone request metadata"),
        row("docs/pi-1.5-handoff/lead/direct-fixes/phone/server/finish.jsonl", "leader phone finish metadata (4/9 serials)"),
        row("docs/pi-1.5-handoff/lead/direct-fixes/phone/CLEANUP.json", "phone cleanup record"),
        row("docs/pi-1.5-handoff/lead/direct-fixes/C2-integrate/asset-build.json", "C2 asset build record"),
        row("docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz", "schema14 engine asset (DS5 scope)"),
        row("docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/engine_manifest.json", "schema14 manifest"),
        row("docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz", "W3 pi 1.5.0 engine used by the correlation run"),
    ]
    out = {
        "classification": "FACT for every hash in this file (computed by tools/build-inputs.py at build time)",
        "dispatchFixedInputs": {"count": len(dispatch_rows), "verifiedBy": "docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/verify-dispatch.py",
                                "verifierOutput": "checks/DISPATCH-VERIFY.json", "rows": dispatch_rows},
        "taskLocalInputs": local,
        "scopeNote": "path hashes do not imply acceptance; this worker did not read user credentials and did not operate any device",
    }
    (DELIV / "INPUTS.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"dispatchInputs": len(dispatch_rows), "taskLocalInputs": len(local)}))

if __name__ == "__main__":
    main()
