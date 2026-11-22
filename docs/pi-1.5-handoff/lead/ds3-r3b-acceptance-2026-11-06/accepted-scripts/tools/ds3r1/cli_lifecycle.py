"""CLI for the additive DS3 lifecycle cases (disconnect / background-resume / old-generation).

Usage (run from the tools/ directory, same as the sealed ds3r1.cli):
  python -B -m ds3r1.cli_lifecycle case-c --config cfg.json --tag TAG
  python -B -m ds3r1.cli_lifecycle case-c-tools --config cfg.json --tag TAG
  python -B -m ds3r1.cli_lifecycle case-d --config cfg.json --tag TAG [--resume] [--approve-visual SHA]
  python -B -m ds3r1.cli_lifecycle case-e --config cfg.json --tag TAG [--resume]

Fresh/resume and the identity gates are inherited unchanged from ds3r1.cases.CaseRunner.
The environment is a real device only unless --fake-world is passed (TEST ONLY; never device
evidence). Exit codes: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.
"""
from __future__ import annotations

import argparse
import json
import sys

from .cases import EXIT_BLOCKED, EXIT_USAGE
from .cli import _transport_for, load_config
from .device import Device
from .identity import RunIdentityError
from .lifecycle_extra import CaseC, CaseCTools, CaseD, CaseE

CASES = {"case-c": CaseC, "case-c-tools": CaseCTools, "case-d": CaseD, "case-e": CaseE}


def _print_result(result):
    payload = {"status": result.get("status"), "exitCode": result.get("exitCode"),
               "evidenceClass": (result.get("result") or {}).get("evidenceClass"),
               "identity": result.get("identity"),
               "pendingVisual": result.get("pendingVisual"),
               "evidence": result.get("evidence")}
    print(json.dumps(payload, ensure_ascii=False))
    return int(result.get("exitCode", 1))


def _run_case(case_cls, argv):
    ap = argparse.ArgumentParser(prog="ds3r1.cli_lifecycle " + argv[0] if argv else "case")
    ap.add_argument("--config", required=True)
    ap.add_argument("--tag")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--approve-visual", dest="approve_visual")
    ap.add_argument("--fake-world", dest="fake_world",
                    help="TEST ONLY: file-backed scripted transport (never device evidence)")
    args = ap.parse_args(argv[1:])
    if args.approve_visual and not args.resume:
        ap.error("--approve-visual requires --resume")
    try:
        cfg = load_config(args.config)
        transport, kind = _transport_for(cfg, args.fake_world)
        dev = Device(cfg, transport=transport, transport_kind=kind)
        case = case_cls(cfg, dev, tag=args.tag, resume=args.resume, transport_kind=kind)
    except RunIdentityError as exc:
        print(json.dumps({"status": "BLOCKED", "exitCode": EXIT_BLOCKED,
                          "reasons": exc.reasons}, ensure_ascii=False))
        return EXIT_BLOCKED
    except ValueError as exc:
        print(json.dumps({"status": "USAGE", "exitCode": EXIT_USAGE,
                          "error": str(exc)}, ensure_ascii=False))
        return EXIT_USAGE
    result = case.execute(visual_approval=args.approve_visual if args.resume else None)
    return _print_result(result)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return EXIT_USAGE
    cmd, rest = argv[0], argv[1:]
    if cmd not in CASES:
        print("unknown command %r" % cmd, file=sys.stderr)
        return EXIT_USAGE
    return _run_case(CASES[cmd], [cmd] + rest)


if __name__ == "__main__":
    sys.exit(main())
