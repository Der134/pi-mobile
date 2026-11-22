
import fs from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { createHash } from "node:crypto";

const ROOT = "D:/PiAndroidTemp/workspaces/DS4-R2-20261106-1105";
const APK = join(ROOT, "pristine/pi-apk");
const DELIVERY = "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2";
const FIX = join(DELIVERY, "checks/fixtures/schema-registry");
const OUT = join(DELIVERY, "checks");
const CASE = join(ROOT, "probes/sdk-red");
for (const d of ["agent", "cwd", "home"]) fs.mkdirSync(join(CASE, d), { recursive: true });
const sha = (b) => createHash("sha256").update(b).digest("hex");

const bundle = await import(pathToFileURL(join(APK, "dist/bundle/index.js")).href);
const fauxMod = await import(pathToFileURL(join(APK, "node_modules/@earendil-works/pi-ai/dist/providers/faux.js")).href);
const { createAgentSession, SessionManager, SettingsManager, DefaultResourceLoader, ModelRuntime } = bundle;
const { fauxProvider, fauxAssistantMessage, fauxToolCall } = fauxMod;
const load = (n) => JSON.parse(fs.readFileSync(join(FIX, n), "utf8"));
const groups = load("vocabulary.json");
const meta = load("metaschema-no-validation.json");
const schema = groups[0].schema;
const sample = groups[0].tests.find((t) => t.description.includes("invalid number"));
const parameters = { type: "object", properties: { value: { $id: "https://r2.test/vocab-resource", ...schema } }, required: ["value"] };

const faux = fauxProvider({ tokenSize: { min: 256, max: 256 } });
const baseModel = faux.getModel();
const model = { ...baseModel, provider: "sdk-local", id: "faux-sdk-1", name: "faux sdk model" };
const mr = await ModelRuntime.create({ authPath: join(CASE, "agent/auth.json"), modelsPath: join(CASE, "agent/models.json") });
let captured = null;
mr.registerProvider("sdk-local", { api: model.api, baseUrl: model.baseUrl, apiKey: "probe-local-only", models: [model],
  streamSimple: (_m, context, options) => { if (captured === null) captured = context; return faux.provider.streamSimple(baseModel, context, options); } });
const settingsManager = SettingsManager.create(join(CASE, "cwd"), join(CASE, "agent"));
const sessionManager = SessionManager.inMemory();
const resourceLoader = new DefaultResourceLoader({ cwd: join(CASE, "cwd"), agentDir: join(CASE, "agent"), settingsManager });
await resourceLoader.reload();

let executions = 0;
const registryDocs = { [meta.$id]: { title: "R2-RED-DOC-ONLY-MARKER", ...meta } };
const tool = { name: "orig_vocab", label: "orig_vocab", description: "R2 sdk red probe", parameters,
  schemaDocuments: registryDocs,
  execute: async () => { executions++; return { content: [{ type: "text", text: "SHOULD-NOT-EXECUTE" }] }; } };
faux.setResponses([
  fauxAssistantMessage([fauxToolCall("orig_vocab", { value: sample.data }, { id: "red-vocab" })], { stopReason: "toolUse" }),
  fauxAssistantMessage("R2-SDK-RED-DONE"),
]);
const { session } = await createAgentSession({ cwd: join(CASE, "cwd"), agentDir: join(CASE, "agent"), model, modelRuntime: mr,
  sessionManager, settingsManager, resourceLoader, customTools: [tool], tools: ["orig_vocab"] });
const events = [];
session.subscribe((e) => events.push(e));
const before = session.state.tools.map((t) => ({ name: t.name, hasDocs: t.schemaDocuments !== undefined, docsIdentity: t.schemaDocuments === tool.schemaDocuments }));
await session.prompt("Run the R2 sdk red probe.");
await new Promise((r) => setTimeout(r, 100));
const toolEnds = events.filter((e) => e.type === "tool_execution_end").map((e) => ({ toolName: e.toolName, isError: e.isError ?? e.result?.isError, text: JSON.stringify(e.result?.content ?? "").slice(0, 400) }));
const messages = session.messages.map((m) => ({ role: m.role, text: Array.isArray(m.content) ? m.content.map((c) => (c.type === "text" ? c.text : c.type)).join("|") : String(m.content) }));
const ctxJson = JSON.stringify(captured ?? null);
const decls = (captured && captured.messages ? captured.messages : []).flatMap((m) => m.toolsAdded ?? []);
const assertions = {
  unpatchedBundleDropsSchemaDocuments: before.length === 1 && before[0].hasDocs === false && before[0].docsIdentity === false,
  unpatchedToolExecutedZero: executions === 0,
  unpatchedToolCallRejected: toolEnds.length === 1 && toolEnds[0].isError === true,
  rejectionIsNoRegistryMechanism: JSON.stringify(toolEnds).includes("expected >= 10") || JSON.stringify(toolEnds).includes("unresolved reference"),
  redBundleIdentity: sha(fs.readFileSync(join(APK, "dist/bundle/cli.js"))) === "e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774",
  unpatchedWrapperHash: sha(fs.readFileSync(join(APK, "dist/core/tools/tool-definition-wrapper.js"))) === "02fe785c52294d14216605d40d5592ac2accd1a3125891523e2a6c87feb5810c",
  providerDeclarationsStrippedEvenOnRed: decls.length === 1 && JSON.stringify(Object.keys(decls[0]).sort()) === JSON.stringify(["description", "name", "parameters"]),
  noLocalMetadataInProviderContext: !ctxJson.includes("schemaDocuments") && !ctxJson.includes("R2-RED-DOC-ONLY-MARKER") && !JSON.stringify(captured ?? null).includes("R2-RED-DOC-ONLY-MARKER"),
};
const result = { classification: "FACT", generatedAt: new Date().toISOString(),
  scope: "Real SDK entry createAgentSession({customTools}) on the UNPATCHED asset16 bundle from a pristine pi.tgz extraction: registry metadata is dropped by the projections and case 3 is rejected with unresolved reference; executions 0.",
  entry: { pristineEngine: APK, cliLauncherSha256: sha(fs.readFileSync(join(APK, "dist/bundle/cli.js"))),
           wrapperSha256: sha(fs.readFileSync(join(APK, "dist/core/tools/tool-definition-wrapper.js"))),
           validationSha256: sha(fs.readFileSync(join(APK, "node_modules/@earendil-works/pi-ai/dist/utils/validation.js"))) },
  originalCaseId: 3, originalExpectedValid: true,
  before, executions, toolEnds, messages,
  providerDeclarations: decls.map((d) => ({ name: d.name, keys: Object.keys(d).sort() })),
  assertions };
result.failures = Object.entries(assertions).filter(([, v]) => v !== true).map(([k]) => k);
result.pass = result.failures.length === 0;
fs.writeFileSync(join(OUT, "SDK-CUSTOMTOOLS-RED.json"), JSON.stringify(result, null, 2));
console.log(JSON.stringify({ pass: result.pass, failures: result.failures, before, executions, toolEnds, assertions }));
session.dispose();
if (!result.pass) process.exit(1);
