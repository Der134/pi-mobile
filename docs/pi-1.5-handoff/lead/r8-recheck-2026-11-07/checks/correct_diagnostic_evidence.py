import hashlib
import json
from pathlib import Path

root = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R8\tablet")
out = Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\diagnostic-count-correction.json")
rows = []
for number in (1, 2, 3):
    source = root / f"events-attempt{number}.jsonl"
    data = source.read_bytes()
    source_sha = hashlib.sha256(data).hexdigest()
    events = [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]
    for event in events:
        item = event.get("data") or {}
        if event.get("type") != "tool_result" or item.get("toolName") != "lens_diagnostics":
            continue
        if "typescript:6133" not in (item.get("advisoryRules") or []):
            continue
        details = item.get("details") or {}
        if (details.get("totalBlocking") != item.get("blockingCount") + 1 or
                details.get("totalAdvisories") != 0 or item.get("advisoryCount") != 1):
            raise RuntimeError(f"unexpected source counts in round {number}, call {item.get('callId')}")
        rows.append({
            "round": number, "eventSha256": source_sha,
            "runId": event.get("run_id"), "callId": item.get("callId"),
            "original": {"blockingCount": item["blockingCount"],
                         "advisoryCount": item["advisoryCount"],
                         "blockingRules": item["blockingRules"],
                         "advisoryRules": item["advisoryRules"]},
            "corrected": {"blockingCount": details["totalBlocking"], "advisoryCount": 0,
                          "blockingRules": item["blockingRules"] + ["typescript:6133"],
                          "advisoryRules": []},
            "basis": {k: details.get(k) for k in
                      ("totalBlocking", "totalErrors", "totalWarnings", "totalAdvisories")},
        })
if len(rows) != 12 or any([r["callId"] for r in rows if r["round"] == n] != [6, 16, 18, 21]
                          for n in (1, 2, 3)):
    raise RuntimeError("unexpected affected rows")
result = {"kind": "evidence correction; original event files remain unchanged", "rows": rows}
out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("corrected", len(rows), "records; sha256", hashlib.sha256(out.read_bytes()).hexdigest())
