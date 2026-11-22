
import fs from "node:fs";
import path from "node:path";
import { runSession, finish } from "./rpc-lib.mjs";
const script = [
  { toolCall: { name: "pi_lens_activate_tools", arguments: { tools: ["ast_grep_outline"] } } },
  { toolCall: { name: "ast_grep_outline", arguments: { paths: ["sample.ts"], items: "structure", view: "signatures" } } },
  { text: "Lens outline completed." },
];
const steps = [
  { name: "get_available_models", request: { type: "get_available_models" }, timeout: 15000 },
  { name: "set_model", request: { type: "set_model", provider: "w1faux", modelId: "w1-model" }, timeout: 15000 },
  { name: "prompt", request: { type: "prompt", message: "Activate and run the lens outline." }, timeout: 30000 },
  { name: "settle", wait: 12000 },
  { name: "get_messages", request: { type: "get_messages" }, timeout: 20000 },
];
const s = runSession({ tag: "t6", steps, args: ["-e", path.join(process.env.W1_ROOT, "w1-faux.ts")],
  env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1500);
await s.run();
const r = await finish(s, path.join(process.env.W1_ROOT, "logs", "t6-lens.json"));
console.log(JSON.stringify(r));
