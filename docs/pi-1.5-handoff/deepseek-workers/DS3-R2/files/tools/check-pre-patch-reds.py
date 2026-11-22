"""Reproduce the three DS3-R1 red cases against the SEALED R1 scripts (read-only).

This script imports the sealed DS3-R1 package (never the R2 copy), uses only its
explicitly simulated FakeWorld/ScriptedTransport, and records the original
fail-open behaviour.  No device command, no real subprocess, no product change.
Usage: python -B check-pre-patch-reds.py <out.json>
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import traceback
from pathlib import Path

sys.dont_write_bytecode = True

SEALED = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1")
if not (SEALED / "tools" / "ds3r1" / "cases.py").is_file():
    raise SystemExit("sealed DS3-R1 tree not found: %s" % SEALED)
sys.path.insert(0, str(SEALED / "tools"))

import ds3r1.cases as cases_mod  # noqa: E402  (sealed module)
import ds3r1.device as device_mod  # noqa: E402
import ds3r1.fakeworld as fakeworld_mod  # noqa: E402
import ds3r1.negatives as negatives_mod  # noqa: E402
import ds3r1.transport as transport_mod  # noqa: E402
from ds3r1.cases import CaseA  # noqa: E402
from ds3r1.device import Device  # noqa: E402
from ds3r1.fakeworld import FakeWorld  # noqa: E402
from ds3r1.transport import ScriptedTransport  # noqa: E402

REAL_SUBPROCESS_CALLS = {"count": 0}
_original_run = transport_mod.subprocess.run


def forbidden(*args, **kwargs):
    REAL_SUBPROCESS_CALLS["count"] += 1
    raise AssertionError("real subprocess attempted: %r" % (args,))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_sealed_case(cfg, world, tag):
    dev, transport = negatives_mod.make_device(cfg, world)
    case = CaseA(cfg, dev, tag=tag)
    result = case.execute()
    approvals = 0
    while result["status"] == "PAUSED_FOR_VISUAL_REVIEW":
        result = case.execute(visual_approval=result["pendingVisual"]["sha256"])
        approvals += 1
    return result, case, dev, transport


def main(out_path):
    transport_mod.subprocess.run = forbidden
    work = Path(tempfile.mkdtemp(prefix="ds3r2-pre-red-"))
    proof = {"scope": "FACT: sealed DS3-R1 scripts re-run read-only; explicitly simulated transport; "
                      "no real subprocess/device action",
             "sealedRoot": str(SEALED),
             "sealedModuleHashes": {name: sha(SEALED / "tools" / "ds3r1" / name)
                                    for name in ("cases.py", "device.py", "fakeworld.py",
                                                 "negatives.py", "session_probe.py", "transport.py")},
             "workRoot": str(work)}
    try:
        # ---- red 1: a completed state is reused across device/APK/tag ----
        cfg = negatives_mod.make_config(str(work / "first"))
        world = FakeWorld(cfg)
        first, case, dev, transport = run_sealed_case(cfg, world, "LEGITIMATE-FIRST-CASE")
        changed = dict(cfg)
        changed.update(deviceSerial="DIFFERENT-SERIAL",
                       apkSha256=hashlib.sha256(b"DIFFERENT-APK").hexdigest())
        newworld = FakeWorld(changed)
        newtransport = ScriptedTransport(newworld.handler)
        newdev = Device(changed, transport=newtransport)
        newcase = CaseA(changed, newdev, tag="NEW-CASE-NEW-DEVICE")
        newresult = newcase.execute()
        proof["completedStateReused"] = {
            "firstCaseStatus": first["status"],
            "newCaseStatus": newresult["status"],
            "newTransportCalls": len(newtransport.calls),
            "newConfiguredSerial": changed["deviceSerial"],
            "oldSavedSerial": case.run_state["preflight"]["serial"],
            "requestedTag": "NEW-CASE-NEW-DEVICE",
            "actualSavedTag": newcase.run_state["tag"],
            "red": (first["status"] == "PASS" and newresult["status"] == "PASS"
                    and len(newtransport.calls) == 0
                    and newcase.run_state["tag"] == "LEGITIMATE-FIRST-CASE"),
        }

        # ---- red 2: resume after visual pause trusts the cached APK ----
        cfg2 = negatives_mod.make_config(str(work / "resume"))
        world2 = FakeWorld(cfg2)
        dev2, transport2 = negatives_mod.make_device(cfg2, world2)
        case2 = CaseA(cfg2, dev2, tag="PAUSE-THEN-APK-REPLACED")
        paused = case2.execute()
        replacement = b"DIFFERENT-INSTALLED-APK-AFTER-PAUSE"

        def replaced_transport(argv):
            if len(argv) > 3 and argv[3] == "pull":
                return {"exit": 0, "side_effect": lambda: Path(argv[5]).write_bytes(replacement)}
            return world2.handler(argv)

        transport2.handler = replaced_transport
        calls_before = len(transport2.calls)
        resumeddev = Device(cfg2, transport=transport2)
        resumed = CaseA(cfg2, resumeddev, tag="PAUSE-THEN-APK-REPLACED")
        result2 = resumed.execute(visual_approval=paused["pendingVisual"]["sha256"])
        newcalls = transport2.calls[calls_before:]
        proof["resumeUsesCachedApk"] = {
            "pausedStatus": paused["status"],
            "resumedStatus": result2["status"],
            "newCommandCount": len(newcalls),
            "newApkPulls": sum("pull" in c for c in newcalls),
            "cachedApk": resumeddev.installed_apk_verified,
            "simulatedInstalledApkSha256": hashlib.sha256(replacement).hexdigest(),
            "note": "Simulated transport now returns different APK bytes for any pull; the resumed "
                    "workflow never requests them. No real installed package was changed.",
            "red": (paused["status"] == "PAUSED_FOR_VISUAL_REVIEW"
                    and result2["status"] == "PASS"
                    and sum("pull" in c for c in newcalls) == 0),
        }

        # ---- red 3: visible provider differs, session still matches config ----
        cfg3 = negatives_mod.make_config(str(work / "provider"))

        class DifferentChipWorld(FakeWorld):
            def _layout_payload(self):
                payload = super()._layout_payload()
                for window in payload["windows"]:
                    for node in window["content"]:
                        if node.get("content-desc") == "probe-c1-r2":
                            node["content-desc"] = "probe-other-provider"
                return payload

        world3 = DifferentChipWorld(cfg3)
        world3.composer = "C1R2 large"
        dev3, transport3 = negatives_mod.make_device(cfg3, world3)
        dev3.preflight("provider-preflight")
        send3 = dev3.send("PROVIDER-MISMATCH", "C1R2 large", "large", "provider")
        proof["visibleProviderMismatchAllowed"] = {
            "configuredProvider": cfg3["fakeProvider"],
            "visibleProvider": "probe-other-provider",
            "sessionProvider": world3.provider,
            "sentCount": len(world3.sends),
            "sendObserved": send3["sendObserved"],
            "red": bool(send3["sendObserved"]) and len(world3.sends) == 1,
        }
    finally:
        transport_mod.subprocess.run = _original_run
    proof["realSubprocessCalls"] = REAL_SUBPROCESS_CALLS["count"]
    proof["allThreeRedsReproduced"] = all(
        proof[k].get("red") for k in ("completedStateReused", "resumeUsesCachedApk",
                                      "visibleProviderMismatchAllowed"))
    Path(out_path).write_text(json.dumps(proof, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps({"allThreeRedsReproduced": proof["allThreeRedsReproduced"],
                      "realSubprocessCalls": proof["realSubprocessCalls"]}, ensure_ascii=False))
    return 0 if proof["allThreeRedsReproduced"] and REAL_SUBPROCESS_CALLS["count"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
