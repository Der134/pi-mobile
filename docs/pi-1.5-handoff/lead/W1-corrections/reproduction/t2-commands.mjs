
import fs from "node:fs";
import path from "node:path";
import { runSession, finish } from "./rpc-lib.mjs";
const cmds = ["/todos", "/lens-toggle", "/powerline"];
const steps = [];
for (const c of cmds) {
  steps.push({ name: "prompt "+c, request: { type: "prompt", message: c }, timeout: 25000 });
  steps.push({ name: "settle "+c, wait: 1500 });
}
const s = runSession({ tag: "t2", steps, args: ["-e", path.join(process.env.W1_ROOT, "w1-probe.ts")], env: { W1_PROBE_OUT: path.join(process.env.W1_ROOT, "logs", "t1-probe.json") } });
await s.sleep(1500);
await s.run();
const r = await finish(s, path.join(process.env.W1_ROOT, "logs", "t2-commands.json"));
console.log(JSON.stringify(r));
