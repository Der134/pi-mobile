// P10 (DS4-after-lead16): schema nine-counterexample scope mapping + registry
// reachability through the REAL validation consumer (pi-ai validateToolArguments),
// plus a minimal-interface shim (TEMP only, not product) proving the gap.
import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
import { pathToFileURL } from "node:url";

const T = "C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds4-lead-review-20261106-w87iz23t";
const APK = path.join(T, "root", "runtime", "pi-apk");
const PG = path.join(APK, "node_modules", "@earendil-works", "pi-schema", "dist");
const AI = path.join(APK, "node_modules", "@earendil-works", "pi-ai", "dist", "utils", "validation.js");
const W = "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff";
const OUT = "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\lead\\ds4-after-lead16-review-2026-11-06\\checks";
const FIX = "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS4-after-lead16\\checks\\fixtures\\schema-registry";
const NINEFIX = path.join(W, "lead", "schema-nine-fix");
const sha = (p) => createHash("sha256").update(fs.readFileSync(p)).digest("hex");
const load = (p) => JSON.parse(fs.readFileSync(p, "utf8"));

const result = { classification: "FACT", generatedAt: new Date().toISOString() };

// ---------- 1) byte-level inheritance of the pi-schema package in asset16 ----------
const rtChanges = load(path.join(NINEFIX, "runtime-package-changes.json"));
const pkgRoot = path.join(APK, "node_modules", "@earendil-works", "pi-schema");
const actual = {};
(function walk(dir, rel) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    const r = rel ? rel + "/" + e.name : e.name;
    if (e.isDirectory()) walk(p, r); else actual[r] = sha(p);
  }
})(pkgRoot, "");
const after = rtChanges.after;
const compare = {};
for (const [rel, want] of Object.entries(after)) {
  compare[rel] = { expected: want, actual: actual[rel] ?? null, match: actual[rel] === want };
}
const mismatch = Object.entries(compare).filter(([, v]) => !v.match).map(([k]) => k);
result.assetInheritance = {
  assetVersion: load(path.join(APK, "pipocket-local-modifications.json")).assetVersion,
  piTgzSha256: "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
  piSchemaPackage: "node_modules/@earendil-works/pi-schema",
  filesCompared: Object.keys(compare).length,
  allMatch: mismatch.length === 0,
  mismatches: mismatch,
  changedRuntimePaths: rtChanges.changed,
  evidenceSource: "lead/schema-nine-fix/runtime-package-changes.json (after hashes) + this asset16 walk",
};

// ---------- 2) original nine mapping (preserved numbering/expected) ----------
const scope = load(path.join(W, "lead", "direct-closeout-2026-11-06", "FINAL16", "SCHEMA-SCOPE.json"));
const suite = load(path.join(NINEFIX, "runtime-suite.json"));
const watchedByName = new Map(suite.watched.map((w) => [w.name, w]));
result.mapping = scope.mapping.map((m) => {
  const watched = watchedByName.get(m.originalName) ?? null;
  return {
    originalId: m.originalId,
    originalName: m.originalName,
    originalExpectedUnchanged: m.originalExpected,
    packageEvidenceInherited: {
      suite: "lead/schema-nine-fix/runtime-suite.json (4213 cases, failures [], disagreements [])",
      watchedExpected: watched ? watched.expected : null,
      watchedActual: watched ? watched.actual : null,
      watchedMatchesExpected: watched ? watched.expected === watched.actual : null,
      inheritedByByteIdentity: mismatch.length === 0,
    },
    relatedAdaptedCliCase: m.relatedAdaptedCliCase,
    externalRegistryRequired: m.externalRegistryRequired,
    currentCliCoverage: m.currentCliCoverage,
  };
});
result.scopeBoundary = {
  packageSuite: "4213-case package-level suite on the pi-schema entry WITH an explicit {schemas} registry (schema-nine-fix runtime-suite.json)",
  actualCli11: "FINAL16 BUNDLE-V2/SCHEMA-MAIN-CLI.json 11 adapted CLI cases -- a different set, not the original nine",
  statement: "Do not claim the current 11/11 covers the original nine; original 1/2 format and 3 vocabulary need the external meta registry",
};

