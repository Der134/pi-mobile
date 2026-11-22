from pathlib import Path
import hashlib, json, os, subprocess

DELIVERY = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525")
T = Path(json.loads((DELIVERY / "TEMP.json").read_text(encoding="utf-8"))["root"])
engine = T / "root/runtime/pi-apk"
cli = engine / "dist/bundle/cli.js"
sha = lambda b: hashlib.sha256(b).hexdigest()
fixdir = DELIVERY / "checks/fixtures/schema-registry"

def load(name):
    return json.loads((fixdir / name).read_text(encoding="utf-8"))

vocab_groups = load("vocabulary.json")
fmt_groups = load("format-assertion.json")
meta_no_validation = load("metaschema-no-validation.json")
meta_fmt_false = load("format-assertion-false.json")
meta_fmt_true = load("format-assertion-true.json")

vocab_schema = vocab_groups[0]["schema"]
vocab_invalid = next(t for t in vocab_groups[0]["tests"] if "invalid number" in t["description"])
vocab_valid = next(t for t in vocab_groups[0]["tests"] if "valid number" in t["description"])
fmt_false_schema = fmt_groups[0]["schema"]
fmt_true_schema = fmt_groups[1]["schema"]
fmt_valid = next(t for t in fmt_groups[0]["tests"] if t["description"].endswith("valid string"))
fmt_invalid = next(t for t in fmt_groups[0]["tests"] if t["description"].endswith("invalid string"))

def wrap(schema, param_id):
    return {"type": "object", "properties": {"value": {"$id": param_id, **schema}}, "required": ["value"]}

shared_params = {"type": "object", "properties": {"value": {"$ref": "https://leader.test/kind"}}, "required": ["value"]}
docs_a = {"https://leader.test/kind": {"type": "string"}}
docs_b = {"https://leader.test/kind": {"type": "number"}}

tools = {
    "probe_vocabulary": {
        "parameters": wrap(vocab_schema, "https://leader.test/vocabulary-resource"),
        "schemaDocuments": {meta_no_validation["$id"]: meta_no_validation},
        "calls": [{"value": vocab_invalid["data"]}],
        "expected": {"valid": vocab_invalid["valid"], "executions": 1},
    },
    "probe_format_false": {
        "parameters": wrap(fmt_false_schema, "https://leader.test/format-false-resource"),
        "schemaDocuments": {meta_fmt_false["$id"]: meta_fmt_false},
        "calls": [{"value": fmt_invalid["data"]}],
        "expected": {"valid": fmt_invalid["valid"], "executions": 0},
    },
    "probe_format_true": {
        "parameters": wrap(fmt_true_schema, "https://leader.test/format-true-resource"),
        "schemaDocuments": {meta_fmt_true["$id"]: meta_fmt_true},
        "calls": [{"value": fmt_invalid["data"]}],
        "expected": {"valid": fmt_invalid["valid"], "executions": 0},
    },
    "probe_format_valid": {
        "parameters": wrap(fmt_false_schema, "https://leader.test/format-valid-resource"),
        "schemaDocuments": {meta_fmt_false["$id"]: meta_fmt_false},
        "calls": [{"value": fmt_valid["data"]}],
        "expected": {"valid": fmt_valid["valid"], "executions": 1},
    },
    "probe_coerce": {
        "parameters": {"type": "object", "properties": {"n": {"type": "number"}}, "required": ["n"]},
        "schemaDocuments": {"https://leader.test/unused": {"type": "number"}},
        "calls": [{"n": "42"}],
        "expected": {"valid": True, "executions": 1, "coercedN": 42},
    },
    "probe_unresolved": {
        "parameters": {"type": "object", "properties": {"value": {"$ref": "https://leader.test/missing"}}, "required": ["value"]},
        "schemaDocuments": {"https://leader.test/present": {"type": "string"}},
        "calls": [{"value": "x"}],
        "expected": {"valid": False, "executions": 0, "errorContains": "unresolved reference"},
    },
    "probe_legacy": {
        "parameters": {"type": "object", "properties": {"value": {"type": "string"}}, "required": ["value"]},
        "calls": [{"value": "ok"}],
        "expected": {"valid": True, "executions": 1},
    },
    "probe_legacy_invalid": {
        "parameters": {"type": "object", "properties": {"value": {"type": "string"}}, "required": ["value"]},
        "calls": [{"value": {"not": "string"}}],
        "expected": {"valid": False, "executions": 0},
    },
    "probe_docs_a_valid": {
        "parameters": shared_params, "schemaDocuments": docs_a,
        "calls": [{"value": "text"}], "expected": {"valid": True, "executions": 1},
    },
    "probe_docs_b_valid": {
        "parameters": shared_params, "schemaDocuments": docs_b,
        "calls": [{"value": 5}], "expected": {"valid": True, "executions": 1},
    },
    "probe_docs_a_invalid": {
        "parameters": shared_params, "schemaDocuments": docs_a,
        "calls": [{"value": {"not": "string"}}], "expected": {"valid": False, "executions": 0},
    },
    "probe_docs_b_invalid": {
        "parameters": shared_params, "schemaDocuments": docs_b,
        "calls": [{"value": "text"}], "expected": {"valid": False, "executions": 0},
    },
}

