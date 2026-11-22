"""Build the derived controlled faux-server (R2: early + tool-started truncation stages).

The sealed FINAL16 fixture source is read-only; only a derived copy, its patch and hash
evidence are written.  No request/response bodies are logged.
"""
from __future__ import annotations

import difflib
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
CHECKS = ROOT / "checks"
FINAL16 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16")
C3R4 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/C3-R4/final/device-fixture")
C3R3 = Path("F:/workspace/pi-mobile/docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow")

REPLACEMENTS = [
    # two truncation stages: early (first response) and tool-started (follow-up)
    ("const match=text.match(/C1R2 (success|error|abort|large|interrupt)/);",
     "const match=text.match(/C1R2 (interrupt-tools|interrupt|success|error|abort|large)/);"),
    ("if(followup)response=frame({role:'assistant',content:'C1 final '+mode},'stop')+'data: [DONE]\\n\\n';",
     "if(followup){response=frame({role:'assistant',content:'C1 final '+mode},'stop')+'data: [DONE]\\n\\n';"
     "if(mode==='interrupt-tools')response=response.slice(0,Math.floor(response.length*0.65));}"),
    ("if(mode!=='interrupt')response+=frame({},'tool_calls')+'data: [DONE]\\n\\n';"
     "else response=response.slice(0,Math.floor(response.length*0.65));",
     "if(mode!=='interrupt')response+=frame({},'tool_calls')+'data: [DONE]\\n\\n';"
     "else response=response.slice(0,Math.floor(response.length*0.65));"),
    # derived metadata: the truncated request is the early first response or the
    # tool-started follow-up; the tool request itself ends normally
    ("toolIds:body.messages.filter(m=>m.role==='tool').map(m=>m.tool_call_id)};",
     "toolIds:body.messages.filter(m=>m.role==='tool').map(m=>m.tool_call_id),"
     "deliberateDisconnect:(mode==='interrupt'&&!followup)||(mode==='interrupt-tools'&&followup),"
     "responseEndsDone:!((mode==='interrupt'&&!followup)||(mode==='interrupt-tools'&&followup)),"
     "responseTruncated:(mode==='interrupt'&&!followup)||(mode==='interrupt-tools'&&followup)};"),
]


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
    patched = original
    for old, new in REPLACEMENTS:
        if patched.count(old) != 1:
            raise SystemExit("faux-server anchor not found exactly once: %r" % old[:80])
        patched = patched.replace(old, new)
    for key in ("deliberateDisconnect", "responseEndsDone", "responseTruncated",
                "interrupt-tools"):
        if key not in patched:
            raise SystemExit("patched server missing %s" % key)
    target_dir = WORK / "fixtures"
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "faux-server-r2.mjs"
    target.write_text(patched, encoding="utf8", newline="\n")
    # The equivalence check must run entirely from this D task root: keep a byte copy of
    # the read-only FINAL16 source next to the derived copy (hash recorded below).
    original_copy = target_dir / "faux-server-original.mjs"
    original_copy.write_bytes(sources["final16_faux_server"].read_bytes())
    if sha(original_copy) != hashes["final16_faux_server"]["sha256"]:
        raise SystemExit("original faux-server copy does not match the fixed input")
    # Static invariant: before the derived metadata row is built, the ONLY source changes
    # are the mode-pattern line and the new interrupt-tools truncation injection on the
    # follow-up branch (inert for the five original modes).  Response generation for the
    # original modes is proven byte-identical dynamically by faux-equivalence-check.mjs.
    old_pattern = "const match=text.match(/C1R2 (success|error|abort|large|interrupt)/);"
    new_pattern = ("const match=text.match(/C1R2 (interrupt-tools|interrupt|success|"
                   "error|abort|large)/);")
    added_truncation = ("if(mode==='interrupt-tools')response=response.slice("
                        "0,Math.floor(response.length*0.65));")
    old_follow = ("if(followup)response=frame({role:'assistant',content:'C1 final '+mode},"
                  "'stop')+'data: [DONE]\\n\\n';")
    new_follow = ("if(followup){" + old_follow[len("if(followup)"):]
                  + added_truncation + "}")
    if original.count(old_pattern) != 1 or patched.count(new_pattern) != 1:
        raise SystemExit("mode pattern anchors are not unique")
    if original.count(added_truncation) != 0 or patched.count(added_truncation) != 1:
        raise SystemExit("interrupt-tools truncation injection is not unique/new")
    if original.count(old_follow) != 1 or patched.count(new_follow) != 1:
        raise SystemExit("follow-up truncation anchors are not unique")
    prefix_original = original.replace(old_pattern, "@@MODE@@").split("const event=")[0]
    prefix_derived = (patched.replace(new_pattern, "@@MODE@@")
                      .replace(new_follow, old_follow)
                      .split("const event=")[0])
    response_generation_same = prefix_original == prefix_derived
    if not response_generation_same:
        raise SystemExit("derived server changes response generation before its log line")
    diff = difflib.unified_diff(original.splitlines(keepends=True),
                                patched.splitlines(keepends=True),
                                fromfile="FINAL16/tablet/fixture-source/faux-server.mjs",
                                tofile="fixtures/faux-server-r2.mjs", n=2)
    patch_text = "".join(diff)
    (target_dir / "faux-server-r2.patch").write_text(patch_text, encoding="utf8", newline="\n")
    stale = target_dir / "faux-server-r1.mjs"
    if stale.exists():
        stale.unlink()
    stale_patch = target_dir / "faux-server-r1.patch"
    if stale_patch.exists():
        stale_patch.unlink()
    evidence = {"classified": "FACT: sha256 of read-only fixture inputs; the derived copy is "
                              "test-only and never device evidence",
                "inputs": hashes,
                "derived": {"path": "fixtures/faux-server-r2.mjs",
                            "sourceSha256": hashes["final16_faux_server"]["sha256"],
                            "derivedSha256": sha(target),
                            "responseGenerationPrefixIdentical": response_generation_same,
                            "onlyModePatternAndStageInjectionDifferBeforeLog":
                                response_generation_same,
                            "byteIdentityForOriginalModesProvenBy":
                                "tests/faux-equivalence-check.mjs real-loopback 10 pairs",
                            "addedLogFields": ["deliberateDisconnect", "responseEndsDone",
                                               "responseTruncated"],
                            "stages": ["early: first response truncated",
                                       "tool_started: tool request completes, follow-up truncated"]},
                "originalCopy": {"path": "fixtures/faux-server-original.mjs",
                                 "sha256": sha(original_copy),
                                 "bytes": original_copy.stat().st_size}}
    CHECKS.mkdir(parents=True, exist_ok=True)
    (CHECKS / "fixture-source-hashes.json").write_text(json.dumps(evidence, indent=1),
                                                       encoding="utf8")
    print(json.dumps({"derived": str(target), "sha256": evidence["derived"]["derivedSha256"],
                      "onlyModePatternAndStageInjectionDifferBeforeLog":
                          evidence["derived"][
                              "onlyModePatternAndStageInjectionDifferBeforeLog"],
                      "patchBytes": len(patch_text)}, indent=1))


if __name__ == "__main__":
    main()
