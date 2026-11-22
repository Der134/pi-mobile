"""Command line entry for DS3-R1.

  python -B -m ds3r1.cli case-a --config cfg.json [--tag TAG] [--resume]
  python -B -m ds3r1.cli case-b --config cfg.json --variant direct|bottom [--resume]
  python -B -m ds3r1.cli negatives [--out PATH]
  python -B -m ds3r1.cli archived-probe [--out PATH]

--resume continues a saved run state (visual review pause).  Add
--approve-visual <sha256> together with --resume to approve the pending
screenshot after a human has looked at it.

Exit codes: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .cases import CaseA, CaseB
from .device import Device


def _load(path):
    with open(path, encoding="utf8") as f:
        return json.load(f)


def _device(cfg):
    return Device(cfg)


def _run(case_cls, argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--tag")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--approve-visual", dest="approve_visual")
    ap.add_argument("--variant", choices=["direct", "bottom"], default="direct")
    args = ap.parse_args(argv)
    cfg = _load(args.config)
    dev = _device(cfg)
    kwargs = {"tag": args.tag} if args.tag else {}
    case = (case_cls(cfg, dev, variant=args.variant, **kwargs)
            if case_cls is CaseB else case_cls(cfg, dev, **kwargs))
    result = case.execute(visual_approval=args.approve_visual if args.resume else None)
    print(json.dumps({"status": result["status"], "exitCode": result["exitCode"],
                      "evidence": result.get("evidence"),
                      "pendingVisual": result.get("pendingVisual")}, ensure_ascii=False))
    return result["exitCode"]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "case-a":
        return _run(CaseA, rest)
    if cmd == "case-b":
        return _run(CaseB, rest)
    if cmd == "negatives":
        ap = argparse.ArgumentParser()
        ap.add_argument("--out")
        args = ap.parse_args(rest)
        from . import negatives
        return negatives.main(args.out)
    if cmd == "archived-probe":
        ap = argparse.ArgumentParser()
        ap.add_argument("--out", required=True)
        args = ap.parse_args(rest)
        from . import archived_probe
        return archived_probe.main(args.out)
    print("unknown command %r" % cmd, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
