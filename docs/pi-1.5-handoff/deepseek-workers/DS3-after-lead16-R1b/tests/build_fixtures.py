"""Build the controlled faux-server R1 copy and hash the FINAL16 sanitized fixtures.

The sealed FINAL16/lead fixture source is READ ONLY; this writes only a derived copy in
the isolated work tree plus its unified patch and hash evidence.
"""
from __future__ import annotations

import difflib
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
CHECKS = ROOT / "checks-prep"
FINAL16 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16")
C3R4 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/C3-R4/final/device-fixture")
C3R3 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow")
ANCHOR = ("toolIds:body.messages.filter(m=>m.role==='tool').map(m=>m.tool_call_id)};")
INJECT = ("toolIds:body.messages.filter(m=>m.role==='tool').map(m=>m.tool_call_id),"
          "deliberateDisconnect:mode==='interrupt',"
          "responseEndsDone:mode!=='interrupt',"
          "responseTruncated:mode==='interrupt'};")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sources = {
        "final16_faux_server": FINAL16 / "tablet/fixture-source/faux-server.mjs",
        "final16_probe": FINAL16 / "tablet/fixture-source/probe-engine16.ts",
        "final16_image": FINAL16 / "tablet/fixture-source/image.png",
        "final16_settings": FINAL16 / "tablet/fixture-source/settings.json",
        "final16_engine_args": FINAL16 / "tablet/fixture-source/engine_args.json",
        "final16_probe_owner": FINAL16 / "tablet/fixture-source/probe-engine16-owner.json",
        "c3r4_faux_server_reference": C3R4 / "faux-server.mjs",
        "c3r3_probe_reference": C3R3 / "probe-c1-r2.ts",
        "c3r3_image_reference": C3R3 / "image.png",
    }
    hashes = {}
    for key, path in sources.items():
        if not path.is_file():
            raise SystemExit("missing fixture input: %s" % path)
        hashes[key] = {"path": str(path), "bytes": path.stat().st_size, "sha256": sha(path)}
    original = sources["final16_faux_server"].read_text(encoding="utf8")
    if original.count(ANCHOR) != 1:
        raise SystemExit("faux-server logging anchor not found exactly once")
    patched = original.replace(ANCHOR, INJECT)
    for key in ("deliberateDisconnect", "responseEndsDone", "responseTruncated"):
        if key not in patched:
            raise SystemExit("patched server missing %s" % key)
    target = WORK / "fixtures" / "faux-server-r1.mjs"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(patched, encoding="utf8", newline="\n")
    diff = difflib.unified_diff(original.splitlines(keepends=True),
                                patched.splitlines(keepends=True),
                                fromfile="FINAL16/tablet/fixture-source/faux-server.mjs",
                                tofile="fixtures/faux-server-r1.mjs", n=2)
    patch_text = "".join(diff)
    (WORK / "fixtures" / "faux-server-r1.patch").write_text(patch_text, encoding="utf8",
                                                             newline="\n")
    evidence = {"classified": "FACT: sha256 of read-only fixture inputs; derived copy is "
                              "test-only and never device evidence",
                "inputs": hashes,
                "derived": {"path": "fixtures/faux-server-r1.mjs",
                            "sourceSha256": hashes["final16_faux_server"]["sha256"],
                            "derivedSha256": sha(target),
                            "addedLogFields": ["deliberateDisconnect", "responseEndsDone",
                                               "responseTruncated"],
                            "responseGenerationUnchanged": patched.split("const event=")[0]
                            == original.split("const event=")[0]}}
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "fixture-source-hashes.json").write_text(json.dumps(evidence, indent=1),
                                                       encoding="utf8")
    print(json.dumps(evidence, indent=1)[:2500])


if __name__ == "__main__":
    main()
