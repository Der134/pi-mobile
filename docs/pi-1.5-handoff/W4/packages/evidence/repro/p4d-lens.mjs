import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
fs.writeFileSync(path.join(root, "cwd", "sample2.ts"), "export function alpha(x: number) {\n  return x + 1;\n}\nconst y = alpha(1);\n");
const script = [
  { toolCall: { name: "pi_lens_activate_tools", arguments: { tools: ["ast_grep_replace", "lsp_navigation", "lens_diagnostic_mark"] } } },
  { toolCall: { name: "ast_grep_replace", arguments: { lang: "typescript", paths: ["sample2.ts"], pattern: "alpha($$$ARGS)", replacement: "alphaRenamed($$$ARGS)" } } },
  { toolCall: { name: "lsp_navigation", arguments: { action: "definition", path: "sample2.ts", line: 1, character: 9 } } },
  { toolCall: { name: "lens_diagnostic_mark", arguments: { id: "w4-missing", disposition: "defer" } } },
  { text: "lens4 done." },
];
const s = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1500);
await s.request({ type: "get_available_models" }, 20000);
await s.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
await s.request({ type: "prompt", message: "Activate and try replace/lsp/mark." }, 20000);
await s.sleep(16000);
await s.waitFor((o) => o.type === "agent_settled", 30000);
await s.finish(path.join(root, "logs", "p4d-lens-raw.json"));
const raw = JSON.parse(fs.readFileSync(path.join(root, "logs", "p4d-lens-raw.json"), "utf8"));
const tr = raw.transcript.filter((e) => e.obj?.type === "tool_execution_end").map((e) => ({
  toolName: e.obj.toolName, isError: e.obj.isError,
  content: (e.obj.result?.content ?? []).map((c) => c.text ?? "[" + c.type + "]").join("\n").slice(0, 700),
}));
const after = fs.readFileSync(path.join(root, "cwd", "sample2.ts"), "utf8");
fs.writeFileSync(path.join(root, "logs", "p4d-lens-summary.json"), JSON.stringify({ toolResults: tr, sampleAfter: after }, null, 1));
console.log(JSON.stringify({ tr: tr.map(r=>({t:r.toolName,e:r.isError,head:r.content.slice(0,120)})), sampleAfter: after }));
