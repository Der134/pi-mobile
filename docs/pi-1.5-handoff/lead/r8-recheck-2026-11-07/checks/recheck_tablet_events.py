import hashlib
import json
from pathlib import Path

root = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R8\tablet")
output = Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\r8-independent-events.json")
runs = []
for number in (1, 2, 3):
    path = root / f"events-attempt{number}.jsonl"
    data = path.read_bytes()
    events = [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]
    tools = []
    for event in events:
        if event.get("type") != "tool_result":
            continue
        item = event["data"]
        details = item.get("details") or {}
        tools.append({"name": item.get("toolName"), "callId": item.get("callId"),
                      "isError": item.get("isError"),
                      "failureKind": details.get("failureKind"),
                      "confirmed": item.get("confirmed"),
                      "blockingCount": item.get("blockingCount"),
                      "advisoryCount": item.get("advisoryCount"),
                      "blockingRules": item.get("blockingRules"),
                      "advisoryRules": item.get("advisoryRules"),
                      "detailsTotals": {k: details.get(k) for k in
                                        ("totalBlocking", "totalErrors", "totalWarnings", "totalAdvisories")},
                      "contentStart": (item.get("contentText") or "")[:180]})
    runs.append({"number": number, "sha256": hashlib.sha256(data).hexdigest(),
                 "identities": [{k: e.get(k) for k in ("run_id", "series_id", "nonce")}
                                for e in events if e.get("type") == "fixture_start"],
                 "tools": tools,
                 "dispositions": [e.get("data") for e in events if e.get("type") == "disposition"],
                 "finals": [e.get("data") for e in events if e.get("type") == "fixture_final"]})
output.write_text(json.dumps(runs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for run in runs:
    print("RUN", run["number"], "tools", len(run["tools"]),
          "errors", sum(item["isError"] is True for item in run["tools"]))
    for item in run["tools"]:
        print(item["callId"], item["name"], "isError=", item["isError"],
              "failureKind=", item["failureKind"], "confirmed=", item["confirmed"],
              "content=", item["contentStart"].replace("\n", " ")[:115])
    print("dispositions", json.dumps(run["dispositions"], ensure_ascii=False))
    for item in run["tools"]:
        if item["name"] == "lens_diagnostics":
            print("diagnostic counts", item["callId"], item["blockingCount"],
                  item["advisoryCount"], item["blockingRules"], item["advisoryRules"],
                  item["detailsTotals"])
