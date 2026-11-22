import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const script = [
  { toolCall: { name: "subagent", arguments: { agent: "scout", task: "Reply with exactly W4-CHILD-OK.", async: false } } },
  { text: "parent after foreground." },
];
const s = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { TMP: path.join(root, "tmp"), TEMP: path.join(root, "tmp"), W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1600);
await s.request({ type: "get_available_models" }, 20000);
await s.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const prompt = await s.request({ type: "prompt", message: "Run scout in foreground (async false)." }, 20000);
await s.sleep(20000);
const settle = await s.waitFor((o) => o.type === "agent_settled", 30000);
await s.finish(path.join(root, "logs", "p6c-subagent-fg2-raw.json"));
const raw = JSON.parse(fs.readFileSync(path.join(root, "logs", "p6c-subagent-fg2-raw.json"), "utf8"));
const tr = raw.transcript.filter((e) => e.obj?.type === "tool_execution_end").map((e) => ({
  toolName: e.obj.toolName, isError: e.obj.isError,
  content: (e.obj.result?.content ?? []).map((c) => c.text ?? "[" + c.type + "]").join("\n").slice(0, 2200),
  details: JSON.stringify(e.obj.result?.details ?? {}).slice(0, 1200),
}));
const out = { prompt: prompt?.data ?? prompt?.type, settle: settle?.type ?? null, toolResults: tr, notify: raw.transcript.filter(e=>e.dir==="out"&&e.obj?.method==="notify").map(e=>e.obj.message).slice(-10) };
fs.writeFileSync(path.join(root, "logs", "p6c-summary.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out));
