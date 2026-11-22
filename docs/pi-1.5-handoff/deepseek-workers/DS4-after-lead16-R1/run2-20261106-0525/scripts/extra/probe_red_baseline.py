
from pathlib import Path
import hashlib, json, os, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
PROJECT = Path(r"F:\workspace\pi-mobile")
NODE = "D:/Programs/nodejs/node.exe"
ESBUILD = "F:/Pi/node_modules/esbuild"
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
ops_path = ROOT / "ops.jsonl"
def log_op(phase, argv, cwd, exit_code, logs=None, note=None):
    with open(ops_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "phase": phase, "argv": argv, "cwd": str(cwd),
                            "envTemp": os.environ.get("TEMP"), "exit": exit_code,
                            "logs": logs or [], "note": note}, ensure_ascii=False) + "\n")

engine = ROOT / "root/runtime/pi-apk"
cli = engine / "dist/bundle/cli.js"
fixtures = ROOT / "checks/fixtures/schema-registry"
checks = DELIVERY / "checks"

# ---------- 1) RED on shipped unpatched bundle ----------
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
argv = [NODE, str(cli), "--mode", "rpc", "--offline", "--no-session", "--no-extensions", "--no-skills",
        "--no-prompt-templates", "--no-themes", "--no-mcp", "--no-approve", "-e", str(fixture),
        "--provider", "leader-local", "--model", "faux-1", "--tools", "probe_registry"]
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

(checks / "REGISTRY-RED.stdout.jsonl").write_text("\n".join(json.dumps(l) for l in lines) + "\n", encoding="utf-8")
(checks / "REGISTRY-RED.stderr").write_text(stderr, encoding="utf-8")
state = json.loads(result.read_text(encoding="utf-8")) if result.exists() else {"missing": True}
ends = [l for l in lines if l.get("type") == "tool_execution_end"]
assistant_end = [l for l in lines if l.get("type") == "assistant_message_end"]
record = {
    "argv": argv, "cliPath": str(cli), "cliSha256": sha(cli.read_bytes()),
    "fixturePath": str(fixture), "fixtureSha256": sha(fixture.read_bytes()),
    "originalCaseId": 3, "originalExpectedValid": True,
    "originalAdaptation": "Original suite schema/data nested under object.value; carried as proposed per-tool schemaDocuments metadata (not experimental third validator arg)",
    "exit": p.returncode, "observedExecutionCount": state, "toolExecutionEnds": ends,
    "assistantMessageEndCount": len(assistant_end), "stderrEmpty": stderr.strip() == "",
    "featurePassed": False, "redReproduced": True,
    "scope": "Actual shipped dist/bundle/cli.js from asset16, extension registration, tool wrapper and actual bundled validator. Proposed schemaDocuments does not reach compile; no product patch applied; no paid provider or device action.",
}
assert state == {"executions": 0, "calls": 2}, state
assert p.returncode == 0, p.returncode
assert len(ends) == 1 and ends[0].get("isError") is True, ends
assert "expected >= 10" in json.dumps(ends[0]), ends
(checks / "REGISTRY-RED.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
log_op("red-bundle-probe", ["python", "scripts/probe_red2.py#red"], str(ROOT), 0,
       [{"path": "checks/REGISTRY-RED.json", "sha256": sh(checks / "REGISTRY-RED.json")},
        {"path": "checks/REGISTRY-RED.stdout.jsonl", "sha256": sh(checks / "REGISTRY-RED.stdout.jsonl")}],
       "Shipped unpatched bundle e79626f2...: executions 0, faux 2, isError true, 'expected >= 10'; original case 3 schema/data preserved.")
print(json.dumps({"red": "PASS", "executions": state["executions"], "fauxCalls": state["calls"],
                  "isError": ends[0]["isError"], "cliSha256": record["cliSha256"]}, ensure_ascii=False))

# ---------- 2) BASELINE rebuild with official script ----------
before = json.loads((checks / "baseline-files.json").read_text(encoding="utf-8"))["bundleBefore"]
build_dir = ROOT / "tools/build-baseline"
build_argv = [NODE, str(build_dir / "build-current-runtime-bundle.mjs"), str(engine), ESBUILD]
r = subprocess.run(build_argv, cwd=build_dir, capture_output=True, text=True, encoding="utf-8", timeout=300)
(checks / "logs/build-baseline.stdout.txt").write_text(r.stdout, encoding="utf-8")
(checks / "logs/build-baseline.stderr.txt").write_text(r.stderr, encoding="utf-8")
assert r.returncode == 0, (r.returncode, r.stderr[-2000:])
meta_path = build_dir / "BUILD-METAFILES.json"
assert meta_path.is_file(), meta_path
metafiles = json.loads(meta_path.read_text(encoding="utf-8"))
inputs = sorted({name for m in metafiles for name in m["inputs"]})
after = {p.relative_to(engine / "dist/bundle").as_posix(): sh(p) for p in sorted((engine / "dist/bundle").rglob("*")) if p.is_file()}
diffs = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
schema_inputs = sorted(n for n in inputs if "/pi-schema/" in n.replace("\\", "/"))
assert not diffs, diffs[:20]
assert len(after) == 82, len(after)
assert sha((engine / "dist/bundle/cli.js").read_bytes()) == "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774"
baseline_record = {
    "argv": build_argv, "cwd": str(build_dir), "exit": r.returncode,
    "files": len(after), "unchanged": len(after) - len(diffs), "diffs": diffs,
    "metafile": str(meta_path), "metafileSha256": sh(meta_path), "metafileInputs": len(inputs),
    "schemaInputCount": len(schema_inputs), "schemaInputs": schema_inputs,
    "cliSha256": sha((engine / "dist/bundle/cli.js").read_bytes()),
    "stdout": "checks/logs/build-baseline.stdout.txt", "stdoutSha256": sh(checks / "logs/build-baseline.stdout.txt"),
    "stderr": "checks/logs/build-baseline.stderr.txt", "stderrSha256": sh(checks / "logs/build-baseline.stderr.txt"),
    "scope": "Rebuild of asset16 runtime tree with BUNDLE-V2 official build-current-runtime-bundle.mjs; must be byte-identical to shipped bundle.",
}
(checks / "BASELINE-BUILD.json").write_text(json.dumps(baseline_record, indent=2), encoding="utf-8")
log_op("baseline-bundle-rebuild", build_argv, str(build_dir), r.returncode,
       [{"path": "checks/BASELINE-BUILD.json", "sha256": sh(checks / "BASELINE-BUILD.json")},
        {"path": "checks/logs/build-baseline.stdout.txt", "sha256": sh(checks / "logs/build-baseline.stdout.txt")}],
       f"Baseline rebuild byte-identical to asset16: {len(after)}/{len(after)} files, cli e79626f2..., metafile inputs {len(inputs)}, pi-schema inputs {len(schema_inputs)}.")
print(json.dumps({"baselineBuild": "PASS", "files": len(after), "unchanged": len(after) - len(diffs),
                  "metafileInputs": len(inputs), "schemaInputCount": len(schema_inputs),
                  "cliSha256": baseline_record["cliSha256"], "stdout": r.stdout.strip()}, ensure_ascii=False))
