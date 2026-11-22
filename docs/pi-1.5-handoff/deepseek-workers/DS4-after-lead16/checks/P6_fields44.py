#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P6: re-verify the 44 schema paths and the models two-row consumers.
- resolve every pointer in the fixed official schema (SHA c9ed2141...)
- compare category/kind with the frozen C4-R2 row classification
- re-check each exact-row documentation line against the fixed generated docs
- re-read the App consumer chain in the rebuilt 602-file source (file:line)
Numbering/owner from C4-R1/R2 is preserved; no rows added."""
import hashlib, json, os, re, sys

W = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff"
T = r"C:\Users\12648\AppData\Local\Temp\ds4a16-20261106-7f3a9c"
REPO = os.path.join(T, "repo")
OUT = os.path.join(W, r"deepseek-workers\DS4-after-lead16")
CHK = os.path.join(OUT, "checks")
os.makedirs(CHK, exist_ok=True)
SCHEMA = os.path.join(W, r"C1-R5\consumers\sources\official\models.schema.json")
DOCS = os.path.join(W, r"C4-R1\schema-audit\sources\official\packages\coding-agent\docs\models-configuration.md")
R2F = os.path.join(W, r"C4-R2\FIELD-44.json")
R1F = os.path.join(W, r"C4-R1\FIELD-44.json")
C1R5F = os.path.join(W, r"C1-R5\consumers\FIELD-44.json")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

schema = json.load(open(SCHEMA, encoding="utf-8"))
r2 = json.load(open(R2F, encoding="utf-8"))
r1 = json.load(open(R1F, encoding="utf-8"))
c1 = json.load(open(C1R5F, encoding="utf-8"))
doc_lines = open(DOCS, encoding="utf-8").read().splitlines()

def resolve(pointer):
    node = schema
    segs = pointer.split("/")[1:]
    i = 0
    while i < len(segs):
        seg = segs[i]
        if seg in ("properties", "$defs"):
            node = node[seg][segs[i + 1]]; i += 2
        elif seg == "patternProperties":
            node = node["patternProperties"][segs[i + 1]]; i += 2
        elif seg == "anyOf":
            node = node["anyOf"][int(segs[i + 1])]; i += 2
        elif seg == "items":
            node = node["items"]; i += 1
        elif seg in ("allOf",):
            node = node["allOf"][int(segs[i + 1])]; i += 2
        else:
            raise KeyError(f"unsupported segment {seg!r} at {i} in {pointer}")
    return node

def kind_of(node):
    if "$ref" in node:
        return "ref_location"
    t = node.get("type")
    if t in ("object", "array"):
        return "object_array_container"
    if t is not None or "anyOf" in node:
        return "scalar_or_union_field"
    return "unknown"

rows2 = r2["rows"]
rows1 = r1["rows"]
rows_c1 = c1.get("rows") or c1.get("items") or []
same_pointer_order = ([r["pointer"] for r in rows2] == [r["pointer"] for r in rows1])
if rows_c1:
    same_pointer_order = same_pointer_order and ([r["pointer"] for r in rows2] == [r["pointer"] for r in rows_c1])
rowchecks, failures = [], []
for row in rows2:
    try:
        node = resolve(row["pointer"])
        kind = kind_of(node)
        ok_cat = (kind == row["primaryCategory"]) or (
            row["primaryCategory"] == "schema_meta" and kind == "scalar_or_union_field")
        rowchecks.append({"index": row["index"], "pointer": row["pointer"], "resolvedKind": kind,
                          "expectedCategory": row["primaryCategory"], "categoryMatch": ok_cat})
        if not ok_cat:
            failures.append({"index": row["index"], "pointer": row["pointer"],
                             "resolvedKind": kind, "expected": row["primaryCategory"]})
    except Exception as e:
        failures.append({"index": row["index"], "pointer": row["pointer"], "resolveError": str(e)})

# exact-row documentation line re-check
doc_checks, doc_fail = [], []
for row in rows2:
    gr = row.get("generatedReference") or {}
    for er in gr.get("exactRows") or []:
        line = er.get("line"); raw = er.get("raw")
        if not isinstance(line, int) or raw is None:
            continue
        actual = doc_lines[line - 1] if 0 < line <= len(doc_lines) else None
        match = actual is not None and (actual == raw or actual.strip() == raw.strip())
        doc_checks.append({"index": row["index"], "line": line, "match": match})
        if not match:
            doc_fail.append({"index": row["index"], "line": line, "expected": raw[:120],
                             "actual": (actual or "")[:120]})

# App consumer chain in rebuilt 602 source (real file:line)
def grep_line(relpath, pattern, flags=0):
    p = os.path.join(REPO, relpath)
    lines = open(p, encoding="utf-8").read().splitlines()
    rx = re.compile(pattern, flags)
    return [(i + 1, ln.strip()) for i, ln in enumerate(lines) if rx.search(ln)]

consumer = {
    "provider_form": grep_line("app/lib/ui/providers_page.dart", r"SettingsManager\.saveProviderCredential|sheetRoute\s*=|completed"),
    "chat_model_list": grep_line("app/lib/chat_page.dart", r"get_available_models|provider.*id.*name|_pickModel|defaultProvider"),
    "model_picker_search": grep_line("app/lib/model_picker.dart", r"provider|name|id"),
}
# narrow the chat lines to the relevant window
consumer["chat_model_list"] = [x for x in consumer["chat_model_list"] if any(
    k in x[1] for k in ("get_available_models", "_pickModel", "defaultProvider", "modelInfo", "providers"))][:20]
consumer["model_picker_search"] = consumer["model_picker_search"][:20]

# models -> engine -> app chain from the fixed engine sources inside rebuilt source
engine_chain = {
    "model_config_js": "app/assets/engine/pi.tgz" if os.path.exists(os.path.join(REPO, "app/assets/engine/pi.tgz")) else None,
}
res = {
    "classification": "FACT",
    "task": "DS4 step 5 re-verification of the C4 44-path audit and models consumers",
    "inputs": {
        "officialSchema": {"path": SCHEMA, "sha256": sha(SCHEMA),
                           "expected": "c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75"},
        "generatedDocs": {"path": DOCS, "sha256": sha(DOCS),
                          "expected": "1eb60b0f1faad6f9fffd62ea257b545dbc983dbe4c5decc4803b1a241d604155"},
        "c4r1Field44": {"path": R1F, "sha256": sha(R1F)},
        "c4r2Field44": {"path": R2F, "sha256": sha(R2F)},
        "c1r5Field44": {"path": C1R5F, "sha256": sha(C1R5F)},
        "rebuiltSourceRepo": REPO,
        "rebuiltSourceFiles": sum(len(f) for _, _, f in os.walk(REPO)),
    },
    "pointerOrderIdenticalR1R2C1R5": same_pointer_order,
    "rowCount": len(rows2),
    "categoryCounts": r2["summary"]["primaryCategoryCounts"],
    "pointerChecks": rowchecks,
    "pointerFailures": failures,
    "docLineChecks": {"checked": len(doc_checks), "mismatches": doc_fail},
    "appConsumerChain": consumer,
    "ds4EvidenceAdded": {
        "rows_2_3_4": {
            "indirectConfigConsumer": True,
            "provedBy": "DS4-after-lead16 rebuilt source: accepted tests test/runtime/model_picker_lifecycle_test.dart and "
                        "test/runtime/provider_form_lifecycle_test.dart pass (real ChatPage picker -> set_model -> settings.json; real "
                        "ProviderCatalogPage save/clear -> models.json), and self-produced fixtures "
                        "test/runtime/ds4_produced_provider_roundtrip_test.dart + ds4_produced_picker_reopen_test.dart pass with own "
                        "provider/model fields, including disk-equality and reopen consumer assertions (P5b/P5c/P5d).",
            "testRun": "P5b-gates.json (accepted component tests exit 0), P5d-produced-tests.json (produced roundtrip/frame tests exit 0), P5c-disk-readback.json pass=true",
            "noSchemaAwareEditor": True,
            "schemaVersionConsumed": None,
            "generatedReferenceVersionConsumed": None,
        },
        "rows_not_2_3_4": "unchanged from C4-R2: no dedicated GUI control; static ProviderSpec/EnvField/UI strings; no models-schema reader",
        "externalLanguageService": "inherited from C4-R1/R2 editor-audit (VS Code 1.144.1, 71 positions); not re-run by DS4; GUI hover pixels remain UNKNOWN",
    },
    "deviceLayer": "UNKNOWN here; DS6 owns same-final-package device acceptance",
}
res["checks"] = {
    "schemaSha": sha(SCHEMA) == res["inputs"]["officialSchema"]["expected"],
    "docsSha": sha(DOCS) == res["inputs"]["generatedDocs"]["expected"],
    "rows44": len(rows2) == 44,
    "pointerOrderIdentical": same_pointer_order,
    "allPointersResolveWithSameCategory": len(failures) == 0,
    "docLinesVerified": len(doc_checks) > 0 and len(doc_fail) == 0,
    "appConsumerLinesFound": all(len(v) > 0 for v in consumer.values()),
}
res["pass"] = all(res["checks"].values())
res["failedChecks"] = [k for k, v in res["checks"].items() if not v]
# Final deliverable FIELDS-44.json: preserved rows + DS4 verification block
fields = {
    "classification": "FACT",
    "provenance": "row data inherited unchanged from C4-R2/FIELD-44.json (numbering, owner, categories preserved); "
                  "DS4 re-resolved all 44 pointers against the fixed official schema and re-checked documentation lines and App consumers",
    "summary": r2["summary"],
    "ds4Verification": {k: res[k] for k in ("inputs", "pointerOrderIdenticalR1R2C1R5", "rowCount",
                                            "categoryCounts", "pointerFailures", "docLineChecks",
                                            "appConsumerChain", "ds4EvidenceAdded", "deviceLayer", "checks", "pass")},
    "rows": rows2,
}
json.dump(res, open(os.path.join(CHK, "P6-fields44-verification.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(fields, open(os.path.join(OUT, "FIELDS-44.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": res["pass"], "failed": res["failedChecks"], "checks": res["checks"],
                  "docChecks": len(doc_checks), "docFail": len(doc_fail),
                  "consumer": {k: len(v) for k, v in consumer.items()}}, ensure_ascii=False))
sys.exit(0 if res["pass"] else 1)
