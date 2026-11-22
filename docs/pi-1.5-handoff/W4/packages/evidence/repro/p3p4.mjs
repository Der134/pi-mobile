import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const extract = (raw) => raw.transcript.filter((e) => e.obj?.type === "tool_execution_end").map((e) => ({
  toolName: e.obj.toolName, isError: e.obj.isError,
  content: (e.obj.result?.content ?? []).map((c) => c.text ?? "[" + c.type + "]").join("\n").slice(0, 1800),
  detailsKeys: Object.keys(e.obj.result?.details ?? {}),
  details: JSON.stringify(e.obj.result?.details ?? {}).slice(0, 900),
  durationMs: e.obj.durationMs,
}));

// ================= p3 rpiv-todo =================
const scriptT = [
  { toolCall: { name: "todo", arguments: { action: "create", subject: "W4 todo probe task" } } },
  { toolCall: { name: "todo", arguments: { action: "update", id: 1, status: "completed" } } },
  { toolCall: { name: "todo", arguments: { action: "list" } } },
  { text: "todo done." },
];
const t = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { W1_FAUX_SCRIPT: JSON.stringify(scriptT) } });
await t.sleep(1500);
await t.request({ type: "get_available_models" }, 20000);
await t.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const tPrompt = await t.request({ type: "prompt", message: "Create a todo, complete it, then list." }, 20000);
await t.sleep(5000);
const tSettle = await t.waitFor((o) => o.type === "agent_settled", 20000);
await t.finish(path.join(root, "logs", "p3-todo-raw.json"));
const rawT = JSON.parse(fs.readFileSync(path.join(root, "logs", "p3-todo-raw.json"), "utf8"));
const todoWidgetFrames = rawT.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && e.obj.method === "setWidget" && String(e.obj.widgetKey ?? "").includes("rpiv-todos")).map((e) => e.obj);
const todoEntries = rawT.transcript.filter((e) => e.dir === "out" && e.obj?.type === "entry_appended" && JSON.stringify(e.obj).includes("rpiv-todo-state")).map((e) => e.obj);

// /todos command (no model)
const c = beginSession({});
await c.sleep(1500);
const cPrompt = await c.request({ type: "prompt", message: "/todos" }, 20000);
const todosNotify = await c.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").toLowerCase().includes("todo"), 15000);
await c.sleep(1200);
await c.finish(path.join(root, "logs", "p3-todos-cmd-raw.json"));
const rawC = JSON.parse(fs.readFileSync(path.join(root, "logs", "p3-todos-cmd-raw.json"), "utf8"));

// ================= p4 pi-lens =================
fs.writeFileSync(path.join(root, "cwd", "sample.ts"),
  "export function alpha(x: number) {\n  return x + 1;\n}\n\nexport class Beta {\n  method(): string {\n    return \"b\";\n  }\n}\n\nconst r = alpha(2);\n");
const scriptL = [
  { toolCall: { name: "pi_lens_activate_tools", arguments: { tools: ["ast_grep_search", "ast_grep_outline", "project_report", "symbol_search", "lens_diagnostics", "effective_config", "read_symbol", "read_enclosing", "lsp_navigation", "lens_diagnostic_mark", "module_report", "ast_grep_replace"] } } },
  { toolCall: { name: "ast_grep_outline", arguments: { paths: ["sample.ts"], items: "structure", view: "signatures" } } },
  { toolCall: { name: "ast_grep_search", arguments: { pattern: "alpha($$$ARGS)", lang: "typescript", paths: ["sample.ts"] } } },
  { toolCall: { name: "lens_diagnostics", arguments: { paths: ["sample.ts"] } } },
  { toolCall: { name: "project_report", arguments: { view: "compact" } } },
  { toolCall: { name: "symbol_search", arguments: { query: "alpha", lang: "typescript" } } },
  { toolCall: { name: "effective_config", arguments: {} } },
  { text: "lens done." },
];
const l = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { W1_FAUX_SCRIPT: JSON.stringify(scriptL) } });
await l.sleep(1500);
await l.request({ type: "get_available_models" }, 20000);
await l.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const lPrompt = await l.request({ type: "prompt", message: "Activate lens and inspect sample.ts." }, 20000);
await l.sleep(18000);
const lSettle = await l.waitFor((o) => o.type === "agent_settled", 30000);
await l.finish(path.join(root, "logs", "p4-lens-raw.json"));
const rawL = JSON.parse(fs.readFileSync(path.join(root, "logs", "p4-lens-raw.json"), "utf8"));
const lensStatusFrames = rawL.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && e.obj.method === "setStatus" && String(e.obj.statusKey ?? "").includes("pi-lens")).map((e) => e.obj);

const out = {
  todo: {
    prompt: tPrompt?.data ?? tPrompt?.type, settle: tSettle?.type ?? null,
    toolResults: extract(rawT),
    widgetFrames: todoWidgetFrames,
    entryAppended: todoEntries,
    todosCommand: { prompt: cPrompt?.data ?? cPrompt?.type, notify: todosNotify?.message ?? null, frames: rawC.transcript.filter(x=>x.dir==="out"&&x.obj?.type==="extension_ui_request").map(x=>x.obj) },
  },
  lens: {
    prompt: lPrompt?.data ?? lPrompt?.type, settle: lSettle?.type ?? null,
    toolResults: extract(rawL),
    statusFrames: lensStatusFrames,
  },
};
fs.writeFileSync(path.join(root, "logs", "p3p4-summary.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ todo: { tr: out.todo.toolResults.map(r=>({t:r.toolName,e:r.isError,len:r.content.length})), widgets: out.todo.widgetFrames.length, entries: out.todo.entryAppended.length }, lens: { tr: out.lens.toolResults.map(r=>({t:r.toolName,e:r.isError,len:r.content.length})), status: out.lens.statusFrames.length }, todoCmd: out.todo.todosCommand.notify }));
