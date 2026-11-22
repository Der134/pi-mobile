import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const s = beginSession({ args: ["-e", path.join(root, "repro", "w4-probe-ui.ts")], env: { W4_PROBE_OUT: path.join(root, "logs", "p2c-probe.json") } });
await s.sleep(1800);
const turns = [];
// confirm
await s.request({ type: "prompt", message: "/w4-ui confirm" }, 15000);
const cf = await s.waitFor((o) => o.type === "extension_ui_request" && o.method === "confirm" && String(o.title ?? "").includes("W4 confirm title"), 15000);
if (cf) s.respond(cf.id, { confirmed: true });
await s.sleep(1200);
const n1 = await s.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").includes("W4 confirm result="), 8000);
turns.push({ kind: "confirm", frame: cf ? { method: cf.method, title: cf.title, message: cf.message } : null, result: n1?.message ?? null });
// input
await s.request({ type: "prompt", message: "/w4-ui input" }, 15000);
const inf = await s.waitFor((o) => o.type === "extension_ui_request" && o.method === "input" && String(o.title ?? "").includes("W4 input title"), 15000);
if (inf) s.respond(inf.id, { value: "w4 typed value" });
await s.sleep(1200);
const n2 = await s.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").includes("W4 input result="), 8000);
turns.push({ kind: "input", frame: inf ? { method: inf.method, title: inf.title, placeholder: inf.placeholder } : null, result: n2?.message ?? null });
// editor
await s.request({ type: "prompt", message: "/w4-ui editor" }, 15000);
const ef = await s.waitFor((o) => o.type === "extension_ui_request" && o.method === "editor" && String(o.title ?? "").includes("W4 editor title"), 15000);
if (ef) s.respond(ef.id, { value: "line1-edited\nline2-edited" });
await s.sleep(1200);
const n3 = await s.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").includes("W4 editor result="), 8000);
turns.push({ kind: "editor", frame: ef ? { method: ef.method, title: ef.title, prefill: ef.prefill } : null, result: n3?.message ?? null });
await s.finish(path.join(root, "logs", "p2c-dialogs-raw.json"));
fs.writeFileSync(path.join(root, "logs", "p2c-dialogs-summary.json"), JSON.stringify({ turns }, null, 1));
console.log(JSON.stringify(turns));
