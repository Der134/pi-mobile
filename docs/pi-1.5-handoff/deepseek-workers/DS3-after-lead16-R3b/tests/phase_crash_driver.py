"""Drive one CaseD send phase and stop at a named persisted boundary.

Two boundaries are exercised, both only against the file-backed scripted transport:

  committed  the complete send phase returned (round record + phase mapping persisted),
             then the process exits.  This is a cross-process boundary simulation.
  held       the real Device.send persisted sends.json, but the send effect was not
             observed inside its window, so _send_mode raised before the round record /
             phase commit.  This exercises the earlier adoption branch.

The driver never sees a device and never claims a real process kill.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "work" / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from ds3r1.cli import _transport_for, load_config  # noqa: E402
from ds3r1.device import Device, DeviceError, SendNotObserved  # noqa: E402
from ds3r1.lifecycle_extra import CaseD  # noqa: E402


def main(argv):
    cfg_path, world_path, tag = argv[1], argv[2], argv[3]
    boundary = argv[4] if len(argv) > 4 else "committed"
    fault = argv[5] if len(argv) > 5 else None
    if boundary not in ("committed", "held"):
        raise SystemExit("boundary must be committed or held")
    if fault not in (None, "wrong_marker", "early_exit"):
        raise SystemExit("fault must be wrong_marker or early_exit")
    if fault == "early_exit":
        # TEST-ONLY fault mode: the driver dies before reaching the persisted boundary,
        # so the gate must report a driver failure instead of accepting the round.
        print(json.dumps({"status": "DRIVER-DIED-EARLY", "boundary": boundary}))
        return 5
    cfg = load_config(cfg_path)
    transport, kind = _transport_for(cfg, world_path)
    dev = Device(cfg, transport=transport, transport_kind=kind)
    case = CaseD(cfg, dev, tag=tag, transport_kind=kind)
    case.d_preflight()
    case.run_state["phaseIndex"] = 2      # inside the D3 send phase
    case._save()
    planned = case.run_state.get("plannedRound") or {}
    try:
        record = case._send_mode("D3", "success", cfg["promptSuccess"])
    except (DeviceError, SendNotObserved) as exc:
        planned = case.run_state.get("plannedRound") or planned
        round_id = planned.get("roundId")
        case_id = "%s-%s" % (tag, round_id)
        persisted = dev.state.load_sends()
        payload = {
            "status": "DRIVER-STOPPED-AFTER-SEND",
            "boundary": "send-persisted-round-not-saved",
            "roundId": round_id, "caseId": case_id,
            "phaseIndex": int(case.run_state.get("phaseIndex", 0)),
            "sendsPersisted": len(persisted),
            "roundsPersisted": len(case.run_state.get("rounds") or {}),
            "phaseRounds": dict(case.run_state.get("phaseRounds") or {}),
            "sendPersistedForRound": case_id in persisted,
            "sendPersistedPrompt": (persisted.get(case_id) or {}).get("prompt"),
            "sendPersistedMode": (persisted.get(case_id) or {}).get("mode"),
            "error": "%s: %s" % (type(exc).__name__, str(exc)[:300]),
        }
        print(json.dumps(payload))
        ok = (payload["sendsPersisted"] == 1 and payload["roundsPersisted"] == 0
              and payload["sendPersistedForRound"])
        return 0 if ok else 1
    payload = {
        "status": "DRIVER-STOPPED-AFTER-SEND",
        "boundary": "round-persisted-phase-open",
        "roundId": record["roundId"], "caseId": record["caseId"],
        "phaseIndex": int(case.run_state.get("phaseIndex", 0)),
        "sendsPersisted": len(dev.state.load_sends()),
        "roundsPersisted": len(case.run_state.get("rounds") or {}),
        "phaseRounds": dict(case.run_state.get("phaseRounds") or {}),
        "roundGate": record.get("gate"),
        "sendPersistedForRound": record["caseId"] in dev.state.load_sends(),
    }
    ok = (payload["boundary"] == "round-persisted-phase-open"
          and payload["sendsPersisted"] == 1 and payload["roundsPersisted"] == 1
          and payload["sendPersistedForRound"])
    if fault == "wrong_marker":
        # TEST-ONLY fault mode: the boundary state is right but the marker is wrong, so
        # the gate's driver-marker check must fail.
        payload["status"] = "DRIVER-CONTINUED"
        print(json.dumps(payload))
        return 0
    print(json.dumps(payload))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
