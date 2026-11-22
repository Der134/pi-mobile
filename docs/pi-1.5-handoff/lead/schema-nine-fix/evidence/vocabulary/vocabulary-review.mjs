import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const { compile } = await import(pathToFileURL(resolve(process.argv[2], "src/index.ts")).href);
const meta = JSON.parse(readFileSync(new URL("./test/fixtures/json-schema-test-suite/remotes/draft2020-12/metaschema-no-validation.json", import.meta.url), "utf8"));
const schemas = { [meta.$id]: meta };
const schema = { anyOf: ["a", "b"].map((tag) => ({
  type: "object", required: ["tag", "value"], properties: {
    tag: { $id: `${tag}.json`, $schema: meta.$id, const: tag },
    value: { type: "integer" }
  }
})) };
const v = compile(schema, { schemas });
const value = { tag: "c", value: "invalid" };
assert.equal(v.check(value), false);
const errors = v.errors(value);
console.log(JSON.stringify({ name: "disabled tag const must not choose error branch", value, errors }, null, 2));
assert(errors.some((e) => e.path === "/value" && e.keyword === "type"));
assert(!errors.some((e) => e.path === "/tag"));
