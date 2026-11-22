
import fs from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { createHash } from "node:crypto";

const ROOT = "D:/PiAndroidTemp/workspaces/DS4-R2-20261106-1105";
const APK = join(ROOT, "root/runtime/pi-apk");
const DELIVERY = "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2";
const FIX = join(DELIVERY, "checks/fixtures/schema-registry");
const OUT = join(DELIVERY, "checks");
const CASE = join(ROOT, "probes/sdk-customtools");
for (const d of ["agent", "cwd", "home"]) fs.mkdirSync(join(CASE, d), { recursive: true });
const sha = (b) => createHash("sha256").update(b).digest("hex");

const bundle = await import(pathToFileURL(join(APK, "dist/bundle/index.js")).href);
const fauxMod = await import(pathToFileURL(join(APK, "node_modules/@earendil-works/pi-ai/dist/providers/faux.js")).href);
const { createAgentSession, SessionManager, SettingsManager, DefaultResourceLoader, ModelRuntime } = bundle;
const { fauxProvider, fauxAssistantMessage, fauxToolCall } = fauxMod;

const load = (n) => JSON.parse(fs.readFileSync(join(FIX, n), "utf8"));
const vocabGroups = load("vocabulary.json");
const fmtGroups = load("format-assertion.json");
const metaNoValidation = load("metaschema-no-validation.json");
const metaFmtFalse = load("format-assertion-false.json");
const metaFmtTrue = load("format-assertion-true.json");
const vocabSchema = vocabGroups[0].schema;
const vocabInvalid = vocabGroups[0].tests.find((t) => t.description.includes("invalid number"));
const fmtFalseSchema = fmtGroups[0].schema;
const fmtTrueSchema = fmtGroups[1].schema;
const fmtFalseInvalid = fmtGroups[0].tests.find((t) => t.description.endsWith("invalid string"));
const fmtTrueInvalid = fmtGroups[1].tests.find((t) => t.description.endsWith("invalid string"));

const faux = fauxProvider({ tokenSize: { min: 256, max: 256 } });
const baseModel = faux.getModel();
const model = { ...baseModel, provider: "sdk-local", id: "faux-sdk-1", name: "faux sdk model" };
const mr = await ModelRuntime.create({ authPath: join(CASE, "agent/auth.json"), modelsPath: join(CASE, "agent/models.json") });
let capturedContext = null;
mr.registerProvider("sdk-local", {
  api: model.api, baseUrl: model.baseUrl, apiKey: "probe-local-only", models: [model],
  streamSimple: (_m, context, options) => {
    if (capturedContext === null) capturedContext = context;
    return faux.provider.streamSimple(baseModel, context, options);
  },
});
const settingsManager = SettingsManager.create(join(CASE, "cwd"), join(CASE, "agent"));
const sessionManager = SessionManager.inMemory();
const resourceLoader = new DefaultResourceLoader({ cwd: join(CASE, "cwd"), agentDir: join(CASE, "agent"), settingsManager });
await resourceLoader.reload();

function wrap(schema, id) { return { type: "object", properties: { value: { $id: id, ...schema } }, required: ["value"] }; }
const sharedParams = { type: "object", properties: { value: { $ref: "https://r2.test/kind" } }, required: ["value"] };
const sharedDocsString = { "https://r2.test/kind": { title: "R2-LOCAL-DOC-ONLY-MARKER", type: "string" } };
const sharedDocsNumber = { "https://r2.test/kind": { title: "R2-LOCAL-DOC-ONLY-MARKER", type: "number" } };
const updateParams = { type: "object", properties: { value: { $ref: "https://r2.test/update-kind" } }, required: ["value"] };
const updateDocs = { "https://r2.test/update-kind": { title: "R2-LOCAL-DOC-ONLY-MARKER", type: "string" } };

