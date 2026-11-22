import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const { compile } = await import(process.argv[2] ? pathToFileURL(resolve(process.argv[2], "src/index.ts")).href : "./src/index.ts");
const meta = JSON.parse(readFileSync(new URL("./test/fixtures/json-schema-test-suite/remotes/draft2020-12/metaschema-no-validation.json", import.meta.url), "utf8"));
const schemas = { [meta.$id]: meta };
let assertions = 0;
function unchanged(schema, value) {
  const before = JSON.stringify({ schema, value });
  const validator = compile(schema, { schemas, coerce: true });
  assert.strictEqual(validator.coerce(value), value);
  assert.deepEqual(validator.parse(value), { ok: true, value });
  assert.equal(JSON.stringify({ schema, value }), before);
  assertions += 3;
}
unchanged({ $schema: meta.$id, type: "number" }, "42");
unchanged({ $schema: meta.$id, const: 42 }, "42");
unchanged({ $schema: meta.$id, type: ["integer", "null"] }, "");
unchanged({ $schema: meta.$id, type: "object", properties: {
  number: { type: "number" }, optional: { type: "string" }
} }, { number: "42", optional: null });
const mixed = compile({ $schema: meta.$id, required: ["strict"], properties: {
  strict: { $id: "strict.json", $schema: "https://json-schema.org/draft/2020-12/schema", type: "integer" }
} }, { schemas, coerce: true });
const input = { strict: null };
assert.deepEqual(mixed.coerce(input), {});
assert.deepEqual(input, { strict: null });
assertions += 2;
console.log(JSON.stringify({ assertions }));
