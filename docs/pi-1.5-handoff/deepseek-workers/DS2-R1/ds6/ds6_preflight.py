#!/usr/bin/env python3
"""DS6-R1 standalone preflight entry (kept for review runs).

Normal stages do NOT depend on this being run separately: ds6_common.run_stage and every
stage script call common.preflight themselves at entry. This entry exists so a reviewer can
inspect the full preflight evidence for one device/APK pair.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds6_common as common


def main():
    parser = argparse.ArgumentParser(prog="ds6_preflight")
    parser.add_argument("--adb")
    parser.add_argument("--expect", required=True)
    parser.add_argument("--phase", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    result = {"classification": "FACT", "stage": "preflight", "phase": args.phase, "verdict": None}
    code = 0
    try:
        exp = common.load_expect(args.expect)
        adb = common.find_adb(args.adb)
        run = common.make_run("preflight-" + args.phase, os.path.dirname(os.path.abspath(args.report)), exp)
        dev = common.Device(adb, exp["serial"], exp["packageName"], run["outDir"])
        evidence = common.preflight(dev, exp, run, args.out)
        result.update({"runId": run["run_id"], "evidence": evidence, "verdict": "PASS"})
    except common.InputRejected as exc:
        result["verdict"] = "REJECTED_INPUT"
        result["error"] = str(exc)
        code = common.InputRejected.exit_code
    except common.Blocked as exc:
        result["verdict"] = "BLOCKED"
        result["error"] = str(exc)
        code = common.Blocked.exit_code
    common.save_json(args.report, result)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    sys.exit(0 if result.get("verdict") == "PASS" else code)


if __name__ == "__main__":
    main()