// ---------- 3) registry reachability through the real consumer ----------
const metaFiles = ["format-assertion-false.json", "format-assertion-true.json", "metaschema-no-validation.json"];
const registry = {};
for (const f of metaFiles) {
  const s = load(path.join(FIX, f));
  registry[s.$id] = s;
}
const fmtCases = load(path.join(FIX, "format-assertion.json"));
const vocabCases = load(path.join(FIX, "vocabulary.json"));
const fmtFalseSchema = fmtCases[0].schema, fmtTrueSchema = fmtCases[1].schema;
const vocabSchema = vocabCases[0].schema;
const fmtFalseInvalid = fmtCases[0].tests.find((t) => t.description.includes("invalid string"));
const fmtTrueInvalid = fmtCases[1].tests.find((t) => t.description.includes("invalid string"));
const vocabInvalidNumber = vocabCases[0].tests.find((t) => t.description.includes("invalid number"));

function toolFor(name, id, sub) {
  return { name, parameters: { type: "object", properties: { value: Object.assign({ $id: id }, sub) }, required: ["value"] } };
}
const cases = [
  { id: 1, label: "format-assertion: false: invalid string", tool: toolFor("probeFormatFalse", "https://ds4a16/format-false.json", fmtFalseSchema),
    arg: { value: fmtFalseInvalid.data }, expectedValid: fmtFalseInvalid.valid },
  { id: 2, label: "format-assertion: true: invalid string", tool: toolFor("probeFormatTrue", "https://ds4a16/format-true.json", fmtTrueSchema),
    arg: { value: fmtTrueInvalid.data }, expectedValid: fmtTrueInvalid.valid },
  { id: 3, label: "no validation: invalid number, but it still validates", tool: toolFor("probeVocabulary", "https://ds4a16/vocabulary.json", vocabSchema),
    arg: { value: vocabInvalidNumber.data }, expectedValid: vocabInvalidNumber.valid },
];

const { compile } = await import(pathToFileURL(path.join(PG, "index.js")).href);
const { formats } = await import(pathToFileURL(path.join(PG, "formats", "index.js")).href);
const packageLevel = [];
for (const c of cases) {
  const schema = c.tool.parameters.properties.value;
  const v = compile(schema, { schemas: registry, formats });
  const valid = v.check(c.arg.value);
  packageLevel.push({ id: c.id, label: c.label, expectedValid: c.expectedValid, actualValid: valid, match: valid === c.expectedValid });
}

const real = await import(pathToFileURL(AI).href);
const red = [];
for (const c of cases) {
  let valid = null, error = null;
  try { real.validateToolArguments(c.tool, { name: c.tool.name, arguments: c.arg }); valid = true; }
  catch (e) { valid = false; error = String(e && e.message ? e.message : e).slice(0, 500); }
  red.push({ id: c.id, label: c.label, expectedValid: c.expectedValid, actualValid: valid, match: valid === c.expectedValid, error });
}

let shimSrc = fs.readFileSync(AI, "utf8");
shimSrc = shimSrc.replace('import { compile } from "@earendil-works/pi-schema";',
  'import { compile } from ' + JSON.stringify(pathToFileURL(path.join(PG, "index.js")).href) + ';');
shimSrc = shimSrc.replace('import { formats } from "@earendil-works/pi-schema/formats";',
  'import { formats } from ' + JSON.stringify(pathToFileURL(path.join(PG, "formats", "index.js")).href) + ';');
const beforeGetter = 'function getValidator(schema) {\n    const cached = validatorCache.get(schema);';
const afterGetter = 'function getValidator(schema, options) {\n    if (options && options.schemas) {\n        return compile(schema, { formats, coerce: true, unresolvedRefs: "reject", schemas: options.schemas });\n    }\n    const cached = validatorCache.get(schema);';
if (!shimSrc.includes(beforeGetter)) throw new Error("getValidator anchor missing");
shimSrc = shimSrc.replace(beforeGetter, afterGetter);
shimSrc = shimSrc.replace('export function validateToolArguments(tool, toolCall) {', 'export function validateToolArguments(tool, toolCall, options) {');
shimSrc = shimSrc.replace('const result = getValidator(tool.parameters).parse(structuredClone(toolCall.arguments));',
  'const result = getValidator(tool.parameters, options).parse(structuredClone(toolCall.arguments));');
