# 18-path grammar wasm mapping (DS2 R2)

**FACT**: the fixed lens asset (`de3ce946…`) distributes 18 wasm files. Every one matches `pi-lens/scripts/grammars.lock.json` (`lockAllMatch=true`).

| group | count | source | version resolution | shipped notice |
|---|---|---|---|---|
| pi-lens core grammars | 12 | 10 × tree-sitter-wasms@0.1.13 build + 2 overrides (tree-sitter-bash@0.25.1, @tree-sitter-grammars/tree-sitter-yaml@0.7.1) | exact upstream versions from tree-sitter-wasms pnpm-lock at publish commit `3e88dc9e…` | bash/yaml only |
| web-tree-sitter grammars (c/cpp) | 2 | tree-sitter-wasms@0.1.13 build | same lock (tree-sitter-c@0.20.8, tree-sitter-cpp@0.20.5) | none |
| web-tree-sitter runtime | 3 | web-tree-sitter@0.25.10 (release build at root; debug build for debug/ and lib/) | npm package version | package LICENSE |
| vendored cue | 1 | pi-lens vendor build, eonpatapon/tree-sitter-cue `dd7b90e0…` (MIT) | pinned commit verified via GitHub API 200 | none |

**FACT**: `perGrammarVersionsResolved=17/18`; the remaining one is the vendored cue build, pinned by commit rather than a package version.
**FACT**: `withShippedNotice=5` (bash, yaml, 3 runtime copies), `withoutShippedNotice=13` — exactly the 13 the leader review names.
**FACT**: upstream license texts for all 13 were fetched from official sources at the resolved versions and are archived in `docs/notices/` with sha256 in `checks/LICENSE-TEXTS-R2.json`; the cue MIT text is at the pinned commit (`b8f5cf03…`).

**INFERENCE**: the distribution gap is a packaging/NOTICE gap, not an unknown-license gap: the code is MIT/Unlicense upstream and the texts are now sourced and hashable. Whether to add them to the frozen lens asset (and therefore re-freeze `assetVersion`) is a leader/DS5 decision; DS2 does not change the frozen asset.

**UNKNOWN**: nothing is claimed about whole-APK non-lens members (Flutter engine, libnode, bash/ICU/fonts, Dart/AndroidX) — that closure belongs to DS5.
