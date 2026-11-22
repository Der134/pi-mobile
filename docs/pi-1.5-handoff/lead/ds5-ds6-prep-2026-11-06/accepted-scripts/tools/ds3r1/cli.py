"""Command line entry for DS3-R2 (DS3-R1 plus the identity/resume hardening).

  python -B -m ds3r1.cli case-a --config cfg.json --tag TAG [--resume] [--approve-visual SHA]
  python -B -m ds3r1.cli case-b --config cfg.json --tag TAG --variant direct|bottom [--resume]
  python -B -m ds3r1.cli negatives --out ABS_NEW_PATH.json
  python -B -m ds3r1.cli archived-probe --out ABS_NEW_PATH.json

Fresh vs resume is explicit:
  - no --resume starts a fresh run; a saved state of any kind in the configured
    gateStateRoot is rejected (identity mismatch, terminal, or unfinished);
  - --resume only continues the same non-terminal run whose identity matches;
  - --approve-visual without --resume is a usage error (never silently ignored);
  - --variant is mandatory for a fresh case-b run and is checked against the
    saved variant on resume (never silently ignored).

Relative --config paths are resolved against the delivery root (the parent of
tools/), independent of the caller's working directory.  --out must be an
absolute (or root-relative) NEW path outside this delivery tree and outside the
sealed DS3-R1 delivery, so a check run never rewrites sealed evidence.

Exit codes: 0 PASS, 1 FAILED, 2 USAGE, 3 PAUSED_FOR_VISUAL_REVIEW, 4 BLOCKED.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .cases import CaseA, CaseB, EXIT_BLOCKED, EXIT_USAGE
from .device import Device
from .identity import RunIdentityError
from .transport import SubprocessTransport

DELIVERY_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "..", ".."))
SEALED_SIBLINGS = [os.path.abspath(os.path.join(DELIVERY_ROOT, "..", "DS3-R1"))]
PATH_KEYS = ("evidenceRoot", "gateStateRoot", "fixtureRequestLog")


def resolve_under_root(path: str) -> str:
    if not path:
        return path
    if os.path.isabs(str(path)):
        return os.path.abspath(str(path))
    return os.path.abspath(os.path.join(DELIVERY_ROOT, str(path)))


def _inside(path: str, root: str) -> bool:
    path = os.path.normcase(os.path.abspath(path))
    root = os.path.normcase(os.path.abspath(root)).rstrip(os.sep) + os.sep
    return path == root.rstrip(os.sep) or path.startswith(root)


def resolve_out_path(path: str) -> str:
    if not path:
        raise ValueError("--out is required for this action")
    out = resolve_under_root(path)
    if os.path.exists(out):
        raise ValueError("--out must be a new path that does not exist yet: %s" % out)
    parent = os.path.dirname(out)
    if not os.path.isdir(parent):
        raise ValueError("--out parent directory must already exist: %s" % parent)
    for root in [DELIVERY_ROOT] + SEALED_SIBLINGS:
        if _inside(out, root):
            raise ValueError("--out must be outside the delivery tree and sealed evidence: %s" % out)
    return out


def load_config(path: str) -> dict:
    resolved = resolve_under_root(path)
    if not os.path.isfile(resolved):
        raise ValueError("config file not found: %s (resolved from %r)" % (resolved, path))
    with open(resolved, encoding="utf8") as f:
        cfg = json.load(f)
    if not isinstance(cfg, dict):
        raise ValueError("config must be a JSON object: %s" % resolved)
    for key in PATH_KEYS:
        if key in cfg and cfg[key]:
            cfg[key] = resolve_under_root(cfg[key])
    cfg["_configPath"] = resolved
    return cfg


def _transport_for(cfg, fake_world):
    if not fake_world:
        return SubprocessTransport(), "subprocess"
    from .world_file import FileWorldTransport
    world_path = resolve_under_root(fake_world)
    if not os.path.isabs(world_path):
        world_path = os.path.abspath(world_path)
    if not os.path.isfile(world_path):
        raise ValueError("--fake-world spec/state file not found: %s" % world_path)
    return FileWorldTransport(world_path, cfg), "fake-world:" + world_path


def _print_result(result):
    payload = {"status": result.get("status"), "exitCode": result.get("exitCode"),
               "evidenceClass": (result.get("result") or {}).get("evidenceClass"),
               "identity": result.get("identity"),
               "pendingVisual": result.get("pendingVisual")}
    print(json.dumps(payload, ensure_ascii=False))
    return int(result.get("exitCode", 1))


def _run_case(case_cls, argv, is_b):
    ap = argparse.ArgumentParser(prog="ds3r1.cli " + ("case-b" if is_b else "case-a"))
    ap.add_argument("--config", required=True)
    ap.add_argument("--tag")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--approve-visual", dest="approve_visual")
    if is_b:
        ap.add_argument("--variant", choices=["direct", "bottom"])
    ap.add_argument("--fake-world", dest="fake_world",
                    help="TEST ONLY: file-backed scripted transport (never device evidence)")
    args = ap.parse_args(argv)
    if args.approve_visual and not args.resume:
        ap.error("--approve-visual requires --resume")
    if is_b and not args.resume and not args.variant:
        ap.error("--variant is required for a fresh case-b run")
    try:
        cfg = load_config(args.config)
        dev = None
        transport, kind = _transport_for(cfg, args.fake_world)
        dev = Device(cfg, transport=transport, transport_kind=kind)
        kwargs = {"tag": args.tag, "resume": args.resume, "transport_kind": kind}
        if is_b:
            case = CaseB(cfg, dev, variant=args.variant, **kwargs)
        else:
            case = CaseA(cfg, dev, **kwargs)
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
    if cmd == "case-a":
        return _run_case(CaseA, rest, is_b=False)
    if cmd == "case-b":
        return _run_case(CaseB, rest, is_b=True)
    if cmd == "negatives":
        ap = argparse.ArgumentParser(prog="ds3r1.cli negatives")
        ap.add_argument("--out", required=True)
        args = ap.parse_args(rest)
        try:
            out = resolve_out_path(args.out)
        except ValueError as exc:
            print(json.dumps({"status": "USAGE", "exitCode": EXIT_USAGE,
                              "error": str(exc)}, ensure_ascii=False))
            return EXIT_USAGE
        from . import negatives
        return negatives.main(out)
    if cmd == "archived-probe":
        ap = argparse.ArgumentParser(prog="ds3r1.cli archived-probe")
        ap.add_argument("--out", required=True)
        args = ap.parse_args(rest)
        try:
            out = resolve_out_path(args.out)
        except ValueError as exc:
            print(json.dumps({"status": "USAGE", "exitCode": EXIT_USAGE,
                              "error": str(exc)}, ensure_ascii=False))
            return EXIT_USAGE
        from . import archived_probe
        return archived_probe.main(out)
    print("unknown command %r" % cmd, file=sys.stderr)
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())