const shimPath = path.join(T, "schemaexp", "validation-shim.mjs");
fs.mkdirSync(path.dirname(shimPath), { recursive: true });
fs.writeFileSync(shimPath, shimSrc);
const shim = await import(pathToFileURL(shimPath).href);
const green = [];
for (const c of cases) {
  let valid = null, error = null;
  try { shim.validateToolArguments(c.tool, { name: c.tool.name, arguments: c.arg }, { schemas: registry }); valid = true; }
  catch (e) { valid = false; error = String(e && e.message ? e.message : e).slice(0, 500); }
  green.push({ id: c.id, label: c.label, expectedValid: c.expectedValid, actualValid: valid, match: valid === c.expectedValid, error });
}

// ---------- 4) consumer surface facts (source-inspected) ----------
const apkDist = path.join(APK, "dist");
const validationSource = fs.readFileSync(AI, "utf8").split("\n");
const findLine = (text) => { const i = validationSource.findIndex((l) => l.includes(text)); return i >= 0 ? i + 1 : null; };
const mcpTools = fs.readFileSync(path.join(apkDist, "extensions", "mcp", "tools.js"), "utf8").split("\n");
const agentLoop = fs.readFileSync(path.join(APK, "node_modules", "@earendil-works", "pi-agent-core", "dist", "agent-loop.js"), "utf8").split("\n");
const lineOf = (arr, text) => { const i = arr.findIndex((l) => l.includes(text)); return i >= 0 ? i + 1 : null; };
result.consumerSurface = {
  toolArgumentValidation: {
    compileCall: { file: "pi-ai/dist/utils/validation.js", line: findLine('const validator = compile(schema, { formats, coerce: true, unresolvedRefs: "reject" });'), optionsPassed: ["formats", "coerce", "unresolvedRefs"], schemasRegistryPassed: false },
    validateToolArguments: { file: "pi-ai/dist/utils/validation.js", line: findLine("export function validateToolArguments(tool, toolCall) {"), parameters: ["tool", "toolCall"] },
    agentLoopCallSite: { file: "pi-agent-core/dist/agent-loop.js", line: lineOf(agentLoop, "validateToolArguments(tool, preparedToolCall)"), parameters: "tool.parameters only" },
    validatorCache: { file: "pi-ai/dist/utils/validation.js", line: findLine("const validatorCache = new WeakMap();"), note: "per-schema-object cache; a registry-aware variant must key/bypass it" },
  },
  mcpDynamicTools: {
    conversion: { file: "runtime/pi-apk/dist/extensions/mcp/tools.js", line: lineOf(mcpTools, "parameters: toParameters(tool.inputSchema)"), inputSchemaToParameters: true, outputSchemaLine: lineOf(mcpTools, "outputSchema: createMcpResultSchema(tool.outputSchema)") },
    outputSchemaConsumer: "MCP tools.js createMcpResultSchema + codemode/tool-definition-wrapper pass-through (output shape only, no compile-time registry)",
    registryChannel: "none: MCP wire and pi-mcp/pi-agent-core have no schemas/meta-schema registration option",
  },
  schemasOptionUsage: "grep of pi-ai/pi-agent-core/pi-mcp dist for 'schemas:' -> 0 matches",
  otherCompileSites: ["dist/core/keybindings.js:243", "dist/core/model-config.js:96", "dist/modes/interactive/theme/theme-schema.js:63"],
  piSchemaCompileSupportsRegistry: { file: "pi-schema/dist/resolver.js", line: 28, readmeLine: 94 },
};

