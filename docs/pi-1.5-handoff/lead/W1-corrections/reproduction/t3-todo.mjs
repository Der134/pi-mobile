
import fs from "node:fs";
import path from "node:path";
import { runSession, finish } from "./rpc-lib.mjs";
const script = [
  { toolCall: { name: "todo", arguments: { action: "create", subject: "W1 probe task" } } },
  { text: "Todo created." },
];
const steps = [
  { name: "get_available_models", request: { type: "get_available_models" }, timeout: 20000 },
  { name: "set_model", request: { type: "set_model", provider: "w1faux", modelId: "w1-model" }, timeout: 20000 },
  { name: "prompt", request: { type: "prompt", message: "Please create a todo item for the probe." }, timeout: 30000 },
  { name: "settle", wait: 4000 },
  { name: "get_messages", request: { type: "get_messages" }, timeout: 20000 },
];
const s = runSession({ tag: "t3", steps, args: ["-e", path.join(process.env.W1_ROOT, "w1-faux.ts")],
  env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1500);
await s.run();
const r = await finish(s, path.join(process.env.W1_ROOT, "logs", "t3-todo.json"));
console.log(JSON.stringify(r));
