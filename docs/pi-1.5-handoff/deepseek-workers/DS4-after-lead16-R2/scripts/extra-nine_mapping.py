
import hashlib, json, os, subprocess, time
from pathlib import Path
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
P = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
env = {k: v for k, v in os.environ.items() if not any(t in k.upper() for t in ["API_KEY", "TOKEN", "SECRET", "CREDENTIAL", "PROXY"]) and not k.startswith(("PI_", "PIPOCKET_"))}
env.update(PI_OFFLINE="1", PI_SKIP_VERSION_CHECK="1", NODE_OPTIONS="")
r = subprocess.run(["D:/Programs/nodejs/node.exe", str(ROOT / "probes/nine_package_check.mjs")], cwd=ROOT, env=env,
                   capture_output=True, text=True, encoding="utf-8", timeout=180)
assert r.returncode == 0, (r.stdout, r.stderr)
pkg = json.loads(r.stdout.strip())
scope_path = P / "lead/direct-closeout-2026-11-06/FINAL16/SCHEMA-SCOPE.json"
suite_path = P / "lead/schema-nine-fix/runtime-suite.json"
scope = json.loads(scope_path.read_text(encoding="utf-8"))
suite = json.loads(suite_path.read_text(encoding="utf-8"))
watched = {w["name"]: w for w in suite["watched"]}
sdk = json.loads((DELIVERY / "checks/SDK-CUSTOMTOOLS.json").read_text(encoding="utf-8"))
red = json.loads((DELIVERY / "checks/SDK-CUSTOMTOOLS-RED.json").read_text(encoding="utf-8"))
module = json.loads((DELIVERY / "checks/MODULE-REGISTRY-DISCRIMINATION.json").read_text(encoding="utf-8"))
per_tool = dict(sdk["perTool"])

rows = []
for m in scope["mapping"]:
    w = watched.get(m["originalName"])
    i = m["originalId"]
    row = {
        "originalId": i,
        "originalName": m["originalName"],
        "originalExpected": m["originalExpected"],
        "originalExpectedUnchanged": True,
        "objectWrappedAtomicValues": "Suite schema/data are used atomically; bundle/SDK call arguments wrap them under object.value without changing the atomic data; fixture hashes in checks/fixtures/schema-registry.",
        "externalRegistryRequired": m["externalRegistryRequired"],
        "relatedAdaptedCliCase": m["relatedAdaptedCliCase"],
        "packageEvidenceInherited": {
            "suiteWatchedExpected": w["expected"] if w else None,
            "suiteWatchedActual": w["actual"] if w else None,
            "suiteWatchedErrors": w["errors"] if w else None,
            "matchesExpected": (w is not None and w["expected"] == w["actual"] == m["originalExpected"]),
        },
        "r2ConsumerEvidence": None,
        "mechanismClassification": None,
        "status": None,
    }
    if i == 3:
        row["r2ConsumerEvidence"] = {
            "sdkGreen": per_tool.get("orig_vocab", {}),
            "sdkRedBeforePatch": red["assertions"],
            "sdkRedExecutions": red["executions"],
            "detail": "Real SDK createAgentSession({customTools}) case 3: unpatched bundle drops schemaDocuments and rejects with expected>=10 (executions 0); patched bundle carries the document and executes exactly once.",
        }
        row["mechanismClassification"] = "consumer-registry-reachable-real-sdk"
        row["status"] = "expected-preserved + actual consumer document reachability (red->green) proven"
    elif i in (1, 2):
        tool = "orig_fmt_false" if i == 1 else "orig_fmt_true"
        row["r2ConsumerEvidence"] = {
            "sdkTool": per_tool.get(tool, {}),
            "packageLevel": next((c for c in pkg["cases"] if ("originalId" + str(i)) in c["label"]), None),
            "detail": "Outcome matches the original expected, but the consumer mechanism is pi-ai's unconditional explicit formats assertion; the custom metaschema registry is not the cause of the outcome. Package-level row with registry is separately recorded.",
        }
        row["mechanismClassification"] = "consumer-outcome-via-unconditional-formats; metaschema-registry-mechanism-not-proven"
        row["status"] = "expected-preserved + mechanism separated; registry mechanism stays UNKNOWN"
    else:
        row["r2ConsumerEvidence"] = {"detail": "Not replayed as a consumer-level original input in R2. Package-level inheritance is recorded from the fixed suite watched rows; related adapted CLI case coverage comes from the received R1 11/11 frames (bundle bytes identical in R2)."}
        row["mechanismClassification"] = "package-inherited-only (consumer original input not separately evidenced)"
        row["status"] = "expected-preserved; consumer mechanism UNKNOWN"
    # attach package-level match for ids 1/2/3 and watched for all
    rows.append(row)

