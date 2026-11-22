from pathlib import Path
import concurrent.futures, hashlib, json, os, subprocess, tempfile

out = Path(__file__).resolve().parent
delivery = out.parent
meta = json.loads((out / "schema-cli-env.json").read_text(encoding="utf-8"))
engine, work = Path(meta["engine"]), Path(meta["root"])
source_path = Path(meta["sourceRuntimeCheck"])
source = source_path.read_text(encoding="utf-8")
base = Path(tempfile.mkdtemp(prefix="schema-main-cli-", dir=work))
agent, cwd = base / "agent", base / "cwd"
agent.mkdir(); cwd.mkdir()
fixture = base / "schema-extension.mjs"
cases_source = source.split("const cases=[", 1)[1].split("\n];", 1)[0]
faux_uri = (engine / "node_modules/@earendil-works/pi-ai/dist/providers/faux.js").as_uri()
fixture.write_text('''import fs from 'node:fs';
import {fauxProvider,fauxAssistantMessage,fauxToolCall} from ''' + json.dumps(faux_uri) + ''';
const D7='http://json-schema.org/draft-07/schema#',D19='https://json-schema.org/draft/2019-09/schema',D20='https://json-schema.org/draft/2020-12/schema';
const cases=[
''' + cases_source + '''
];
export default function(pi){
 const faux=fauxProvider({tokenSize:{min:128,max:128}});
 const model=faux.getModel();
 faux.setResponses([fauxAssistantMessage(cases.map((c,i)=>fauxToolCall('probe_schema_'+i,c.args,{id:'schema:'+i})),{stopReason:'toolUse'}),fauxAssistantMessage('BUNDLED-SCHEMA-DONE')]);
 pi.registerProvider('faux',{api:model.api,baseUrl:model.baseUrl,apiKey:'probe-local-only',models:[model],streamSimple:(_model,context,options)=>faux.provider.streamSimple(model,context,options)});
 for(const [i,c] of cases.entries())pi.registerTool({name:'probe_schema_'+i,label:c.name,description:c.name,parameters:c.schema,execute:async(_id,args)=>{fs.appendFileSync(process.env.PROBE_EXECUTIONS,JSON.stringify({i,args})+'\\n');return {content:[{type:'text',text:JSON.stringify(args)}],details:args};}});
 pi.on('agent_end',()=>{fs.writeFileSync(process.env.PROBE_FAUX_STATE,JSON.stringify({calls:faux.state.callCount,cases:cases.map((c,i)=>({i,name:c.name,valid:c.valid,expected:c.expected??c.args}))}));});
}
''', encoding="utf-8")
(delivery / "checks/schema-extension-fixture-rebuilt.mjs").write_bytes(fixture.read_bytes())
env = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ["TOKEN", "SECRET", "API_KEY", "CREDENTIAL"]) and not k.startswith("PI_")}
env.update({"PI_CODING_AGENT_DIR": str(agent), "PI_PACKAGE_DIR": str(engine), "PI_OFFLINE": "1", "PI_SKIP_VERSION_CHECK": "1", "HOME": str(base), "USERPROFILE": str(base), "XDG_CONFIG_HOME": str(base), "NODE_OPTIONS": "", "PROBE_TRACE": str(base / "trace.jsonl"), "PROBE_EXECUTIONS": str(base / "executions.jsonl"), "PROBE_FAUX_STATE": str(base / "faux-state.json")})
cli = engine / "dist/bundle/cli.js"
argv = ["D:/Programs/nodejs/node.exe", "--import", (out / "cli-hook.mjs").as_uri(), str(cli), "--mode", "rpc", "--no-extensions", "--no-skills", "--no-prompt-templates", "--no-themes", "--no-mcp", "--no-approve", "-e", str(fixture), "--provider", "faux", "--model", "faux-1", "--tools", ",".join("probe_schema_" + str(i) for i in range(11))]
p = subprocess.Popen(argv, env=env, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf8")
pool = concurrent.futures.ThreadPoolExecutor(max_workers=2)
lines = []
try:
    p.stdin.write(json.dumps({"id": "state", "type": "get_state"}) + "\n" + json.dumps({"id": "commands", "type": "get_commands"}) + "\n" + json.dumps({"id": "prompt", "type": "prompt", "message": "Run all controlled schema tool calls."}) + "\n"); p.stdin.flush()
    for _ in range(250):
        line = pool.submit(p.stdout.readline).result(timeout=60)
        if not line: break
        lines.append(json.loads(line))
        if any(x.get("type") == "agent_end" for x in lines): break
    p.stdin.close(); p.wait(timeout=20)
    stderr = p.stderr.read()
finally:
    if p.poll() is None: p.kill(); p.wait()
    pool.shutdown(wait=True)
(delivery / "checks/schema-main-cli-rebuilt.stdout.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
(delivery / "checks/schema-main-cli-rebuilt.stderr").write_text(stderr, encoding="utf-8")
state = json.loads(Path(env["PROBE_FAUX_STATE"]).read_text()) if Path(env["PROBE_FAUX_STATE"]).exists() else None
executions = [json.loads(x) for x in Path(env["PROBE_EXECUTIONS"]).read_text().splitlines()] if Path(env["PROBE_EXECUTIONS"]).exists() else []
ends = {x["toolName"]: x for x in lines if x.get("type") == "tool_execution_end"}
results = []
if state:
    for c in state["cases"]:
        end = ends.get("probe_schema_" + str(c["i"]))
        executed = [x for x in executions if x["i"] == c["i"]]
        passed = end is not None and end["isError"] is not c["valid"] and len(executed) == int(c["valid"]) and (not c["valid"] or executed[0]["args"] == c["expected"])
        results.append({**c, "toolEnd": end, "executions": executed, "passed": passed})
trace_file = Path(env["PROBE_TRACE"])
trace = [json.loads(x) for x in trace_file.read_text().splitlines()] if trace_file.exists() else []
responses = [x for x in lines if x.get("type") == "response"]
passed = p.returncode == 0 and state is not None and state["calls"] == 2 and len(results) == 11 and all(c["passed"] for c in results) and not any(x["event"] == "NETWORK-DENIED" for x in trace) and any(x.get("id") == "state" and x.get("success") for x in responses) and any(x.get("id") == "commands" and x.get("success") for x in responses)
report = {"argv": argv, "exit": p.returncode, "scope": "Rebuilt patched dist/bundle/cli.js JSONL RPC entry; same eleven fixed cases as BUNDLE-V2/SCHEMA-MAIN-CLI.json, local faux provider, network-denying hook; no real model/credentials/device", "engine": str(engine), "cliSha256": hashlib.sha256(cli.read_bytes()).hexdigest(), "fixtureSha256": hashlib.sha256(fixture.read_bytes()).hexdigest(), "sourceRuntimeCheckPath": str(source_path), "sourceRuntimeCheckSha256": hashlib.sha256(source.encode()).hexdigest(), "fauxState": state, "cases": results, "trace": trace, "responses": responses, "allPass": passed}
(delivery / "checks/SCHEMA-MAIN-CLI-rebuilt.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps({"allPass": passed, "exit": p.returncode, "cases": len(results), "fauxCalls": state and state["calls"], "rawFrames": len(lines), "stderr": stderr[:1200]}))
assert passed
