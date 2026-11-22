
from pathlib import Path
import hashlib, io, json, os, shutil, subprocess, tarfile, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")

# 1) deliverable red harness (run against pristine pi-apk extracted from the fixed pi.tgz)
red_script = r'''
from pathlib import Path
import hashlib, json, os, subprocess, sys

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
engine = Path(os.environ.get("PROBE_ENGINE", str(ROOT / "root/runtime/pi-apk")))
cli = engine / "dist/bundle/cli.js"
fixtures = DELIVERY / "checks/fixtures/schema-registry"
sha = lambda b: hashlib.sha256(b).hexdigest()

groups = json.loads((fixtures / "vocabulary.json").read_text(encoding="utf-8"))
schema = groups[0]["schema"]
sample = next(t for t in groups[0]["tests"] if "invalid number" in t["description"])
meta = json.loads((fixtures / "metaschema-no-validation.json").read_text(encoding="utf-8"))
registry = {meta["$id"]: meta}
parameters = {"type": "object", "properties": {"value": {"$id": "https://leader.test/vocabulary-resource", **schema}}, "required": ["value"]}
arguments = {"value": sample["data"]}
case = ROOT / "root/registry-red"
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
    "}\n", encoding="utf-8")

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
        p.kill(); p.wait()
(DELIVERY / "checks/RED-TEST-RERUN.stdout.jsonl").write_text("\n".join(json.dumps(l) for l in lines) + "\n", encoding="utf-8")
state = json.loads(result.read_text(encoding="utf-8")) if result.exists() else {"missing": True}
ends = [l for l in lines if l.get("type") == "tool_execution_end"]
record = {"argv": argv, "cliPath": str(cli), "cliSha256": sha(cli.read_bytes()), "fixtureSha256": sha(fixture.read_bytes()),
          "originalCaseId": 3, "originalExpectedValid": True, "exit": p.returncode,
          "observedExecutionCount": state, "toolExecutionEnds": ends, "stderrEmpty": stderr.strip() == ""}
assert state == {"executions": 0, "calls": 2}, state
assert p.returncode == 0 and len(ends) == 1 and ends[0].get("isError") is True
assert "expected >= 10" in json.dumps(ends[0])
record["redReproduced"] = True
record["scope"] = "Pristine asset16 pi-apk extracted from fixed pi.tgz; harness re-runs the red case; requires an unpatched bundle."
(DELIVERY / "checks/RED-TEST-RERUN.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"redReproduced": True, "executions": state["executions"], "fauxCalls": state["calls"],
                  "isError": ends[0]["isError"], "cliSha256": record["cliSha256"]}))
'''
(ROOT / "scripts/probe_red.py").write_text(red_script, encoding="utf-8", newline="\n")
shutil.copyfile(ROOT / "scripts/probe_red.py", DELIVERY / "scripts/probe_red.py")

# extract pristine engine copy for the harness rerun
pristine = ROOT / "pristine"
if pristine.exists():
    shutil.rmtree(pristine)
pristine.mkdir()
raw = (ROOT / "src/app/assets/engine/pi.tgz").read_bytes()
with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
    tar.extractall(pristine, filter="data")
pengine = pristine / "pi-apk"
assert sh(pengine / "dist/bundle/cli.js") == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"
env2 = dict(os.environ, PROBE_ENGINE=str(pengine))
r = subprocess.run([r"F:/Programs/Python314/python.exe", str(ROOT / "scripts/probe_red.py")],
                   cwd=ROOT, env=env2, capture_output=True, text=True, encoding="utf-8", timeout=120)
print("red-rerun exit=", r.returncode)
print(r.stdout.strip()[:1500])
print(r.stderr.strip()[:1500])
assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
print("DONE")
