
import fs from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { createHash } from "node:crypto";

const ROOT = "D:/PiAndroidTemp/workspaces/DS4-R2-20261106-1105";
const APK = join(ROOT, "root/runtime/pi-apk");
const DELIVERY = "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2";
const OUT = join(DELIVERY, "checks");
const CASE = join(ROOT, "probes/sdk-override");
for (const d of ["agent", "cwd", "home"]) fs.mkdirSync(join(CASE, d), { recursive: true });
const sha = (b) => createHash("sha256").update(b).digest("hex");

const bundle = await import(pathToFileURL(join(APK, "dist/bundle/index.js")).href);
const core = await import(pathToFileURL(join(APK, "node_modules/@earendil-works/pi-agent-core/dist/index.js")).href);
const fauxMod = await import(pathToFileURL(join(APK, "node_modules/@earendil-works/pi-ai/dist/providers/faux.js")).href);
const { AgentSession, SessionManager, SettingsManager, DefaultResourceLoader, ModelRuntime } = bundle;
const { Agent } = core;
const { fauxProvider, fauxAssistantMessage, fauxToolCall } = fauxMod;

const faux = fauxProvider({ tokenSize: { min: 256, max: 256 } });
const baseModel = faux.getModel();
const model = { ...baseModel, provider: "sdk-local", id: "faux-sdk-1", name: "faux sdk model" };
const mr = await ModelRuntime.create({ authPath: join(CASE, "agent/auth.json"), modelsPath: join(CASE, "agent/models.json") });
mr.registerProvider("sdk-local", { api: model.api, baseUrl: model.baseUrl, apiKey: "probe-local-only", models: [model],
  streamSimple: (_m, context, options) => faux.provider.streamSimple(baseModel, context, options) });
const settingsManager = SettingsManager.create(join(CASE, "cwd"), join(CASE, "agent"));
const sessionManager = SessionManager.inMemory();
const resourceLoader = new DefaultResourceLoader({ cwd: join(CASE, "cwd"), agentDir: join(CASE, "agent"), settingsManager });
await resourceLoader.reload();

const sharedParams = { type: "object", properties: { value: { $ref: "https://r2.test/override-kind" } }, required: ["value"] };
const docsString = { "https://r2.test/override-kind": { title: "R2-OVERRIDE-DOC-ONLY-MARKER", type: "string" } };
const docsNumber = { "https://r2.test/override-kind": { title: "R2-OVERRIDE-DOC-ONLY-MARKER", type: "number" } };
const executions = {};
function agentTool(name, docs) {
  return {
    name, label: name, description: "R2 AgentTool override " + name,
    parameters: sharedParams,
    schemaDocuments: docs,
    execute: async () => { executions[name] = (executions[name] || 0) + 1; return { content: [{ type: "text", text: "OVERRIDE-EXECUTED-" + name }], details: {} }; },
  };
}
const overrideOk = agentTool("override_ok", docsString);
const overrideBad = agentTool("override_bad", docsNumber);

let capturedContext = null;
const agent = new Agent({
  getApiKey: () => "faux-key",
  initialState: { model, systemPrompt: "", tools: [] },
  streamFn: (_model, context, options) => {
    if (capturedContext === null) capturedContext = context;
    return faux.provider.streamSimple(baseModel, context, options);
  },
});
faux.setResponses([
  fauxAssistantMessage([fauxToolCall("override_ok", { value: "text" }, { id: "ov-ok-1" })], { stopReason: "toolUse" }),
  fauxAssistantMessage([fauxToolCall("override_bad", { value: "text" }, { id: "ov-bad-1" })], { stopReason: "toolUse" }),
  fauxAssistantMessage([fauxToolCall("override_ok", { value: { x: 1 } }, { id: "ov-ok-2" })], { stopReason: "toolUse" }),
  fauxAssistantMessage([fauxToolCall("override_bad", { value: 5 }, { id: "ov-bad-2" })], { stopReason: "toolUse" }),
  fauxAssistantMessage("R2-SDK-OVERRIDE-DONE"),
]);
const session = new AgentSession({
  agent, sessionManager, settingsManager, cwd: join(CASE, "cwd"), modelRuntime: mr, resourceLoader,
  baseToolsOverride: { override_ok: overrideOk, override_bad: overrideBad },
});
const events = [];
session.subscribe((e) => events.push(e));
const before = session.state.tools.map((t) => ({ name: t.name, hasDocs: t.schemaDocuments !== undefined, paramsShared: t.parameters === sharedParams, docsIdentity: t.name === "override_ok" ? t.schemaDocuments === docsString : t.name === "override_bad" ? t.schemaDocuments === docsNumber : null }));
await session.prompt("Run the R2 override probes.");
await new Promise((r) => setTimeout(r, 100));

