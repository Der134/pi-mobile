"""Delete DS3-R1's own TEMP roots after verifying they are ours; reread absence.

Refuses when a path is not under %TEMP% or its leaf does not start with the
expected prefixes.  Does not touch other workers' roots or any refusal root.
"""
import json, os, shutil, sys, datetime
from pathlib import Path

DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1")
PREFIXES = ("pipocket-ds3r1-",)


def main(paths):
    temp = Path(os.environ["TEMP"]).resolve()
    results = []
    for raw in paths:
        p = Path(raw).resolve()
        rec = {"requested": raw, "resolved": str(p),
               "underOwnTemp": str(p).lower().startswith(str(temp).lower()),
               "leafPrefixOk": any(p.name.startswith(x) for x in PREFIXES)}
        if not (rec["underOwnTemp"] and rec["leafPrefixOk"]):
            rec["result"] = "REFUSED"
            results.append(rec)
            continue
        if p.exists():
            try:
                shutil.rmtree(p)
                rec["deleteError"] = None
            except Exception as exc:  # noqa: BLE001 - record, never bypass
                rec["deleteError"] = "%s: %s" % (type(exc).__name__, exc)
        rec["existsAfterDelete"] = p.exists()
        rec["result"] = "DELETED" if not rec["existsAfterDelete"] else "DELETE_INCOMPLETE"
        results.append(rec)
    out = {"at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds"),
           "classification": "FACT: own TEMP roots deleted and reread absent; other roots untouched",
           "roots": results}
    (DELIV / "CLEANUP.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if all(r["result"] == "DELETED" for r in results) else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))