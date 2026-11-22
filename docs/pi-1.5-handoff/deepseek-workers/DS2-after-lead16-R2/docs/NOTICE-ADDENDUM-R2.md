# NOTICE addendum candidate (DS2 R2)

**FACT**: 13 distributed grammar wasm files have no notice text inside the frozen lens asset. Their upstream license texts were fetched at the exact resolved versions and archived here (sha256 verified on fetch):

| distributed path | upstream package@version | license text file | sha256 |
|---|---|---|---|
| npm/node_modules/pi-lens/grammars/tree-sitter-css.wasm | tree-sitter-wasms@0.20.0 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-go.wasm | tree-sitter-wasms@0.20.0 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-html.wasm | tree-sitter-wasms@0.20.4 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-java.wasm | tree-sitter-wasms@0.20.2 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-javascript.wasm | tree-sitter-wasms@0.20.4 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-json.wasm | tree-sitter-wasms@0.20.2 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-python.wasm | tree-sitter-wasms@0.21.0 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-rust.wasm | tree-sitter-wasms@0.20.4 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-tsx.wasm | tree-sitter-wasms@0.20.5 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/grammars/tree-sitter-typescript.wasm | tree-sitter-wasms@0.20.5 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/web-tree-sitter/grammars/tree-sitter-c.wasm | tree-sitter-wasms@0.20.8 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/web-tree-sitter/grammars/tree-sitter-cpp.wasm | tree-sitter-wasms@0.20.5 | docs/notices/cue@-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |
| npm/node_modules/pi-lens/vendor/grammars/tree-sitter-cue.wasm | tree-sitter-cue@commit dd7b90e0770f | docs/notices/cue@dd7b90e0770ff18070c515937ba3c3d6d93db00e-LICENSE | b8f5cf03ad4cbe616b948981f8cff6795a3aa2cfe7d91600d6e0d2ce9951f0c9 |

**FACT**: applying these to the shipped asset would change `lens-assets.tgz` bytes and therefore `assetVersion`; that is a re-freeze decision for leader/DS5. DS2 delivers the mapping and the texts only.
