
import fs from "node:fs";
import path from "node:path";
import { runSession, finish } from "./rpc-lib.mjs";
const script = [
  { toolCall: { name: "ast_grep_outline", arguments: { paths: ["sample.ts"], items: "structure", view: "signatures" } } },
  { toolCall: { name: "subagent", arguments: { action: "guide", options: { topic: "overview" } } } },
  { text: "Both tool calls completed." },
];
const steps = [
  { name: "get_available_models", request: { type: "get_available_models" }, timeout: 15000 },
  { name: "set_model", request: { type: "set_model", provider: "w1faux", modelId: "w1-model" }, timeout: 15000 },
  { name: "prompt", request: { type: "prompt", message: "Run the outline and the guide." }, timeout: 30000 },
  { name: "settle", wait: 8000 },
  { name: "get_messages", request: { type: "get_messages" }, timeout: 20000 },
];
const s = runSession({ tag: "t5", steps, args: ["-e", path.join(process.env.W1_ROOT, "w1-faux.ts")],
  env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1500);
await s.run();
const r = await finish(s, path.join(process.env.W1_ROOT, "logs", "t5-tools.json"));
console.log(JSON.stringify(r));
