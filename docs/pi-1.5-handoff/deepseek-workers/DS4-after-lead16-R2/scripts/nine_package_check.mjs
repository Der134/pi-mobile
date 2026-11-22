
import fs from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { createHash } from "node:crypto";

const ROOT = "D:/PiAndroidTemp/workspaces/DS4-R2-20261106-1105";
const APK = join(ROOT, "root/runtime/pi-apk");
const DELIVERY = "F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2";
const FIX = join(DELIVERY, "checks/fixtures/schema-registry");
const OUT = join(DELIVERY, "checks");
const sha = (b) => createHash("sha256").update(b).digest("hex");
const { compile } = await import(pathToFileURL(join(APK, "node_modules/@earendil-works/pi-schema/dist/index.js")).href);
const { formats } = await import(pathToFileURL(join(APK, "node_modules/@earendil-works/pi-schema/dist/formats/index.js")).href);
const load = (n) => JSON.parse(fs.readFileSync(join(FIX, n), "utf8"));

const vocab = load("vocabulary.json")[0];
const fmt = load("format-assertion.json");
const metaNoValidation = load("metaschema-no-validation.json");
const metaFalse = load("format-assertion-false.json");
const metaTrue = load("format-assertion-true.json");
const invalidNumber = vocab.tests.find((t) => t.description.includes("invalid number"));
const fmtInvalidFalse = fmt[0].tests.find((t) => t.description.endsWith("invalid string"));
const fmtInvalidTrue = fmt[1].tests.find((t) => t.description.endsWith("invalid string"));

function packageCase(label, schema, registry, data, expectedValid) {
  const v = compile(schema, { schemas: registry, formats });
  const valid = v.check(data);
  return { label, expectedValid, packageValid: valid, match: valid === expectedValid, schemaSha256: sha(Buffer.from(JSON.stringify(schema))), dataSha256: sha(Buffer.from(JSON.stringify(data))) };
}
const registry1 = { [metaNoValidation.$id]: metaNoValidation };
const registry2 = { [metaFalse.$id]: metaFalse };
const registry3 = { [metaTrue.$id]: metaTrue };
const cases = [
  packageCase("originalId3: no-validation vocabulary invalid number", vocab.schema, registry1, invalidNumber.data, invalidNumber.valid),
  packageCase("originalId1: format-assertion false invalid string", fmt[0].schema, registry2, fmtInvalidFalse.data, fmtInvalidFalse.valid),
  packageCase("originalId2: format-assertion true invalid string", fmt[1].schema, registry3, fmtInvalidTrue.data, fmtInvalidTrue.valid),
];
const result = {
  classification: "FACT",
  generatedAt: new Date().toISOString(),
  scope: "Package-level (pi-schema with explicit registry) control for original counterexamples 1/2/3, using the same wrapped atomic fixtures and expected values as the fixed handoff; run against the R2 runtime package bytes.",
  packageEntry: { index: join(APK, "node_modules/@earendil-works/pi-schema/dist/index.js"), sha256: sha(fs.readFileSync(join(APK, "node_modules/@earendil-works/pi-schema/dist/index.js"))) },
  formatsEntrySha256: sha(fs.readFileSync(join(APK, "node_modules/@earendil-works/pi-schema/dist/formats/index.js"))),
  cases,
};
result.pass = cases.every((c) => c.match);
fs.writeFileSync(join(OUT, "NINE-PACKAGE-LEVEL.json"), JSON.stringify(result, null, 2));
console.log(JSON.stringify({ pass: result.pass, cases }));
if (!result.pass) process.exit(1);
