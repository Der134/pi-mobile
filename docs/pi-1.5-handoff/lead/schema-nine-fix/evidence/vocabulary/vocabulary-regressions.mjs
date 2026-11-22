import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const { compile } = await import(process.argv[2] ? pathToFileURL(resolve(process.argv[2], "src/index.ts")).href : "./src/index.ts");

const remotes = new URL("./test/fixtures/json-schema-test-suite/remotes/draft2020-12/", import.meta.url);
const meta = Object.fromEntries(["metaschema-no-validation.json", "format-assertion-true.json", "format-assertion-false.json"].map((name) => {
  const schema = JSON.parse(readFileSync(new URL(name, remotes), "utf8"));
  return [schema.$id, schema];
}));
const noValidation = "http://localhost:1234/draft2020-12/metaschema-no-validation.json";
const standard = "https://json-schema.org/draft/2020-12/schema";
const output = [];
let assertions = 0;
function test(name, schema, cases, options = {}) {
  const before = JSON.stringify({ schema, meta, options });
  const v = compile(schema, { schemas: meta, ...options });
  for (const [value, expected] of cases) {
    assert.equal(v.check(value), expected, `${name}: check ${JSON.stringify(value)}`);
    assert.equal(v.errors(value).length === 0, expected, `${name}: errors ${JSON.stringify(value)}`);
    assertions += 2;
  }
  assert.equal(JSON.stringify({ schema, meta, options }), before, `${name}: input schema unchanged`);
  assertions++;
  output.push({ name, cases: cases.length });
}

test("official no-validation structure and nested assertions", {
  $schema: noValidation, properties: { numberProperty: { minimum: 10, type: "number" }, denied: false }
}, [[{ numberProperty: 1 }, true], [{ numberProperty: "text" }, true], [{ denied: true }, false]]);
for (const required of [true, false]) {
  test(`format assertion vocabulary ${required}`, {
    $schema: `http://localhost:1234/draft2020-12/format-assertion-${required}.json`, format: "ipv4"
  }, [["127.0.0.1", true], ["not-an-ip", false], [42, true]]);
}
test("default format remains optional", { format: "ipv4" }, [["not-an-ip", true]]);
test("explicit format callback preserved", {
  $schema: "http://localhost:1234/draft2020-12/format-assertion-false.json", format: "ipv4"
}, [["custom-ip", true], ["127.0.0.1", false]], { formats: { ipv4: (v) => v === "custom-ip" } });
test("no-validation const union optimization", {
  $schema: noValidation, anyOf: [{ const: "a" }, { const: "b" }]
}, [["c", true], [false, true]]);
test("no-validation oneOf retains applicator", {
  $schema: noValidation, oneOf: [{ const: "a" }, { const: "b" }]
}, [["c", false], ["a", false]]);
test("nested strict resource policy", {
  $schema: noValidation, properties: {
    relaxed: { type: "integer" }, strict: { $id: "strict.json", $schema: standard, type: "integer" }
  }
}, [[{ relaxed: "text", strict: 1 }, true], [{ relaxed: 1, strict: "text" }, false]]);
test("nested relaxed resource policy does not leak to sibling", {
  type: "object", properties: {
    relaxed: { $id: "relaxed.json", $schema: noValidation, type: "integer" }, strict: { type: "integer" }
  }
}, [[{ relaxed: "text", strict: 1 }, true], [{ relaxed: 1, strict: "text" }, false]]);
test("tagged union recognizes disabled validation in tag resource", {
  anyOf: ["a", "b"].map((tag) => ({ type: "object", required: ["tag"], properties: {
    tag: { $id: `${tag}.json`, $schema: noValidation, const: tag }
  } }))
}, [[{ tag: "c" }, true], [{ tag: 3 }, true], [{}, false]]);
test("external no-validation resource avoids tag optimization", {
  anyOf: [{ $ref: "https://example.test/a.json" }, { $ref: "https://example.test/b.json" }]
}, [[{ tag: "c" }, true], [null, true]], { schemas: {
  ...meta,
  ...Object.fromEntries(["a", "b"].map((tag) => [`https://example.test/${tag}.json`, {
    $schema: noValidation, type: "object", required: ["tag"], properties: { tag: { const: tag } }
  }]))
} });
console.log(JSON.stringify({ tests: output, assertions }, null, 2));
