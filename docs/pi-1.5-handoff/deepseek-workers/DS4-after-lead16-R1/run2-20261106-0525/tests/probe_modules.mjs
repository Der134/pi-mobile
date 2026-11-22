import fs from "node:fs";
import path from "node:path";

const T = "D:/PiAndroidTemp/workspaces/DS4-after-lead16-R1-20261106-0510";
const APK = path.join(T, "root/runtime/pi-apk");
const DELIVERY = "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525";
const mod = (p) => "file:///" + p.replaceAll("\\", "/");
const sha = async (p) => (await import("node:crypto")).createHash("sha256").update(fs.readFileSync(p)).digest("hex");

const { validateToolArguments } = await import(mod(path.join(APK, "node_modules/@earendil-works/pi-ai/dist/utils/validation.js")));
const { wrapToolDefinition, wrapToolDefinitions, createToolDefinitionFromAgentTool } =
  await import(mod(path.join(APK, "dist/core/tools/tool-definition-wrapper.js")));
const { normalizeContext } = await import(mod(path.join(APK, "node_modules/@earendil-works/pi-ai/dist/utils/transcript.js")));
const { streamSimple } = await import(mod(path.join(APK, "node_modules/@earendil-works/pi-ai/dist/api/openai-completions.js")));

const checks = [];
const check = (name, fn) => { try { fn(); checks.push({ name, pass: true }); } catch (e) { checks.push({ name, pass: false, error: String(e && e.message || e) }); } };
const assert = (cond, msg) => { if (!cond) throw new Error(msg); };
const eq = (a, b, msg) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(msg + ": " + JSON.stringify(a) + " != " + JSON.stringify(b)); };

// ---------- A. cache isolation for the explicit-registry branch ----------
const sharedParams = { type: "object", properties: { value: { $ref: "https://leader.test/kind" } }, required: ["value"] };
const docsString = { "https://leader.test/kind": { type: "string" } };
const docsNumber = { "https://leader.test/kind": { type: "number" } };
const docsStringSnapshot = JSON.stringify(docsString);
const docsNumberSnapshot = JSON.stringify(docsNumber);
const paramsIdentity = sharedParams;
const paramsSnapshot = JSON.stringify(sharedParams);
const toolA = { name: "tool_a", parameters: sharedParams, schemaDocuments: docsString };
const toolB = { name: "tool_b", parameters: sharedParams, schemaDocuments: docsNumber };
const call = (tool, value) => ({ type: "toolCall", id: "id", name: tool.name, arguments: { value } });

const results = { sequence: [] };
const run = (label, tool, value, expectOk) => {
  let ok = true, error = null, out = null;
  try { out = validateToolArguments(tool, call(tool, value)); } catch (e) { ok = false; error = e.message; }
  results.sequence.push({ label, tool: tool.name, value, ok, error });
  if (ok !== expectOk) throw new Error(label + ": expected ok=" + expectOk + " got " + ok + (error ? " (" + error.split("\n")[0] + ")" : ""));
  return out;
};
check("cache isolation: interleaved registries do not cross-validate", () => {
  run("A string valid", toolA, "text", true);
  run("B number valid", toolB, 5, true);
  run("A number invalid", toolA, { x: 1 }, false);
  run("B string invalid", toolB, "text", false);
  run("A string valid again", toolA, "other", true);
  run("B number valid again", toolB, 6, true);
});
check("cache isolation: registry update is observed without parameter change", () => {
  const toolC = { name: "tool_c", parameters: sharedParams, schemaDocuments: docsString };
  run("C string valid", toolC, "text", true);
  toolC.schemaDocuments = docsNumber;
  run("C after registry update number valid", toolC, 7, true);
  run("C after registry update string invalid", toolC, { x: 1 }, false);
});
check("explicit branch does not mutate parameters or documents", () => {
  eq(JSON.parse(JSON.stringify(sharedParams)), JSON.parse(paramsSnapshot), "parameters changed");
  assert(toolA.parameters === paramsIdentity, "parameters identity changed");
  eq(JSON.parse(JSON.stringify(docsString)), JSON.parse(docsStringSnapshot), "docsString changed");
  eq(JSON.parse(JSON.stringify(docsNumber)), JSON.parse(docsNumberSnapshot), "docsNumber changed");
});
check("legacy path (no schemaDocuments) keeps unresolved-ref rejection", () => {
  const legacy = { name: "legacy_a", parameters: sharedParams };
  run("legacy unresolved ref rejects", legacy, "text", false);
  const plain = { name: "legacy_b", parameters: { type: "object", properties: { value: { type: "string" } }, required: ["value"] } };
  const out = run("legacy plain valid", plain, "ok", true);
  eq(out, { value: "ok" }, "legacy validation result changed");
});
check("legacy and explicit tools can share one parameters object", () => {
  const shared = { type: "object", properties: { n: { type: "number" } }, required: ["n"] };
  const explicit = { name: "explicit", parameters: shared, schemaDocuments: { "https://leader.test/x": { type: "string" } } };
  const legacy = { name: "legacy", parameters: shared };
  const okOut = validateToolArguments(explicit, { type: "toolCall", id: "1", name: "explicit", arguments: { n: "42" } });
  eq(okOut, { n: 42 }, "explicit coercion failed");
  const legacyOut = validateToolArguments(legacy, { type: "toolCall", id: "2", name: "legacy", arguments: { n: "43" } });
  eq(legacyOut, { n: 43 }, "legacy coercion failed");
});

