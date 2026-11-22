import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const { compile } = await import(pathToFileURL(resolve(process.argv[2], "src/index.ts")).href);
const meta = { $id: "https://example.test/meta2019.json", $schema: "https://json-schema.org/draft/2019-09/schema", $vocabulary: {
  "https://json-schema.org/draft/2019-09/vocab/core": true,
  "https://json-schema.org/draft/2019-09/vocab/validation": true
} };
const v = compile({ $schema: meta.$id, minimum: 10 }, { schemas: { [meta.$id]: meta } });
const result = { value: 1, actual: v.check(1), errors: v.errors(1) };
console.log(JSON.stringify(result, null, 2));
assert.equal(result.actual, false, "recognized 2019 validation vocabulary must not disable minimum");
assert(result.errors.some((e) => e.keyword === "minimum"));
