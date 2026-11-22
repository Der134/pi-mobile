"""Post-process the raw correlation result into a normalized cross-layer join.

Layers joined per tool: RPC stdout frame metadata -> EngineService event row ->
SessionManager reducer timing -> ChatReducer card.  Clock note: the two Stopwatch
zeros are milliseconds apart, so a single agent_start anchor leaves ms-level
uncertainty; we report frame/seq identity as the hard link and treat |delta| under
10 ms as anchor noise, not protocol latency.
"""
import json
from pathlib import Path

DELIV = Path(__file__).resolve().parent.parent
RAW = DELIV / "checks/correlation/CORRELATION-RESULT.json"
NOISE_US = 10000

def main():
    report = json.loads(RAW.read_text(encoding="utf-8"))
    wire = report["rpcStdoutLines"]
    rows = report["engineEventRows"]
    wire_agent = next((l for l in wire if l.get("type") == "agent_start"), None)
    engine_agent = next((r for r in rows if r.get("type") == "agent_start"), None)
    offset_us = (engine_agent["recvUs"] - wire_agent["tUs"]) if (wire_agent and engine_agent) else None
    join = []
    for row in report.get("toolJoin", []):
        tool_id = row["toolCallId"]
        frame = next((l for l in wire if l.get("type") == "tool_execution_end" and l.get("toolCallId") == tool_id), None)
        frame_kind = "tool_execution_end"
        if frame is None:
            frame = next((l for l in wire if l.get("toolCallId") == tool_id), None)
            frame_kind = "toolCallId-any" if frame else None
        engine_end = next((r for r in rows if r.get("type") == "tool_execution_end" and r.get("toolCallId") == tool_id), None)
        start = next((r for r in rows if r.get("type") == "tool_execution_start" and r.get("toolCallId") == tool_id), None)
        entry = {
            "toolCallId": tool_id,
            "rpcStdout": {"frame": frame["frame"] if frame else None, "kind": frame_kind,
                          "tUs": frame["tUs"] if frame else None, "bytes": frame["bytes"] if frame else None,
                          "normalizedUs": (frame["tUs"] + offset_us) if (frame and offset_us is not None) else None},
            "engineService": {"event": "tool_execution_end",
                              "seq": engine_end["seq"] if engine_end else None,
                              "generationId": engine_end["generationId"] if engine_end else None,
                              "recvUs": engine_end["recvUs"] if engine_end else None,
                              "reduceUs": engine_end["reduceUs"] if engine_end else None},
            "engineStartEvent": {"seq": start["seq"], "recvUs": start["recvUs"]} if start else None,
            "reducerCard": row["reducerCard"],
        }
        if frame and engine_end and offset_us is not None:
            delta = engine_end["recvUs"] - (frame["tUs"] + offset_us)
            entry["pipeReadToHandlerUs"] = delta
            entry["withinAnchorNoise"] = abs(delta) < NOISE_US
        else:
            entry["pipeReadToHandlerUs"] = None
            entry["withinAnchorNoise"] = None
        entry["frameSeqIdentity"] = bool(frame and engine_end and frame["frame"] == engine_end["seq"])
        join.append(entry)
    settled = next((r for r in rows if r.get("type") == "agent_settled"), None)
    checks = {
        "threeToolsAllLayers": len(join) == 3 and all(e["rpcStdout"]["frame"] is not None and e["engineService"]["recvUs"] is not None for e in join),
        "frameSeqIdentity": all(e["frameSeqIdentity"] for e in join),
        "engineOrderMatchesStdoutOrder": [e["rpcStdout"]["frame"] for e in join] == sorted(e["rpcStdout"]["frame"] for e in join),
        "engineRecvMonotonic": [e["engineService"]["recvUs"] for e in join] == sorted(e["engineService"]["recvUs"] for e in join),
        "deltasWithinAnchorNoise": all(e.get("withinAnchorNoise") is True for e in join),
        "reducerCardsFinal": all(e["reducerCard"]["finalMarker"] and not e["reducerCard"]["running"] for e in join),
        "sameGeneration": len({e["engineService"]["generationId"] for e in join}) == 1,
    }
    out = {
        "scope": "normalized cross-layer join; hard link is frame==seq identity, deltas are anchor-limited",
        "classification": "FACT for the joined identifiers and counts; deltas are INFERENCE with ms-level uncertainty",
        "sourceRaw": str(RAW),
        "clockAnchor": {"wireAgentStartUs": wire_agent["tUs"] if wire_agent else None,
                        "engineAgentStartUs": engine_agent["recvUs"] if engine_agent else None,
                        "offsetUs": offset_us, "noiseThresholdUs": NOISE_US},
        "serverMetadata": json.loads((DELIV / "checks/correlation/SERVER-METADATA.json").read_text(encoding="utf-8")),
        "wire": report["wire"],
        "promptElapsedMs": report.get("elapsedMilliseconds"),
        "settled": {"recvUs": settled["recvUs"] if settled else None, "seq": settled["seq"] if settled else None,
                    "reduceUs": settled["reduceUs"] if settled else None},
        "toolJoin": join,
        "checks": checks,
        "limitations": ["server side records request/response metadata only; per-tool server generation time is not instrumented",
                        "no frame/GPU layer in this run; render layer is measured separately in test/runtime/ds3_frame_latency_test.dart",
                        "raw frames are not archived by design"],
    }
    (DELIV / "checks/correlation/CORRELATION-JOIN.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"checks": checks, "allChecksPass": all(checks.values()), "offsetUs": offset_us,
                      "tools": [{"id": e["toolCallId"], "frame": e["rpcStdout"]["frame"], "seq": e["engineService"]["seq"],
                                 "pipeReadToHandlerUs": e["pipeReadToHandlerUs"],
                                 "reduceUs": e["engineService"]["reduceUs"],
                                 "cardOutput": e["reducerCard"]["outputCharacters"],
                                 "cardImages": e["reducerCard"]["imageCount"]} for e in join]}, ensure_ascii=False, indent=1))
    return 0 if all(checks.values()) else 1

if __name__ == "__main__":
    raise SystemExit(main())
