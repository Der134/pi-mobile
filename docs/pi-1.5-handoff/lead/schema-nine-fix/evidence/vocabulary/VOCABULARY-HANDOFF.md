# Vocabulary repair handoff

FACT: `vocabulary.patch` contains only `src/compiler.ts`, `src/explain.ts`, and new `src/policies.ts`, relative to the fixed official package. The copied `src/resolver.ts` belongs to the crossdraft worker and is excluded from this patch. Source is frozen for lead integration.

FACT: Three original known failures (indices 1, 2, 3) now pass without changing expected results. The fixed upstream suite ran 4213 cases / 8426 check-errors assertions with exactly six remaining failures (two crossdraft and four draft7 content cases), zero check-errors disagreements. Source result: `../vocabulary-result.json`.

FACT: Focused checks cover 11 groups, 25 values and 61 assertions, including no-validation meta-schema, both format-assertion vocabulary booleans, default optional formats, explicit callback override, const/tag optimization, resource inheritance, sibling isolation, schema input immutability. Source: `vocabulary-regressions.log`; rerun with `node vocabulary-regressions.mjs [integrated-schema-directory]`.

FACT: Strict TypeScript check exited 0:

```
<official-root>/node_modules/.bin/tsc.cmd --noEmit --allowImportingTsExtensions --target es2023 --module nodenext --strict --skipLibCheck <vocabulary>/src/index.ts
```

FACT: `vocabulary-coerce-regressions.mjs` has 14 assertions intended for the lead's three Coercer projection entry points. With this worker's deliberately unchanged Coercer, the first assertion fails because raw `{type:"number"}` converts "42" to 42 despite disabled validation. Source: `vocabulary-coerce-before.log`. The lead owns Coercer wiring and must make this test green in the final integrated package.

FACT: `effectiveSchema` filters validation keywords without modifying the input. Resource lookup uses `Resolver.resourceFor(original(node), base)`. The lead's resource-level draft helper must also pass `original(node)` to avoid losing the projected node's original dialect. Compiler's resource scope check already does so.

FACT: Recognized format-assertion vocabulary activates existing built-in checks even when its requirement flag is false; explicit `options.formats` entries override their corresponding built-in checks. Default schemas retain their previous opt-in format behavior. Static importing `formats/index.ts` changes the main entry's bundled code reachability; no third-party dependency was added. Lead will measure final bundle size and update the old format-entry documentation statement.

UNKNOWN: This is targeted support for registered direct 2020-12 `$vocabulary` documents. It does not establish universal custom meta-schema support, recursive meta-schema dialect discovery, or rejection of every unknown required vocabulary. Those claims require separate evidence and were not made.

INFERENCE: Current minimum implementation and tests cover the requested three counterexamples plus their direct optimization/coercion integration boundaries. Final all-nine and Android runtime compatibility require lead integration and packaging validation.