case = T / "root/registry-green"
for name in ["agent", "home", "cwd"]:
    (case / name).mkdir(parents=True, exist_ok=True)
state_path = case / "execution-state.json"
context_path = case / "provider-context-1.json"
for p in [state_path, context_path]:
    if p.exists():
        p.unlink()

faux_url = (engine / "node_modules/@earendil-works/pi-ai/dist/providers/faux.js").as_uri()
responses = []
for name, spec in tools.items():
    for call_args in spec["calls"]:
        responses.append(("tool", name, call_args))
responses.append(("final", None, None))

fixture = case / "probe-green.mjs"
tool_defs = []
for name, spec in tools.items():
    entry = {
        "name": name,
        "label": name,
        "description": "Owned local schemaDocuments probe: " + name,
        "parameters": spec["parameters"],
    }
    if "schemaDocuments" in spec:
        entry["schemaDocuments"] = spec["schemaDocuments"]
    tool_defs.append(entry)

fixture_src = "import fs from 'node:fs';\n"
fixture_src += "import {fauxProvider,fauxAssistantMessage,fauxToolCall} from " + json.dumps(faux_url) + ";\n"
fixture_src += "export default function(pi){\n"
fixture_src += " const faux=fauxProvider({tokenSize:{min:256,max:256}}), model=faux.getModel();\n"
fixture_src += " const counts={}; const params={}; let firstContext=null;\n"
fixture_src += " const defs=" + json.dumps(tool_defs) + ";\n"
fixture_src += " for (const d of defs){ pi.registerTool({...d, execute: async(_id,p)=>{ counts[d.name]=(counts[d.name]||0)+1; params[d.name]=p; return {content:[{type:'text',text:'EXECUTED-'+d.name}],details:{}}; }}); }\n"
fixture_src += " const seq=" + json.dumps(responses) + ";\n"
fixture_src += " faux.setResponses(seq.map(([kind,name,args])=> kind==='tool' ? fauxAssistantMessage([fauxToolCall(name, args, {id:'call-'+name+'-'+Math.random().toString(16).slice(2,8)})],{stopReason:'toolUse'}) : fauxAssistantMessage('GREEN-PROBE-DONE')));\n"
fixture_src += " pi.registerProvider('leader-local',{api:model.api,baseUrl:model.baseUrl,apiKey:'probe-local-only',models:[model],streamSimple:(_model,context,options)=>{ if(firstContext===null){ firstContext=context; try{ fs.writeFileSync(" + json.dumps(str(context_path)) + ", JSON.stringify(context)); }catch(e){} } return faux.provider.streamSimple(model,context,options); }});\n"
fixture_src += " pi.on('agent_end',()=>fs.writeFileSync(" + json.dumps(str(state_path)) + ",JSON.stringify({counts,params,calls:faux.state.callCount})));\n"
fixture_src += "}\n"
fixture.write_text(fixture_src, encoding="utf-8")

env = {k: v for k, v in os.environ.items()
       if not any(t in k.upper() for t in ["API_KEY", "TOKEN", "SECRET", "CREDENTIAL", "PROXY"])
       and not k.startswith(("PI_", "PIPOCKET_"))}
env.update(PI_CODING_AGENT_DIR=str(case / "agent"), HOME=str(case / "home"), USERPROFILE=str(case / "home"),
           PI_OFFLINE="1", PI_SKIP_VERSION_CHECK="1")

argv = ["D:/Programs/nodejs/node.exe", str(cli), "--mode", "rpc", "--offline", "--no-session", "--no-extensions",
        "--no-skills", "--no-prompt-templates", "--no-themes", "--no-mcp", "--no-approve",
        "-e", str(fixture), "--provider", "leader-local", "--model", "faux-1"]
