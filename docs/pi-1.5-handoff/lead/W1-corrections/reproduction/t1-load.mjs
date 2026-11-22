
import fs from "node:fs";
import path from "node:path";
import { runSession, finish } from "./rpc-lib.mjs";
const steps = [
  { name: "get_state", request: { type: "get_state" } },
  { name: "get_commands", request: { type: "get_commands" } },
  { name: "wait-events", wait: 1500 },
  { name: "get_messages", request: { type: "get_messages" } },
];
const s = runSession({ tag: "t1", steps });
await s.sleep(1200);
await s.run();
const outDir = path.join(process.env.W1_ROOT, "logs");
const r = await finish(s, path.join(outDir, "t1-load.json"));
console.log(JSON.stringify(r));
