from pathlib import Path
import hashlib, json, os, shutil, subprocess

DELIVERY = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1")
T = Path(json.loads((DELIVERY / "TEMP.json").read_text(encoding="utf-8"))["root"])
engine = T / "root/runtime/pi-apk"
cli = engine / "dist/bundle/cli.js"
sha = lambda b: hashlib.sha256(b).hexdigest()

fixtures = DELIVERY / "checks/fixtures/schema-registry"
fixtures.mkdir(parents=True, exist_ok=True)
src_fix = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/checks/fixtures/schema-registry")
copied = {}
for name in ["vocabulary.json", "metaschema-no-validation.json", "format-assertion.json",
             "format-assertion-false.json", "format-assertion-true.json"]:
    data = (src_fix / name).read_bytes()
    (fixtures / name).write_bytes(data)
    copied[name] = {"sha256": sha(data), "bytes": len(data), "source": "deepseek-workers/DS4-after-lead16/checks/fixtures/schema-registry/" + name}

groups = json.loads((fixtures / "vocabulary.json").read_text(encoding="utf-8"))
schema = groups[0]["schema"]
sample = next(t for t in groups[0]["tests"] if "invalid number" in t["description"])
meta = json.loads((fixtures / "metaschema-no-validation.json").read_text(encoding="utf-8"))
registry = {meta["$id"]: meta}
parameters = {"type": "object", "properties": {"value": {"$id": "https://leader.test/vocabulary-resource", **schema}}, "required": ["value"]}
arguments = {"value": sample["data"]}

case = T / "root/registry-red"
for name in ["agent", "home", "cwd"]:
    (case / name).mkdir(parents=True, exist_ok=True)
result = case / "execution-count.json"
if result.exists():
    result.unlink()

faux_url = (engine / "node_modules/@earendil-works/pi-ai/dist/providers/faux.js").as_uri()
fixture = case / "probe-registry.mjs"
fixture.write_text(
    "import fs from 'node:fs';\n"
    "import {fauxProvider,fauxAssistantMessage,fauxToolCall} from " + json.dumps(faux_url) + ";\n"
    "export default function(pi){\n"
    " const faux=fauxProvider({tokenSize:{min:256,max:256}}), model=faux.getModel();\n"
    " let executions=0;\n"
    " faux.setResponses([fauxAssistantMessage([fauxToolCall('probe_registry', " + json.dumps(arguments) + ", {id:'registry-call'})],{stopReason:'toolUse'}),fauxAssistantMessage('REGISTRY-PROBE-DONE')]);\n"
    " pi.registerProvider('leader-local',{api:model.api,baseUrl:model.baseUrl,apiKey:'probe-local-only',models:[model],streamSimple:(_model,context,options)=>faux.provider.streamSimple(model,context,options)});\n"
    " pi.registerTool({name:'probe_registry',label:'registry probe',description:'Owned local registry boundary probe',parameters:" + json.dumps(parameters) + ", schemaDocuments:" + json.dumps(registry) + ",execute:async()=>{executions++;return {content:[{type:'text',text:'SHOULD-EXECUTE-WHEN-REGISTRY-REACHES-VALIDATOR'}]};}});\n"
    " pi.on('agent_end',()=>fs.writeFileSync(" + json.dumps(str(result)) + ",JSON.stringify({executions,calls:faux.state.callCount})));\n"
    "}\n",
    encoding="utf-8",
)

env = {k: v for k, v in os.environ.items()
       if not any(t in k.upper() for t in ["API_KEY", "TOKEN", "SECRET", "CREDENTIAL", "PROXY"])
       and not k.startswith(("PI_", "PIPOCKET_"))}
env.update(PI_CODING_AGENT_DIR=str(case / "agent"), HOME=str(case / "home"), USERPROFILE=str(case / "home"),
           PI_OFFLINE="1", PI_SKIP_VERSION_CHECK="1")

argv = ["D:/Programs/nodejs/node.exe", str(cli), "--mode", "rpc", "--offline", "--no-session", "--no-extensions",
        "--no-skills", "--no-prompt-templates", "--no-themes", "--no-mcp", "--no-approve",
        "-e", str(fixture), "--provider", "leader-local", "--model", "faux-1", "--tools", "probe_registry"]
p = subprocess.Popen(argv, cwd=case / "cwd", env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True, encoding="utf-8")
lines = []
try:
    p.stdin.write(json.dumps({"id": "registry", "type": "prompt", "message": "Run the local registry counterexample."}) + "\n")
    p.stdin.flush()
    while True:
        line = p.stdout.readline()
        if not line:
            break
        lines.append(json.loads(line))
        if lines[-1].get("type") == "agent_end":
            break
    p.stdin.close()
    p.wait(timeout=30)
    stderr = p.stderr.read()
finally:
    if p.poll() is None:
        p.kill()
        p.wait()

(DELIVERY / "checks/REGISTRY-RED.stdout.jsonl").write_text("\n".join(json.dumps(l) for l in lines) + "\n", encoding="utf-8")
(DELIVERY / "checks/REGISTRY-RED.stderr").write_text(stderr, encoding="utf-8")
state = json.loads(result.read_text(encoding="utf-8")) if result.exists() else {"missing": True}
ends = [l for l in lines if l.get("type") == "tool_execution_end"]
frame_assistant = [l for l in lines if l.get("type") == "assistant_message_end"]

record = {
    "argv": argv,
    "cliPath": str(cli),
    "cliSha256": sha(cli.read_bytes()),
    "fixturePath": str(fixture),
    "fixtureSha256": sha(fixture.read_bytes()),
    "fixtureInputs": copied,
    "originalCaseId": 3,
    "originalExpectedValid": sample["valid"],
    "originalAdaptation": "Original suite schema/data nested under object.value to match tool arguments; carried as proposed per-tool schemaDocuments metadata (not exprimental third validator arg)",
    "exit": p.returncode,
    "observedExecutionCount": state,
    "toolExecutionEnds": ends,
    "assistantMessageEndCount": len(frame_assistant),
    "stderrEmpty": stderr.strip() == "",
}
assert state == {"executions": 0, "calls": 2}, state
assert p.returncode == 0, p.returncode
assert len(ends) == 1 and ends[0]["isError"] is True, ends
assert "expected >= 10" in json.dumps(ends[0]), ends
record["featurePassed"] = False
record["redReproduced"] = True
record["scope"] = "Actual dist/bundle/cli.js from asset16, extension registration, tool wrapper and actual bundled validator. The proposed schemaDocuments field does not reach compile; no product patch applied yet; no paid provider or device action."
(DELIVERY / "checks/REGISTRY-RED.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"redReproduced": True, "executions": state["executions"], "toolError": ends[0]["isError"], "fauxCalls": state["calls"], "cliSha256": record["cliSha256"]}))