const executions = {};
const received = {};
function mkDef(name, parameters, docs, behavior) {
  const def = { name, label: name, description: "R2 SDK probe " + name, parameters, execute: async (_id, params) => {
    executions[name] = (executions[name] || 0) + 1;
    received[name] = received[name] || [];
    received[name].push({ n: executions[name], params, paramsType: params && typeof params.value, valueType: params && typeof params.value });
    if (behavior) behavior(def, params);
    return { content: [{ type: "text", text: "EXECUTED-" + name }], details: {} };
  } };
  if (docs !== undefined) def.schemaDocuments = docs;
  return def;
}
const toolOrigVocab = mkDef("orig_vocab", wrap(vocabSchema, "https://r2.test/vocab-resource"), { [metaNoValidation.$id]: metaNoValidation });
const toolOrigFmtFalse = mkDef("orig_fmt_false", wrap(fmtFalseSchema, "https://r2.test/fmt-false-resource"), { [metaFmtFalse.$id]: metaFmtFalse });
const toolOrigFmtTrue = mkDef("orig_fmt_true", wrap(fmtTrueSchema, "https://r2.test/fmt-true-resource"), { [metaFmtTrue.$id]: metaFmtTrue });
const toolCoerce = mkDef("coerce", { type: "object", properties: { n: { type: "number" } }, required: ["n"] }, { "https://r2.test/unused": { type: "number" } });
const toolUnresolved = mkDef("unresolved", { type: "object", properties: { value: { $ref: "https://r2.test/missing" } }, required: ["value"] }, { "https://r2.test/present": { type: "string" } });
const toolLegacyOk = mkDef("legacy_ok", { type: "object", properties: { value: { type: "string" } }, required: ["value"] }, undefined);
const toolLegacyBad = mkDef("legacy_bad", { type: "object", properties: { value: { type: "string" } }, required: ["value"] }, undefined);
const toolSharedA = mkDef("shared_a", sharedParams, sharedDocsString);
const toolSharedB = mkDef("shared_b", sharedParams, sharedDocsNumber);
const toolUpdate = mkDef("update_tool", updateParams, updateDocs, (def) => {
  if (executions.update_tool === 1) def.schemaDocuments["https://r2.test/update-kind"] = { type: "number" };
});

const tools = [toolOrigVocab, toolOrigFmtFalse, toolOrigFmtTrue, toolCoerce, toolUnresolved, toolLegacyOk, toolLegacyBad, toolSharedA, toolSharedB, toolUpdate];
const sequence = [
  ["orig_vocab", { value: vocabInvalid.data }],
  ["orig_fmt_false", { value: fmtFalseInvalid.data }],
  ["orig_fmt_true", { value: fmtTrueInvalid.data }],
  ["coerce", { n: "42" }],
  ["unresolved", { value: "x" }],
  ["legacy_ok", { value: "ok" }],
  ["legacy_bad", { value: { not: "string" } }],
  ["shared_a", { value: "text" }],
  ["shared_b", { value: 5 }],
  ["shared_a", { value: { x: 1 } }],
  ["shared_b", { value: "text" }],
  ["update_tool", { value: "text" }],
  ["update_tool", { value: "7" }],
  ["update_tool", { value: "text" }],
];
faux.setResponses([
  ...sequence.map(([name, args], i) => fauxAssistantMessage([fauxToolCall(name, args, { id: "r2-" + name + "-" + i })], { stopReason: "toolUse" })),
  fauxAssistantMessage("R2-SDK-CUSTOMTOOLS-DONE"),
]);

const { session, modelFallbackMessage } = await createAgentSession({
  cwd: join(CASE, "cwd"), agentDir: join(CASE, "agent"), model, modelRuntime: mr,
  sessionManager, settingsManager, resourceLoader, customTools: tools, tools: tools.map((t) => t.name),
});
const events = [];
session.subscribe((e) => events.push(e));
const beforeCreate = session.state.tools.map((t) => ({ name: t.name, hasDocs: t.schemaDocuments !== undefined, paramsShared: t.parameters === sharedParams, docsSame: t.schemaDocuments === (t.name === "shared_b" ? sharedDocsNumber : t.name === "shared_a" ? sharedDocsString : t.name === "update_tool" ? updateDocs : undefined) }));
await session.prompt("Run the R2 sdk local-metadata probes.");
await new Promise((r) => setTimeout(r, 100));

