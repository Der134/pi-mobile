"""Drive one CaseD send phase and stop after the send is persisted but before commit.

This reproduces the cross-process breakpoint "sends.json written, phaseIndex not advanced".
It is a TEST DRIVER only; it never sees a device (file-backed scripted transport).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "work" / "tools"))

from ds3r1.cases import CaseRunner  # noqa: E402
from ds3r1.cli import _transport_for, load_config  # noqa: E402
from ds3r1.device import Device  # noqa: E402
from ds3r1.lifecycle_extra import CaseD  # noqa: E402


def main(argv):
    cfg_path, world_path, tag = argv[1], argv[2], argv[3]
    cfg = load_config(cfg_path)
    transport, kind = _transport_for(cfg, world_path)
    dev = Device(cfg, transport=transport, transport_kind=kind)
    case = CaseD(cfg, dev, tag=tag, transport_kind=kind)
    case.d_preflight()
    case.run_state["phaseIndex"] = 2      # inside the D3 send phase
    case._save()
    record = case._send_mode("D3", "success", cfg["promptSuccess"])
    print(json.dumps({"status": "DRIVER-STOPPED-AFTER-SEND", "roundId": record["roundId"],
                      "caseId": record["caseId"], "phaseIndex":
                      case.run_state.get("phaseIndex")}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
