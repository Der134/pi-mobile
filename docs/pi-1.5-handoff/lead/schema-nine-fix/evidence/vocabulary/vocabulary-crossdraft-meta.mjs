import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const { compile } = await import(pathToFileURL(resolve(process.argv[2], "src/index.ts")).href);
const meta = JSON.parse(readFileSync(new URL("./test/fixtures/json-schema-test-suite/remotes/draft2020-12/format-assertion-true.json", import.meta.url), "utf8"));
const external = { $id: "https://example.test/external.json", $schema: meta.$id, $ref: "https://example.test/allow.json", format: "ipv4" };
const v = compile({ $schema: "http://json-schema.org/draft-07/schema#", $ref: external.$id }, { schemas: {
  [meta.$id]: meta, [external.$id]: external, "https://example.test/allow.json": true
} });
const result = { value: "not-an-ip", actual: v.check("not-an-ip"), errors: v.errors("not-an-ip") };
console.log(JSON.stringify(result, null, 2));
assert.equal(result.actual, false, "external resource uses meta-schema's declared 2020-12 dialect, including $ref siblings");
assert(result.errors.some((e) => e.keyword === "format"));