const ctxJson = JSON.stringify(capturedContext ?? null);
const ctxKeys = capturedContext ? Object.keys(capturedContext) : null;
const toolEnds = events.filter((e) => e.type === "tool_execution_end").map((e) => ({ toolName: e.toolName, toolCallId: e.toolCallId, isError: e.isError ?? e.result?.isError, text: JSON.stringify(e.result?.content ?? e.result ?? "").slice(0, 220) }));
const toolStarts = events.filter((e) => e.type === "tool_execution_start").map((e) => ({ toolName: e.toolName }));
const messages = session.messages.map((m) => ({ role: m.role, text: Array.isArray(m.content) ? m.content.map((c) => (c.type === "text" ? c.text : c.type)).join("|") : String(m.content) }));

const expectedExec = { orig_vocab: 1, orig_fmt_false: 0, orig_fmt_true: 0, coerce: 1, unresolved: 0, legacy_ok: 1, legacy_bad: 0, shared_a: 1, shared_b: 1, update_tool: 2 };
const perTool = Object.fromEntries(Object.entries(expectedExec).map(([name, exp]) => {
  const ends = toolEnds.filter((e) => e.toolName === name);
  const validCalls = sequence.filter(([n]) => n === name).length;
  const expectedValid = name === "update_tool" ? [false, false, false] : null;
  return [name, { expectedExecutions: exp, actualExecutions: executions[name] || 0, toolEndCount: ends.length, toolCallCountInSequence: validCalls, isError: ends.map((e) => e.isError) }];
}));
const coercer = received.coerce && received.coerce[0] ? received.coerce[0].params : null;
const updateSecond = received.update_tool && received.update_tool[1] ? received.update_tool[1].params : null;
const updateThird = received.update_tool && received.update_tool[2] ? received.update_tool[2].params : null;
const assertions = {
  activeToolNames: JSON.stringify(session.getActiveToolNames().sort()) === JSON.stringify(tools.map((t) => t.name).sort()),
  executionsExactlyExpected: Object.entries(expectedExec).every(([n, exp]) => (executions[n] || 0) === exp),
  allToolCallsHaveEnd: toolStarts.length === sequence.length && toolEnds.length === sequence.length,
  validToolCallsExecuted: sequence.length === 14 && toolEnds.length === sequence.length && sequence.every(([name], i) => {
    const end = toolEnds.find((e) => e.toolCallId === "r2-" + name + "-" + i);
    return end?.toolName === name && end.isError === [false, true, true, false, true, false, true, false, false, true, true, false, false, true][i];
  }),
  toolResultsShowExecutionForValid: messages.filter((m) => m.role === "toolResult").filter((m) => m.text.startsWith("EXECUTED-")).length === 7,
  coercion42Number: coercer !== null && coercer.n === 42 && typeof coercer.n === "number",
  unresolvedRejected: toolEnds.filter((e) => e.toolName === "unresolved")[0]?.isError === true,
  formatCasesRejected: toolEnds.filter((e) => e.toolName.startsWith("orig_fmt")).every((e) => e.isError === true),
  vocabularyCaseExecuted: toolEnds.filter((e) => e.toolName === "orig_vocab")[0]?.isError === false,
  legacyValidExecuted: toolEnds.filter((e) => e.toolName === "legacy_ok")[0]?.isError === false,
  legacyInvalidRejected: toolEnds.filter((e) => e.toolName === "legacy_bad")[0]?.isError === true,
  sharedParametersIdentityInRealGraph: beforeCreate.find((t) => t.name === "shared_a").paramsShared === true && beforeCreate.find((t) => t.name === "shared_b").paramsShared === true,
  sharedRegistryIdentityPreserved: beforeCreate.find((t) => t.name === "shared_a").docsSame === true && beforeCreate.find((t) => t.name === "shared_b").docsSame === true,
  interleavedNoCrossValidation: toolEnds.filter((e) => e.toolName === "shared_a")[1]?.isError === true && toolEnds.filter((e) => e.toolName === "shared_b")[1]?.isError === true,
  registryUpdateObservedWithoutParameterChange: updateSecond !== null && updateSecond.value === 7 && typeof updateSecond.value === "number",
  registryUpdateRejectsTextAfterMutation: toolEnds.filter((e) => e.toolName === "update_tool")[2]?.isError === true && updateThird === null,
  originalsNotMutated: JSON.stringify(sharedParams) === JSON.stringify({ type: "object", properties: { value: { $ref: "https://r2.test/kind" } }, required: ["value"] }) && toolSharedA.schemaDocuments === sharedDocsString && toolSharedB.schemaDocuments === sharedDocsNumber && toolUpdate.schemaDocuments === updateDocs,
  providerContextCaptured: capturedContext !== null,
  noSchemaDocumentsLeakInProviderContext: !ctxJson.includes("schemaDocuments") && !ctxJson.includes("R2-LOCAL-DOC-ONLY-MARKER"),
  providerDeclarationsAreStripped: (() => {
    const decls = (capturedContext && capturedContext.messages ? capturedContext.messages : []).flatMap((m) => m.toolsAdded ?? []);
    if (decls.length === 0) return false;
    const keysOk = decls.every((d) => JSON.stringify(Object.keys(d).sort()) === JSON.stringify(["description", "name", "parameters"]));
    return keysOk && !JSON.stringify(decls).includes("schemaDocuments") && !JSON.stringify(decls).includes("R2-LOCAL-DOC-ONLY-MARKER");
  })(),
};
const result = {
  classification: "FACT",
  generatedAt: new Date().toISOString(),
  scope: "Real SDK entry: dist/bundle/index.js createAgentSession({customTools}) with a real ModelRuntime and a locally registered faux provider; tool calls, validation and execution run through the actual R2 bundled runtime modules.",
  entry: { bundleIndex: join(APK, "dist/bundle/index.js"), bundleIndexSha256: sha(fs.readFileSync(join(APK, "dist/bundle/index.js"))), cliLauncherSha256: sha(fs.readFileSync(join(APK, "dist/bundle/cli.js"))) },
  modelFallbackMessage,
  sequence,
  executions,
  expectedExec,
  perTool,
  received,
  events: { types: events.map((e) => e.type), toolStarts, toolEnds },
  messages,
  providerContext: { keys: ctxKeys, bytes: ctxJson.length, tools: capturedContext && capturedContext.tools ? capturedContext.tools.map((t) => Object.keys(t).sort()) : null,
    declarations: (capturedContext && capturedContext.messages ? capturedContext.messages : []).flatMap((m) => m.toolsAdded ?? []).map((d) => ({ keys: Object.keys(d).sort(), name: d.name })),
    localMarkerPresent: ctxJson.includes("R2-LOCAL-DOC-ONLY-MARKER") },
  identitiesAfter: {
    shared_a: { paramsShared: false, docsShared: false },
    shared_b: { paramsShared: false, docsShared: false },
    update_tool: { docsSame: false },
  },
  assertions,
  failures: [],
};
// real identity re-check after prompt using session.state.tools
const afterTools = session.state.tools;
const byName = Object.fromEntries(afterTools.map((t) => [t.name, t]));
result.identitiesAfter.shared_a = { paramsShared: byName.shared_a?.parameters === sharedParams, docsShared: byName.shared_a?.schemaDocuments === sharedDocsString };
result.identitiesAfter.shared_b = { paramsShared: byName.shared_b?.parameters === sharedParams, docsShared: byName.shared_b?.schemaDocuments === sharedDocsNumber };
result.identitiesAfter.update_tool = { docsSame: byName.update_tool?.schemaDocuments === updateDocs, appliedDocType: updateDocs["https://r2.test/update-kind"].type };
result.assertions.realGraphIdentitiesSurviveRun = result.identitiesAfter.shared_a.paramsShared && result.identitiesAfter.shared_b.paramsShared && result.identitiesAfter.shared_a.docsShared && result.identitiesAfter.shared_b.docsShared && result.identitiesAfter.update_tool.docsSame;
result.failures = Object.entries(assertions).filter(([, v]) => v !== true).map(([k]) => k);
result.pass = result.failures.length === 0;
fs.writeFileSync(join(OUT, "SDK-CUSTOMTOOLS.json"), JSON.stringify(result, null, 2));
fs.writeFileSync(join(OUT, "SDK-CUSTOMTOOLS.messages.json"), JSON.stringify(messages, null, 2));
console.log(JSON.stringify({ pass: result.pass, failures: result.failures, executions, perTool, received, providerContext: result.providerContext, identitiesAfter: result.identitiesAfter, assertions }));
session.dispose();
if (!result.pass) process.exit(1);
