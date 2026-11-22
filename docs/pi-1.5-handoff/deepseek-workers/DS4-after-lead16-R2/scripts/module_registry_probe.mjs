
import fs from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { createHash } from "node:crypto";

const ROOT = "D:/PiAndroidTemp/workspaces/DS4-R2-20261106-1105";
const APK = join(ROOT, "root/runtime/pi-apk");
const OUT = "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2/checks";
fs.mkdirSync(OUT, { recursive: true });
const sha = (b) => createHash("sha256").update(b).digest("hex");

const oldDir = join(APK, ".ds4-r2-probe");
fs.mkdirSync(oldDir, { recursive: true });
const oldPath = join(oldDir, "validation-original.js");
fs.copyFileSync(join(ROOT, "originals/runtime/node_modules/@earendil-works/pi-ai/dist/utils/validation.js"), oldPath);
const NEW_PATH = join(APK, "node_modules/@earendil-works/pi-ai/dist/utils/validation.js");
const SHADOW_PATH = join(oldDir, "validation-old-cache.js");
const newSource = fs.readFileSync(NEW_PATH, "utf8");
const anchor = [
  "    if (schemaDocuments !== undefined) {",
  "        // An explicit registry can differ between tools that share one schema object, so this path must not cache.",
  "        return compile(schema, { formats, coerce: true, unresolvedRefs: \"reject\", schemas: schemaDocuments });",
  "    }",
  "    const cached = validatorCache.get(schema);",
].join("\n");
const shadowReplacement = [
  "    const cachedEarly = validatorCache.get(schema);",
  "    if (cachedEarly !== undefined) {",
  "        return cachedEarly;",
  "    }",
  "    if (schemaDocuments !== undefined) {",
  "        const explicit = compile(schema, { formats, coerce: true, unresolvedRefs: \"reject\", schemas: schemaDocuments });",
  "        validatorCache.set(schema, explicit);",
  "        return explicit;",
  "    }",
  "    const cached = validatorCache.get(schema);",
].join("\n");
if (!newSource.includes(anchor)) throw new Error("patched validation.js anchor missing; cannot build old-cache shadow implementation");
fs.writeFileSync(SHADOW_PATH, newSource.replace(anchor, shadowReplacement), "utf8");

const oldMod = await import(pathToFileURL(oldPath).href);
const shadowMod = await import(pathToFileURL(SHADOW_PATH).href);
const newMod = await import(pathToFileURL(NEW_PATH).href);
const impls = { original: oldMod.validateToolArguments, oldCacheShadow: shadowMod.validateToolArguments, patched: newMod.validateToolArguments };

const sharedParams = { type: "object", properties: { value: { $ref: "https://probe.test/kind" } }, required: ["value"] };
const makeDocs = (type) => ({ "https://probe.test/kind": { type } });
const docsString = makeDocs("string");
const docsNumber = makeDocs("number");
function call(impl, tool, args) {
  try {
    const value = impls[impl](tool, { name: tool.name, arguments: args });
    return { ok: true, value, valueType: typeof value?.value, error: null };
  } catch (e) {
    const text = String(e && e.message ? e.message : e);
    return { ok: false, value: null, valueType: null, error: text.split("\n").slice(0, 4).join(" | ").slice(0, 400), mechanism: text.includes("unresolved reference") ? "unresolved-reference" : (text.includes("expected") ? "schema-type" : "other") };
  }
}
const records = [];
function rec(label, impl, tool, args) {
  const out = call(impl, tool, args);
  records.push({ label, impl, tool: tool.name, args, ok: out.ok, valueType: out.valueType, error: out.error, mechanism: out.mechanism ?? null });
  return out;
}
const clone = (o) => JSON.parse(JSON.stringify(o));
const paramsBefore = clone(sharedParams);
const docsStringBefore = clone(docsString);
const docsNumberBefore = clone(docsNumber);

const toolOrigA = { name: "shared_a", parameters: sharedParams, schemaDocuments: docsString };
const toolOrigB = { name: "shared_b", parameters: sharedParams, schemaDocuments: docsNumber };
const origA = rec("original A text (registry provided)", "original", toolOrigA, { value: "text" });
const origB = rec("original B text (registry provided, must reject)", "original", toolOrigB, { value: "text" });
const originalRegistryUnreachableRed = origA.ok === false && origA.mechanism === "unresolved-reference" && origB.ok === false;

const toolA = { name: "shared_a", parameters: sharedParams, schemaDocuments: docsString };
const toolB = { name: "shared_b", parameters: sharedParams, schemaDocuments: docsNumber };
const shadowA1 = rec("shadow A text (docs string, compiles+caches by parameters)", "oldCacheShadow", toolA, { value: "text" });
const shadowB1 = rec("shadow B text (docs number, cache must NOT be reused -> expected reject)", "oldCacheShadow", toolB, { value: "text" });
const shadowA2 = rec("shadow A object (docs string, expected reject)", "oldCacheShadow", toolA, { value: { x: 1 } });
const shadowB2 = rec("shadow B number 5 (docs number)", "oldCacheShadow", toolB, { value: 5 });
const oldCacheSharedRed = shadowA1.ok === true && shadowB1.ok === true;
const patchedA1 = rec("patched A text (docs string)", "patched", toolA, { value: "text" });
const patchedB1 = rec("patched B text (docs number, must reject)", "patched", toolB, { value: "text" });
const patchedA2 = rec("patched A object (docs string, must reject)", "patched", toolA, { value: { x: 1 } });
const patchedB2 = rec("patched B number 5 (docs number)", "patched", toolB, { value: 5 });
const patchedSharedGreen = patchedA1.ok === true && patchedB1.ok === false && patchedA2.ok === false && patchedB2.ok === true && patchedB2.valueType === "number";