const redVocabularyMismatch = red.filter((r) => r.id === 3).every((r) => !r.match);
const formatOutcomeMatches = red.filter((r) => r.id < 3).every((r) => r.match);
const defaultDialect = {};
defaultDialect.packageWithoutFormats = compile({ format: "ipv4" }, {}).check("not-an-ipv4");
defaultDialect.packageWithFormats = compile({ format: "ipv4" }, { formats }).check("not-an-ipv4");
try {
  real.validateToolArguments({ name: "probeDefaultFormat", parameters: { type: "object", properties: { value: { format: "ipv4" } }, required: ["value"] } },
    { name: "probeDefaultFormat", arguments: { value: "not-an-ipv4" } });
  defaultDialect.consumerAcceptsInvalidDefaultFormat = true;
} catch (e) {
  defaultDialect.consumerAcceptsInvalidDefaultFormat = false;
  defaultDialect.consumerError = String(e && e.message ? e.message : e).split("\n")[0].slice(0, 200);
}
defaultDialect.note = "spec: format is annotation-only by default (official suite expects invalid format VALID); pi-ai always passes {formats} so it asserts formats for every tool schema -- this is why original format cases 1/2 outcomes coincide at consumer level without the registry";
const greenAllMatch = green.every((r) => r.match);
const packageAllMatch = packageLevel.every((r) => r.match);
result.conclusion = {
  packageLevelWithRegistry: { pass: packageAllMatch, detail: packageLevel },
  realConsumerWithoutRegistry: {
    formatCasesOutcomeMatchesViaUnconditionalFormats: formatOutcomeMatches,
    formatCasesMechanism: "pi-ai validation.js passes {formats} explicitly, so pi-schema asserts format everywhere; the custom metaschema is never read (registry absent). Outcome coincidence is not metaschema reachability.",
    vocabularyCaseRed: redVocabularyMismatch,
    detail: red,
    defaultDialectExperiment: defaultDialect,
  },
  consumerWithMinimalSchemasPassThroughShim: { green: greenAllMatch, detail: green, shimPath, shimSha256: sha(shimPath) },
  reachableThroughExistingInterface: false,
  registrySemanticsReachedInConsumer: false,
  reason: "pi-schema compile(schema,{schemas}) supports a document/meta registry, but the only real consumer (pi-ai validateToolArguments, called by pi-agent-core agent-loop and by dynamic MCP tools via tool.parameters) never passes one and has no parameter/field for it.",
  minimalPlan: {
    scope: "interface extension only; no product change in this round",
    optionRecommended: {
      name: "optional per-tool schemas registry",
      changes: [
        "pi-ai: ToolDefinition gains optional 'schemas' (Record<string, object>) next to 'parameters' (types + docs).",
        "pi-ai/dist/utils/validation.js: validateToolArguments(tool, toolCall) reads tool.schemas and passes { schemas: tool.schemas } to compile; bypass/extend the WeakMap cache when schemas is present.",
        "pi-agent-core agent-loop.js:498 requires no change (the tool object is passed through).",
        "extension tool registration API (pi-agent-core tool definition): accept and persist 'schemas' so extension authors can attach custom meta-schemas.",
      ],
      boundary: "MCP dynamic tools still cannot carry meta-schemas (MCP protocol has no channel); only extension-registered tools can reach the three original cases. MCP inputSchema $refs stay on the existing unresolvedRefs:'reject' behavior.",
      risk: "cache correctness when the same schema object is validated with different registries (bypass cache for registry-bearing tools or key by schema+registry identity).",
    },
    optionAlternative: {
      name: "module-level registration",
      changes: ["pi-ai utils/validation adds registerSchemaDocuments(map) merged into compile options; must invalidate the WeakMap on registration or forbid registration after first compile."],
      risk: "global mutable state; teardown/isolation across sessions.",
    },
  },
  unknowns: [
    "Consumer-level cases were run through the same function the agent loop uses, with a consumer-shaped wrapper schema; they are not a byte-identical replay of the suite file (suite fixtures not in handoff; public case files fetched and vendored).",
    "Original format cases 1/2 already yield the expected accept/reject outcome in the consumer because pi-ai passes formats unconditionally; this does not mean the custom metaschema registry is reachable.",
    "No dynamic MCP server round-trip was executed for these cases: MCP has no meta-schema channel, so the registry cannot arrive through that wire regardless.",
  ],
};
result.checks = {
  piSchemaInheritedByBytes: mismatch.length === 0,
  packageLevelThreeWithRegistry: packageAllMatch,
  consumerFormatOutcomeMatchesButNotViaRegistry: formatOutcomeMatches,
  consumerVocabularyRedWithoutRegistry: redVocabularyMismatch,
  shimGreenWithSchemas: greenAllMatch,
  defaultDialectFormatDeviationDocumented: defaultDialect.packageWithoutFormats === true && defaultDialect.consumerAcceptsInvalidDefaultFormat === false,
  mappingNineRowsPreserved: result.mapping.length === 9 && result.mapping.every((m, i) => m.originalId === i),
};
result.pass = Object.values(result.checks).every(Boolean);
fs.writeFileSync(path.join(OUT, "P10-schema-registry.json"), JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify({ pass: result.pass, checks: result.checks, red, green, pkg: packageLevel }, null, 1));
process.exit(result.pass ? 0 : 1);
