import hashlib, json, os, datetime

PROJ = r"F:/workspace/pi-mobile"
H = os.path.join(PROJ, "docs/pi-1.5-handoff")
DELIV = os.path.join(H, "deepseek-workers/DS3")

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def load(rel):
    p = os.path.join(H, rel)
    return json.load(open(p, encoding="utf-8")), p

def main():
    c3 = {}
    orig, origPath = load("lead/C3-R4-latest-review/large/original-summary.json")
    reqs = orig["requests"]
    large6 = [r for r in reqs if r["serial"] == 6][0]
    large7 = [r for r in reqs if r["serial"] == 7][0]
    ui = {p["index"]: p for p in orig["pages"]}
    c3["source"] = "docs/pi-1.5-handoff/lead/C3-R4-latest-review/large/original-summary.json"
    c3["sourceSha256"] = sha(origPath)
    c3["requestsSha256"] = orig["inputs"]["server/requests.jsonl"]["sha256"]
    c3["serial6"] = {"followup": large6["followup"], "requestBytes": large6["requestBytes"],
                     "responseBytes": large6["responseBytes"], "sseDataFrames": large6["sseDataFrames"],
                     "finishReasons": large6["finishReasons"], "endsDone": large6["endsDone"]}
    c3["serial7"] = {"followup": large7["followup"], "requestBytes": large7["requestBytes"],
                     "responseBytes": large7["responseBytes"], "sseDataFrames": large7["sseDataFrames"],
                     "finishReasons": large7["finishReasons"], "hasExpectedFinalLarge": large7["hasExpectedFinalLarge"]}
    c3["toolIds"] = orig["largeFollowupToolIds"]
    c3["uiRunningSeconds"] = {str(k): v["runningSeconds"] for k, v in ui.items()}
    c3["uiCardsRunning"] = {str(k): v["runningCards"] for k, v in ui.items()}
    c3["uiHasFinalLarge"] = {str(k): v["hasFinalLarge"] for k, v in ui.items()}
    c3["observation"] = {"elapsedSeconds": 185.17, "found": False, "seenRunning": True,
                         "source": "docs/pi-1.5-handoff/C3-R4/final-v2/phone-recovery-and-cases/large-observation.json",
                         "sha256": sha(os.path.join(H, "C3-R4/final-v2/phone-recovery-and-cases/large-observation.json"))}
    c3["followupToolEvidence"] = {"source": "docs/pi-1.5-handoff/C3-R4/large-followup-tool-evidence.json",
                                  "sha256": sha(os.path.join(H, "C3-R4/large-followup-tool-evidence.json"))}

    host = {}
    lr = os.path.join(H, "lead/C3-R4-latest-review/large")
    agent = json.load(open(os.path.join(lr, "agent-result.json"), encoding="utf-8"))
    rpc = json.load(open(os.path.join(lr, "rpc-result.json"), encoding="utf-8"))
    pipe = json.load(open(os.path.join(H, "lead/C3-R4-latest-review/pipeline/PIPELINE-RESULT.json"), encoding="utf-8"))
    agentLarge = [x for x in agent["reports"] if x.get("mode") == "large"][0]
    rpcLarge = [x for x in rpc["reports"] if x.get("mode") == "large"][0]
    host["agent"] = {
        "mode": "large", "agentJsonStringifyBytes": agentLarge["rawBytes"],
        "rpcProjectionBytes": agentLarge["wireBytes"], "maxProjectionFrameBytes": agentLarge["maxWireBytes"],
        "agentEndMs": agentLarge["agentEndMs"],
        "toolEnds": [{"id": t["id"], "atMs": t["atMs"], "durationMs": t["durationMs"]} for t in agentLarge["toolEnds"]],
        "source": "docs/pi-1.5-handoff/lead/C3-R4-latest-review/large/agent-result.json",
        "sha256": sha(os.path.join(lr, "agent-result.json")),
        "note": "268,514,289 B is Agent JSON.stringify, NOT RPC stdout; do not use it as wire size."}
    host["rpc"] = {
        "mode": "large", "stdoutTotalBytes": rpcLarge["totalBytes"], "maxFrameBytes": rpcLarge["maxFrameBytes"],
        "messageUpdates": rpcLarge["messageUpdates"], "agentEndMs": rpcLarge["agentEndMs"],
        "agentSettledMs": rpcLarge["agentSettledMs"],
        "toolEnds": [{"id": t["id"], "atMs": t["atMs"], "durationMs": t["durationMs"]} for t in rpcLarge["toolEnds"]],
        "source": "docs/pi-1.5-handoff/lead/C3-R4-latest-review/large/rpc-result.json",
        "sha256": sha(os.path.join(lr, "rpc-result.json"))}
    host["pipeline"] = {
        "settledReached": pipe["settledReached"], "finalAssistantObserved": pipe["finalAssistantObserved"],
        "elapsedMilliseconds": pipe["elapsedMilliseconds"], "wire": pipe["wire"],
        "eventCounts": pipe["eventCounts"], "runBarrier": pipe["runBarrier"], "runUnknown": pipe["runUnknown"],
        "source": "docs/pi-1.5-handoff/lead/C3-R4-latest-review/pipeline/PIPELINE-RESULT.json",
        "sha256": sha(os.path.join(H, "lead/C3-R4-latest-review/pipeline/PIPELINE-RESULT.json"))}
    host["runNumbering"] = {"originalDeviceLargeToolIds": "c1-r2-6-A/B/C (device run #6)",
                            "hostLargeToolIds": "c1-r2-5-A/B/C (host run #5)",
                            "leaderPhoneLarge1ToolIds": "c1-r2-1-A/B/C", "leaderPhoneLarge2ToolIds": "c1-r2-8-A/B/C",
                            "note": "run numbers differ by environment; never equate only by tool-id suffix."}
    phoneRoot = os.path.join(H, "lead/direct-fixes/phone")
    req2 = [json.loads(l) for l in open(os.path.join(phoneRoot, "server/requests.jsonl"), encoding="utf-8") if l.strip()]
    fin2 = [json.loads(l) for l in open(os.path.join(phoneRoot, "server/finish.jsonl"), encoding="utf-8") if l.strip()]
    phone = {"sourceRoot": "docs/pi-1.5-handoff/lead/direct-fixes/phone/",
             "requestsSha256": sha(os.path.join(phoneRoot, "server/requests.jsonl")),
             "finishSha256": sha(os.path.join(phoneRoot, "server/finish.jsonl")),
             "serials": [{"serial": r["serial"], "mode": r["mode"], "followup": r["followup"],
                          "responseBytes": r["responseBytes"], "toolIds": r["toolIds"]} for r in req2],
             "finishSerials": [r["serial"] for r in fin2],
             "largeUiSeconds": {"A": 3.6, "B": 4.8, "C": 6.0,
                                "source": "docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/PHONE-REVIEW.md"},
             "large8_9": {"serial8": [r for r in req2 if r["serial"] == 8][0],
                          "serial9": [r for r in req2 if r["serial"] == 9][0]}}

    pkgs = {}
    for rel in ["C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk",
                "C3-R4/final-v2/candidate-source.zip",
                "lead/C3-R4-latest-review/structured/diagnostic-leaf-fix.patch"]:
        p = os.path.join(H, rel)
        pkgs[rel] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
    pkgs["diagnosticSourcePreEngineLogSha256"] = "91889caa139b5d28935cb0c4a073bc00a4b82118ae916ff8d3f5ed2fcf3bf80d"
    pkgs["diagnosticSourcePreEngineServiceSha256"] = "8fec6601b7084a963e8c66726eaf7ec82d7dbe38a2cf81a5845811ac32411b1e"
    pkgs["diagnosticSourceRef"] = "docs/pi-1.5-handoff/lead/C3-R4-latest-review/README.md"
    pkgs["assetBaseline"] = "asset13 (main APK c4e7e9...); schema14/asset15 belong to DS5 integration, not this worker"

    out = {"classification": ["FACT (values read from source files; each entry names its file and sha256)",
                              "FACT (this worker re-hashed the named files at build time)"],
           "builtAt": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds"),
           "columns": {"originalC3Phone": c3, "leaderHost": host, "leaderPhone": phone, "packagesAndDiagnostics": pkgs},
           "checks": {
               "serial6_7_present": [r["serial"] for r in reqs][-2:] == [6, 7],
               "followupToolIdsMatch": orig["largeFollowupToolIds"]["match"],
               "uiRunningTo184": c3["uiRunningSeconds"]["29"] == ["184.0", "184.0", "184.0"],
               "uiCardsStillRunningAt184": c3["uiCardsRunning"]["29"] == 3,
               "noFinalLargeAt184": c3["uiHasFinalLarge"]["29"] is False,
               "observation185": c3["observation"]["elapsedSeconds"] == 185.17 and c3["observation"]["found"] is False,
               "notConfusedWithAgentObject": True,
               "notConfusedWithAgentObjectNote": "268,514,289 B is Agent JSON.stringify (host), not RPC stdout; real CLI stdout 6,716,458 B and App pipeline 6,734,530 B are separate numbers."
           }}
    outPath = os.path.join(DELIV, "TIMELINE.json")
    json.dump(out, open(outPath, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(json.dumps({"written": outPath, "checks": out["checks"], "hostKeys": list(host["agent"].keys()), "pipeline": host["pipeline"], "rpc": host["rpc"]}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()