// ---------- B. both explicit projections preserve schemaDocuments ----------
check("wrapToolDefinition preserves schemaDocuments identity", () => {
  const execute = async () => ({ content: [], details: undefined });
  const definition = { name: "d", label: "d", description: "d", parameters: { type: "object" }, schemaDocuments: docsString, outputSchema: undefined, prepareArguments: undefined, executionMode: undefined, execute };
  const wrapped = wrapToolDefinition(definition);
  assert(wrapped.schemaDocuments === docsString, "wrapToolDefinition dropped or cloned schemaDocuments");
  const wrappedMany = wrapToolDefinitions([definition]);
  assert(wrappedMany[0].schemaDocuments === docsString, "wrapToolDefinitions dropped schemaDocuments");
  const back = createToolDefinitionFromAgentTool(wrapped);
  assert(back.schemaDocuments === docsString, "createToolDefinitionFromAgentTool dropped schemaDocuments");
  const wrappedAgain = wrapToolDefinition(back);
  assert(wrappedAgain.schemaDocuments === docsString, "round trip dropped schemaDocuments");
  const bare = { name: "b", label: "b", description: "b", parameters: { type: "object" }, execute };
  assert(wrapToolDefinition(bare).schemaDocuments === undefined, "schemaDocuments invented when absent");
  assert(createToolDefinitionFromAgentTool({ ...bare, execute: async () => ({ content: [], details: undefined }) }).schemaDocuments === undefined, "schemaDocuments invented on reverse projection");
});

// ---------- C. provider request serialization excludes schemaDocuments ----------
let requestCapture = null;
const fakeFetch = async (url, init) => {
  requestCapture = { url: String(url), method: init?.method, body: String(init?.body ?? ""), headers: init?.headers ?? null };
  const sse = [
    'data: {"id":"chatcmpl-probe","object":"chat.completion.chunk","created":0,"model":"probe-1","choices":[{"index":0,"delta":{"content":"ok"},"finish_reason":null}]}',
    'data: {"id":"chatcmpl-probe","object":"chat.completion.chunk","created":0,"model":"probe-1","choices":[{"index":0,"delta":{},"finish_reason":"stop"}],"usage":{"prompt_tokens":1,"completion_tokens":1,"total_tokens":2}}',
    "data: [DONE]",
  ].join("\n\n") + "\n\n";
  return new Response(sse, { status: 200, headers: { "content-type": "text/event-stream" } });
};
const model = {
  provider: "probe", id: "probe-1", name: "probe-1", api: "openai-completions",
  baseUrl: "http://127.0.0.1:9/v1", contextWindow: 4096, maxTokens: 1024,
  input: ["text"], reasoning: false,
  cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
};
const toolWithDocs = {
  name: "probe_request_tool", description: "provider request probe",
  parameters: { type: "object", properties: { value: { $ref: "https://leader.test/kind" } }, required: ["value"] },
  schemaDocuments: { "https://leader.test/kind": { title: "LOCAL-DOC-ONLY-MARKER", type: "string" } },
};
let providerError = null;
try {
  const ctx = normalizeContext({ systemPrompt: "probe", tools: [toolWithDocs], messages: [{ role: "user", content: "hi", timestamp: Date.now() }] });
  const stream = streamSimple(model, ctx, { apiKey: "probe-fake", fetch: fakeFetch });
  await stream.result();
} catch (e) { providerError = String(e && e.message || e); }

let requestRecord = null;
check("provider request body excludes schemaDocuments and local documents", () => {
  assert(requestCapture !== null, "provider fetch was not called" + (providerError ? " (" + providerError + ")" : ""));
  assert(requestCapture.body.length > 0, "empty request body");
  const body = JSON.parse(requestCapture.body);
  const text = JSON.stringify(body);
  for (const token of ["schemaDocuments", "LOCAL-DOC-ONLY-MARKER"]) assert(!text.includes(token), "leak: " + token);
  assert(Array.isArray(body.tools) && body.tools.length === 1, "expected one tool in request");
  const sent = body.tools[0];
  eq(sent.function.name, "probe_request_tool", "tool name changed");
  eq(sent.function.parameters, JSON.parse(JSON.stringify(toolWithDocs.parameters)), "tool parameters changed in request");
  const keys = Object.keys(sent.function).sort();
  eq(keys, ["description", "name", "parameters"], "unexpected function keys: " + keys.join(","));
  requestRecord = { url: requestCapture.url, method: requestCapture.method, functionKeys: keys, toolsBytes: JSON.stringify(sent).length };
});

const payload = {
  classification: "FACT",
  generatedAt: new Date().toISOString(),
  modules: {
    validation: { path: path.join(APK, "node_modules/@earendil-works/pi-ai/dist/utils/validation.js"), sha256: await sha(path.join(APK, "node_modules/@earendil-works/pi-ai/dist/utils/validation.js")) },
    wrapper: { path: path.join(APK, "dist/core/tools/tool-definition-wrapper.js"), sha256: await sha(path.join(APK, "dist/core/tools/tool-definition-wrapper.js")) },
    openaiProvider: { path: path.join(APK, "node_modules/@earendil-works/pi-ai/dist/api/openai-completions.js"), sha256: await sha(path.join(APK, "node_modules/@earendil-works/pi-ai/dist/api/openai-completions.js")) },
  },
  checks,
  sequence: results.sequence,
  providerRequest: requestRecord,
  providerError,
  pass: checks.every((c) => c.pass),
};
fs.writeFileSync(path.join(DELIVERY, "checks/MODULE-CHECKS.json"), JSON.stringify(payload, null, 2));
console.log(JSON.stringify({ pass: payload.pass, failed: checks.filter(c=>!c.pass), providerRequest: requestRecord, providerError }));