import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const extract = (raw) => raw.transcript.filter((e) => e.obj?.type === "tool_execution_end").map((e) => ({
  toolName: e.obj.toolName, isError: e.obj.isError,
  content: (e.obj.result?.content ?? []).map((c) => c.text ?? "[" + c.type + "]").join("\n").slice(0, 2000),
  details: JSON.stringify(e.obj.result?.details ?? {}).slice(0, 600),
}));
const script = [
  { toolCall: { name: "pi_lens_activate_tools", arguments: { tools: ["ast_grep_outline", "ast_grep_search"] } } },
  { toolCall: { name: "ast_grep_outline", arguments: { paths: ["sample.ts"], items: "structure", view: "signatures" } } },
  { toolCall: { name: "ast_grep_search", arguments: { lang: "typescript", paths: ["sample.ts"], pattern: "alpha($$$ARGS)" } } },
  { toolCall: { name: "lens_diagnostics", arguments: { paths: ["sample.ts"], mode: "full" } } },
  { toolCall: { name: "project_report", arguments: { view: "compact" } } },
  { toolCall: { name: "symbol_search", arguments: { query: "alpha", lang: "typescript" } } },
  { text: "lens2 done." },
];
const s = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1500);
await s.request({ type: "get_available_models" }, 20000);
await s.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const prompt = await s.request({ type: "prompt", message: "Activate the two AST tools and inspect sample.ts." }, 20000);
await s.sleep(20000);
const settle = await s.waitFor((o) => o.type === "agent_settled", 30000);
await s.finish(path.join(root, "logs", "p4b-lens-raw.json"));
const raw = JSON.parse(fs.readFileSync(path.join(root, "logs", "p4b-lens-raw.json"), "utf8"));
const widgets = raw.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && e.obj.method === "setWidget").map((e) => ({ widgetKey: e.obj.widgetKey, hasLines: Array.isArray(e.obj.widgetLines) }));
const methods = {};
for (const e of raw.transcript) if (e.dir === "out" && e.obj?.type === "extension_ui_request") methods[e.obj.method] = (methods[e.obj.method] ?? 0) + 1;
const out = { prompt: prompt?.data ?? prompt?.type, settle: settle?.type ?? null, toolResults: extract(raw), widgetFrames: widgets, methods };
fs.writeFileSync(path.join(root, "logs", "p4b-lens-summary.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ methods, widgets, tr: out.toolResults.map(r => ({ t: r.toolName, e: r.isError, len: r.content.length })) }));