function updateScenario(impl) {
  const docs = makeDocs("string");
  const tool = { name: "update_tool", parameters: sharedParams, schemaDocuments: docs };
  const first = rec(impl + " update initial text (string registry)", impl, tool, { value: "text" });
  docs["https://probe.test/kind"] = { type: "number" };
  const textAfter = rec(impl + " update after mutation: text (must reject)", impl, tool, { value: "text" });
  const sevenAfter = rec(impl + " update after mutation: 7 (must accept number)", impl, tool, { value: 7 });
  return { first, textAfter, sevenAfter };
}
const shadowUpdate = updateScenario("oldCacheShadow");
const patchedUpdate = updateScenario("patched");
const oldCacheUpdateRed = shadowUpdate.textAfter.ok === true;
const patchedUpdateGreen = patchedUpdate.first.ok === true && patchedUpdate.textAfter.ok === false && patchedUpdate.sevenAfter.ok === true && patchedUpdate.sevenAfter.valueType === "number";

const toolReplA = { name: "repl", parameters: sharedParams, schemaDocuments: makeDocs("string") };
const toolReplB = { name: "repl", parameters: sharedParams, schemaDocuments: makeDocs("number") };
const shadowR1 = rec("shadow replacement A text (string)", "oldCacheShadow", toolReplA, { value: "text" });
const shadowR2 = rec("shadow replacement B text (number replacement, must reject)", "oldCacheShadow", toolReplB, { value: "text" });
const patchedR1 = rec("patched replacement A text (string)", "patched", toolReplA, { value: "text" });
const patchedR2 = rec("patched replacement B text (number replacement, must reject)", "patched", toolReplB, { value: "text" });
const oldCacheReplacementRed = shadowR2.ok === true;
const patchedReplacementGreen = patchedR1.ok === true && patchedR2.ok === false;

const originalsUnchanged = JSON.stringify(paramsBefore) === JSON.stringify(sharedParams)
  && JSON.stringify(docsStringBefore) === JSON.stringify(toolA.schemaDocuments)
  && JSON.stringify(docsNumberBefore) === JSON.stringify(toolB.schemaDocuments)
  && toolA.schemaDocuments === docsString && toolB.schemaDocuments === docsNumber;

const result = {
  classification: "FACT",
  generatedAt: new Date().toISOString(),
  scope: "Module-layer discriminating test: (a) the actual unpatched asset16 validation module, (b) a shadow of the patched module with the cache-bypass removed to model the old parameters-only cache, (c) the actual patched R2 module. Shadow is a controlled test double, not a product module; its hash and derivation are recorded.",
  modules: {
    original: { path: oldPath, sha256: sha(fs.readFileSync(oldPath)), expectedOriginal: "5d26e3a8b3621d895f96f94b917b69c3ffc0f5b882cd1a899ed490ebca284e3f" },
    shadowOldCache: { path: SHADOW_PATH, sha256: sha(fs.readFileSync(SHADOW_PATH)), derivation: "patched validation.js with the explicit-registry cache bypass replaced by cache-first-then-compile-and-store", anchorPresent: true },
    patched: { path: NEW_PATH, sha256: sha(fs.readFileSync(NEW_PATH)), expectedPatched: "2e7eac3b37339f437dda816dae356bca459d4d8469fabc8bc2537ecbc4528d97" },
  },
  assertions: {
    originalRegistryUnreachableRed,
    oldCacheSharedParametersRed: oldCacheSharedRed,
    patchedSharedParametersGreen: patchedSharedGreen,
    oldCacheRegistryUpdateRed: oldCacheUpdateRed,
    patchedRegistryUpdateGreen: patchedUpdateGreen,
    oldCacheRegistryReplacementRed: oldCacheReplacementRed,
    patchedRegistryReplacementGreen: patchedReplacementGreen,
    originalsUnchanged,
    originalHashMatchesAsset16: sha(fs.readFileSync(oldPath)) === "5d26e3a8b3621d895f96f94b917b69c3ffc0f5b882cd1a899ed490ebca284e3f",
    patchedHashMatchesAppliedPatch: sha(fs.readFileSync(NEW_PATH)) === "2e7eac3b37339f437dda816dae356bca459d4d8469fabc8bc2537ecbc4528d97",
  },
  sequences: {
    original: [origA, origB],
    oldCacheShared: [shadowA1, shadowB1, shadowA2, shadowB2],
    patchedShared: [patchedA1, patchedB1, patchedA2, patchedB2],
    oldCacheUpdate: shadowUpdate, patchedUpdate,
    oldCacheReplacement: [shadowR1, shadowR2], patchedReplacement: [patchedR1, patchedR2],
  },
  records,
};
result.pass = Object.values(result.assertions).every(Boolean);
fs.writeFileSync(join(OUT, "MODULE-REGISTRY-DISCRIMINATION.json"), JSON.stringify(result, null, 2));
console.log(JSON.stringify({ pass: result.pass, assertions: result.assertions, oldCacheShared: result.sequences.oldCacheShared, patchedShared: result.sequences.patchedShared, oldCacheUpdate: result.sequences.oldCacheUpdate, patchedUpdate: result.sequences.patchedUpdate, oldCacheReplacement: result.sequences.oldCacheReplacement, patchedReplacement: result.sequences.patchedReplacement, records: records.length }));
if (!result.pass) process.exit(1);