const toolEnds = events.filter((e) => e.type === "tool_execution_end").map((e) => ({ toolName: e.toolName, isError: e.isError ?? e.result?.isError, text: JSON.stringify(e.result?.content ?? e.result ?? "").slice(0, 200) }));
const messages = session.messages.map((m) => ({ role: m.role, text: Array.isArray(m.content) ? m.content.map((c) => (c.type === "text" ? c.text : c.type)).join("|") : String(m.content) }));
const ctxJson = JSON.stringify(capturedContext ?? null);
const decls = (capturedContext && capturedContext.messages ? capturedContext.messages : []).flatMap((m) => m.toolsAdded ?? []);
const assertions = {
  overrideToolsActive: JSON.stringify(session.getActiveToolNames().sort()) === JSON.stringify(["override_bad", "override_ok"]),
  schemasDocumentsCarriedThroughOverride: before.length === 2 && before.every((t) => t.hasDocs && t.paramsShared && t.docsIdentity),
  validOverrideExecutedOnce: (executions.override_ok || 0) === 1,
  invalidOverrideCallRejectedAndValidCallExecutedOnce: (executions.override_bad || 0) === 1,
  executionPattern: toolEnds.length === 4
    && toolEnds.filter((e) => e.toolName === "override_ok").map((e) => e.isError).join(",") === "false,true"
    && toolEnds.filter((e) => e.toolName === "override_bad").map((e) => e.isError).join(",") === "true,false",
  overrideResultsRendered: messages.filter((m) => m.role === "toolResult" && m.text.startsWith("OVERRIDE-EXECUTED-")).length === 2,
  providerDeclarationsAreStripped: decls.length >= 2 && decls.every((d) => JSON.stringify(Object.keys(d).sort()) === JSON.stringify(["description", "name", "parameters"])) && !JSON.stringify(decls).includes("R2-OVERRIDE-DOC-ONLY-MARKER"),
  noLocalMetadataInProviderContext: !ctxJson.includes("schemaDocuments") && !ctxJson.includes("R2-OVERRIDE-DOC-ONLY-MARKER"),
  originalsNotMutated: overrideOk.parameters === sharedParams && overrideBad.parameters === sharedParams && overrideOk.schemaDocuments === docsString && overrideBad.schemaDocuments === docsNumber,
};
const result = {
  classification: "FACT",
  generatedAt: new Date().toISOString(),
  scope: "Real bundle entry AgentSession with baseToolsOverride (AgentTool override path): AgentTool -> createToolDefinitionFromAgentTool (reverse projection) -> wrapRegisteredTools/wrapToolDefinition (forward projection) -> agent loop validator/executor. Agent/faux stream come from the same asset16 runtime modules.",
  entry: { bundleIndex: join(APK, "dist/bundle/index.js"), bundleIndexSha256: sha(fs.readFileSync(join(APK, "dist/bundle/index.js"))),
           agentCoreIndex: join(APK, "node_modules/@earendil-works/pi-agent-core/dist/index.js"),
           agentCoreSha256: sha(fs.readFileSync(join(APK, "node_modules/@earendil-works/pi-agent-core/dist/index.js"))) },
  executions,
  before,
  events: { types: events.map((e) => e.type), toolEnds },
  messages,
  providerDeclarations: decls.map((d) => ({ name: d.name, keys: Object.keys(d).sort() })),
  assertions,
};
result.failures = Object.entries(assertions).filter(([, v]) => v !== true).map(([k]) => k);
result.pass = result.failures.length === 0;
fs.writeFileSync(join(OUT, "SDK-AGENTTOOL-OVERRIDE.json"), JSON.stringify(result, null, 2));
console.log(JSON.stringify({ pass: result.pass, failures: result.failures, executions, before, toolEnds, providerDeclarations: result.providerDeclarations, assertions }));
session.dispose();
if (!result.pass) process.exit(1);
