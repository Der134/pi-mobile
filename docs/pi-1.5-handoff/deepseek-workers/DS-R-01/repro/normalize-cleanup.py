# -*- coding: utf-8 -*-
"""Restructure CLEANUP.json so attempt 1 (registered failure) and attempt 2 (same-path success) are both explicit."""
import json
p = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS-R-01/CLEANUP.json"
old = json.load(open(p, encoding="utf-8"))
attempt2 = (old.get("attempts") or [{}])[0]
attempt1 = {"attempt": 1, "at": old.get("at"), "method": "shutil.rmtree on resolved absolute path",
            "result": old.get("action"), "absentAfter": old.get("absentAfter", False),
            "freeBytesAfter": old.get("freeBytesAfter"), "freeBytesDelta": old.get("freeBytesDelta")}
new = {
 "classification": "FACT: DS-R removed only its own unique D workspace root after archiving evidence into the F-drive delivery; exact resolved absolute path checked before each attempt; shared/worker/sealed inputs untouched.",
 "targetRequested": old.get("targetRequested"),
 "targetResolved": old.get("targetResolved"),
 "workspaceRootResolved": old.get("workspaceRootResolved"),
 "safetyChecks": old.get("safetyChecks"),
 "freeBytesBefore": old.get("freeBytesBefore"),
 "contentBefore": old.get("contentBefore"),
 "attempts": [attempt1, attempt2],
 "absentAfter": old.get("absentAfter"),
 "freeBytesAfter": old.get("freeBytesAfter"),
 "freeBytesDelta": old.get("freeBytesDelta"),
 "pass": old.get("pass"),
 "notTouched": old.get("notTouched"),
 "note": old.get("note"),
}
open(p, "w", encoding="utf-8").write(json.dumps(new, ensure_ascii=False, indent=1) + "\n")
print(json.dumps({"attempts": len(new["attempts"]), "pass": new["pass"], "absentAfter": new["absentAfter"],
                  "a1": attempt1["result"][:60], "a2": attempt2.get("result")}, ensure_ascii=False))
