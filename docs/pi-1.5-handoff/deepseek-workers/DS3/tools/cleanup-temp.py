"""Cleanup: verify the temp root is this worker's own directory under %TEMP%,
archive nothing needed beyond the delivery tree, then remove it.

Refuses unless the resolved absolute path starts with the current user's TEMP and
its leaf begins with 'pipocket-ds3-'.
"""
import json, os, shutil, sys
from pathlib import Path

WORK = Path(sys.argv[1])
DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3")

def main():
    resolved = WORK.resolve()
    temp = Path(os.environ["TEMP"]).resolve()
    record = {"at": None, "requestedPath": str(WORK), "resolved": str(resolved),
              "underOwnTemp": str(resolved).lower().startswith(str(temp).lower()),
              "leafPrefixOk": resolved.name.startswith("pipocket-ds3-")}
    import datetime
    record["at"] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds")
    if not (record["underOwnTemp"] and record["leafPrefixOk"]):
        record["result"] = "REFUSED"
        (DELIV / "CLEANUP.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(record))
        return 2
    # durable copies already exist in DELIV (patches, after/, checks/fixtures); temp holds only rebuild inputs
    shutil.rmtree(resolved)
    record["deleted"] = True
    record["existsAfterDelete"] = resolved.exists()
    record["durableCopies"] = ["checks/fixtures/trace-abort.jsonl", "checks/fixtures/trace-success.jsonl",
                               "patches/tests-ds3-frame-latency.patch", "after/app/test/runtime/ds3_frame_latency_test.dart"]
    record["rebuildInputs"] = "candidate-source.zip sha 9cba3213...5da2c, W3 pi.tgz sha 65fb4a06..., pub cache path recorded in REPORT section 10"
    record["result"] = "DELETED" if not record["existsAfterDelete"] else "DELETE_INCOMPLETE"
    (DELIV / "CLEANUP.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(record, ensure_ascii=False, indent=1))
    return 0 if record["result"] == "DELETED" else 1

if __name__ == "__main__":
    raise SystemExit(main())