p = subprocess.Popen(argv, cwd=case / "cwd", env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True, encoding="utf-8")
lines = []
try:
    p.stdin.write(json.dumps({"id": "green", "type": "prompt", "message": "Run the local schemaDocuments probes."}) + "\n")
    p.stdin.flush()
    while True:
        line = p.stdout.readline()
        if not line:
            break
        lines.append(json.loads(line))
        if lines[-1].get("type") == "agent_end":
            break
    p.stdin.close()
    p.wait(timeout=60)
    stderr = p.stderr.read()
finally:
    if p.poll() is None:
        p.kill()
        p.wait()

(DELIVERY / "checks/REGISTRY-GREEN.stdout.jsonl").write_text("\n".join(json.dumps(l) for l in lines) + "\n", encoding="utf-8")
(DELIVERY / "checks/REGISTRY-GREEN.stderr").write_text(stderr, encoding="utf-8")
state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {"missing": True}
ends = {}
for l in lines:
    if l.get("type") == "tool_execution_end":
        ends.setdefault(l["toolName"], []).append(l)
results = []
failures = []
for name, spec in tools.items():
    exp = spec["expected"]
    got = state.get("counts", {}).get(name, 0)
    tool_ends = ends.get(name, [])
    ok = got == exp["executions"]
    detail = {"tool": name, "expectedExecutions": exp["executions"], "actualExecutions": got,
              "expectedValid": exp["valid"], "toolEndCount": len(tool_ends),
              "isError": [e.get("isError") for e in tool_ends]}
    if not ok:
        failures.append(name + ": executions " + str(got) + " != " + str(exp["executions"]))
    if exp["valid"]:
        if got != 1 or len(tool_ends) != 1 or tool_ends[0].get("isError"):
            failures.append(name + ": expected one successful execution")
    else:
        if got != 0 or len(tool_ends) != 1 or tool_ends[0].get("isError") is not True:
            failures.append(name + ": expected one rejected call and zero executions")
        text = json.dumps(tool_ends[0]) if tool_ends else ""
        if "errorContains" in exp and exp["errorContains"] not in text:
            failures.append(name + ": missing error text " + exp["errorContains"])
    if "coercedN" in exp:
        n = state.get("params", {}).get(name, {}).get("n")
        detail["coercedN"] = n
        if n != exp["coercedN"] or not isinstance(n, int):
            failures.append(name + ": coercion failed, n=" + repr(n))
    results.append(detail)

# In-process provider transcript: record whether local metadata is present (expected: present, it is local-only).
# The serialized provider HTTP request is checked separately by probe_modules.mjs providerRequest stub.
ctx_text = context_path.read_text(encoding="utf-8") if context_path.exists() else ""
transcriptTokens = []
for token in ["schemaDocuments", "metaschema-no-validation", "format-assertion-false", "format-assertion-true", "https://leader.test/kind", "https://leader.test/present", "https://leader.test/unused"]:
    if token in ctx_text:
        transcriptTokens.append(token)

record = {
    "argv": argv,
    "cliPath": str(cli),
    "cliSha256": sha(cli.read_bytes()),
    "fixturePath": str(fixture),
    "fixtureSha256": sha(fixture.read_bytes()),
    "fixtureDataSha256": {p.name: sha(p.read_bytes()) for p in sorted(fixdir.glob("*.json"))},
    "exit": p.returncode,
    "observed": state,
    "perTool": results,
    "providerContextCaptured": bool(ctx_text),
    "providerContextBytes": len(ctx_text),
    "providerTranscriptTokens": transcriptTokens,
    "providerTranscriptNote": "Custom extension providers receive the in-process transcript, whose toolsAdded entries carry the local schemaDocuments field. Built-in provider request builders project only name/description/parameters; the serialized HTTP request is verified by probe_modules.mjs providerRequest stub.",
    "failures": failures,
    "stderrEmpty": stderr.strip() == "",
    "pass": not failures and p.returncode == 0 and stderr.strip() == "",
}
(DELIVERY / "checks/REGISTRY-GREEN.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"pass": record["pass"], "failures": failures, "calls": state.get("calls"), "counts": state.get("counts"), "transcriptTokens": transcriptTokens, "exit": p.returncode, "stderr": stderr[:500]}))