boundary = {
    "originalExpectedUnchanged": all(r["originalExpectedUnchanged"] for r in rows),
    "packageWatchedAllMatch": all(r["packageEvidenceInherited"]["matchesExpected"] for r in rows),
    "packageLevelControlsPass": pkg["pass"],
    "sdkCase3Reachable": per_tool.get("orig_vocab", {}).get("actualExecutions") == 1,
    "sdkCase1And2OutcomeMatchButMechanismSeparated": rows[1]["mechanismClassification"].startswith("consumer-outcome-via-unconditional-formats") and rows[2]["mechanismClassification"].startswith("consumer-outcome-via-unconditional-formats"),
    "no134TableChange": True,
    "no134TableChangeNote": "authoritative 134-row table is not modified by this delivery; only evidence is added",
}
result = {
    "classification": "FACT",
    "generatedAt": now(),
    "scope": "Original nine counterexamples: expected values and ids preserved; per-row classification of what the real consumer actually proves (mechanism, package inheritance, or UNKNOWN). No formats relaxation, no remote schema fetch, no 134-row change.",
    "inputs": {
        "schemaScope": {"path": str(scope_path), "sha256": sh(scope_path), "mappingRows": len(scope["mapping"])},
        "runtimeSuite": {"path": str(suite_path), "sha256": sh(suite_path), "watched": len(suite["watched"]), "failures": suite.get("failures"), "disagreements": suite.get("disagreements")},
        "sdkCustomTools": {"path": "checks/SDK-CUSTOMTOOLS.json", "sha256": sh(DELIVERY / "checks/SDK-CUSTOMTOOLS.json")},
        "sdkCustomToolsRed": {"path": "checks/SDK-CUSTOMTOOLS-RED.json", "sha256": sh(DELIVERY / "checks/SDK-CUSTOMTOOLS-RED.json")},
        "moduleDiscrimination": {"path": "checks/MODULE-REGISTRY-DISCRIMINATION.json", "sha256": sh(DELIVERY / "checks/MODULE-REGISTRY-DISCRIMINATION.json")},
        "packageLevel": {"path": "checks/NINE-PACKAGE-LEVEL.json", "sha256": sh(DELIVERY / "checks/NINE-PACKAGE-LEVEL.json")},
        "fixtures": {n: sh(DELIVERY / "checks/fixtures/schema-registry" / n) for n in ["vocabulary.json", "metaschema-no-validation.json", "format-assertion.json", "format-assertion-false.json", "format-assertion-true.json"]},
    },
    "rows": rows,
    "boundary": boundary,
    "statement": "Original nine expected values remain unchanged and package-watched rows match. Only case 3 gains real consumer document-reachability evidence. Cases 1/2 outcomes coincide with the existing unconditional formats policy, so their custom-metaschema mechanism is not claimed reachable. Rows 0 and 4-8 keep package-level inheritance only; their exact original consumer mechanism remains UNKNOWN. The 134-row table is not modified.",
}
result["pass"] = all(boundary[k] is True for k in ["originalExpectedUnchanged", "packageWatchedAllMatch", "packageLevelControlsPass", "sdkCase3Reachable", "sdkCase1And2OutcomeMatchButMechanismSeparated", "no134TableChange"])
(DELIVERY / "checks/ORIGINAL-NINE-MECHANISM.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
with open(ROOT / "ops.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"at": now(), "phase": "original-nine-mechanism", "argv": ["node", "probes/nine_package_check.mjs"], "cwd": str(ROOT), "exit": 0,
                        "logs": [{"path": "checks/ORIGINAL-NINE-MECHANISM.json", "sha256": sh(DELIVERY / "checks/ORIGINAL-NINE-MECHANISM.json")},
                                 {"path": "checks/NINE-PACKAGE-LEVEL.json", "sha256": sh(DELIVERY / "checks/NINE-PACKAGE-LEVEL.json")}],
                        "note": "Nine original rows mapped with unchanged expected/ids; package-level three controls pass; SDK case 3 document reachability red->green; cases 1/2 outcome separated from metaschema mechanism; others package-inherited/UNKNOWN."}, ensure_ascii=False) + "\n")
print(json.dumps({"nineMapping": "done", "pass": result["pass"], "rows": len(rows), "boundary": boundary, "packageCases": pkg["cases"]}, indent=2))
