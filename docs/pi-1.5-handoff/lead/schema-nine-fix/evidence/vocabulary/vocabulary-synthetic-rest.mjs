import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const { compile } = await import(pathToFileURL(resolve(process.argv[2], "src/index.ts")).href);
const dir = new URL("./test/fixtures/json-schema-test-suite/remotes/draft2020-12/", import.meta.url);
const noValidation = JSON.parse(readFileSync(new URL("metaschema-no-validation.json", dir), "utf8"));
const formatMeta = JSON.parse(readFileSync(new URL("format-assertion-true.json", dir), "utf8"));
const schemas = { [noValidation.$id]: noValidation, [formatMeta.$id]: formatMeta };
let assertions = 0;
function test(name, schema, cases, opts = {}) {
  const before = JSON.stringify({ schema, schemas, opts });
  const v = compile(schema, { schemas, ...opts });
  for (const [value, expected, keyword] of cases) {
    assert.equal(v.check(value), expected, name);
    const errors = v.errors(value);
    assert.equal(errors.length === 0, expected, name);
    if (keyword) assert(errors.some((e) => e.keyword === keyword), `${name}: ${JSON.stringify(errors)}`);
    assertions += keyword ? 3 : 2;
  }
  assert.equal(JSON.stringify({ schema, schemas, opts }), before);
  assertions++;
}
test("projected no-validation checks survive synthetic annotating rest", {
  $id: "https://example.test/owner.json", $schema: noValidation.$id, type: "object", minProperties: 5,
  properties: { known: { minimum: 100 } }, unevaluatedProperties: false
}, [[{ known: 1 }, true], [{ known: 1, extra: 2 }, false, "unevaluatedProperties"]]);
test("registered format assertion survives synthetic plain rest", {
  $id: "https://example.test/format.json", $schema: formatMeta.$id, format: "ipv4", unevaluatedProperties: false
}, [["127.0.0.1", true], ["not-an-ip", false, "format"]]);
test("external 2019 tuple survives synthetic annotation and error rest", {
  $ref: "https://example.test/2019.json"
}, [[[1], true], [["1"], false, "type"], [[1, 2], false, "unevaluatedItems"]], { schemas: {
  ...schemas,
  "https://example.test/2019.json": { $id: "https://example.test/2019.json", $schema: "https://json-schema.org/draft/2019-09/schema",
    type: "array", items: [{ type: "integer" }], unevaluatedItems: false }
} });
console.log(JSON.stringify({ assertions }));
