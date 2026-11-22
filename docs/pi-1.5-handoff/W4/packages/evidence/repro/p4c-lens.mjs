import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const script = [
  { toolCall: { name: "read_symbol", arguments: { symbol: "alpha", path: "sample.ts" } } },
  { toolCall: { name: "read_enclosing", arguments: { path: "sample.ts", line: 2 } } },
  { toolCall: { name: "module_report", arguments: { path: "sample.ts" } } },
  { toolCall: { name: "ast_grep_replace", arguments: { lang: "typescript", paths: ["sample.ts"], pattern: "alpha($$$ARGS)", replacement: "alpha2($$$ARGS)", dryRun: true } } },
  { toolCall: { name: "lsp_navigation", arguments: { action: "definition", path: "sample.ts", line: 1, character: 10 } } },
  { toolCall: { name: "lens_diagnostic_mark", arguments: { id: "w4-missing", disposition: "defer" } } },
  { text: "lens3 done." },
];
const s = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1500);
await s.request({ type: "get_available_models" }, 20000);
await s.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
await s.request({ type: "prompt", message: "Try the remaining lens tools." }, 20000);
await s.sleep(20000);
await s.waitFor((o) => o.type === "agent_settled", 30000);
await s.finish(path.join(root, "logs", "p4c-lens-raw.json"));
const raw = JSON.parse(fs.readFileSync(path.join(root, "logs", "p4c-lens-raw.json"), "utf8"));
const tr = raw.transcript.filter((e) => e.obj?.type === "tool_execution_end").map((e) => ({
  toolName: e.obj.toolName, isError: e.obj.isError,
  content: (e.obj.result?.content ?? []).map((c) => c.text ?? "[" + c.type + "]").join("\n").slice(0, 900),
}));
fs.writeFileSync(path.join(root, "logs", "p4c-lens-summary.json"), JSON.stringify({ toolResults: tr }, null, 1));
console.log(JSON.stringify(tr.map(r => ({ t: r.toolName, e: r.isError, head: r.content.slice(0, 160) }))));
