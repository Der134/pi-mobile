# 12+2 grammar WASM provenance / license mapping (DS2 R1)

**FACT**: 18 wasm files are actually distributed inside lens-assets.tgz (1678 members):
- pi-lens core grammars: 12 = 10 from tree-sitter-wasms@0.1.13 + 2 overrides (tree-sitter-bash@0.25.1, @tree-sitter-grammars/tree-sitter-yaml@0.7.1)
- web-tree-sitter extra grammars: 2 (c/cpp) from tree-sitter-wasms@0.1.13
- web-tree-sitter runtime tree-sitter.wasm: 3 (official release build at root; debug build for debug/ and lib/ copies)
- vendored cue grammar: 1 (pi-lens vendor build from eonpatapon/tree-sitter-cue commit dd7b90e0770ff18070c515937ba3c3d6d93db00e, MIT)

**FACT**: allLockMatches=true and allOfficialMatches=true for the 18 files (checks/GRAMMAR-MAPPING.json). Each pi-lens grammar file hash equals the hash recorded in pi-lens scripts/grammars.lock.json and is byte-identical to the corresponding official npm tarball member. The pi-lens lock file is inside the fixed asset at npm/node_modules/pi-lens/scripts/grammars.lock.json sha256 489270b6c18d0f13ecaea34ccfc7348b98f94dc477493218e036a6fa0c3248bc.

**UNKNOWN / license gap (not a product bug)**: the lens distribution carries notice files only for bash and yaml. No per-grammar MIT notice text is shipped for the 10 tree-sitter-wasms grammars, the 2 c/cpp grammars, or the vendored cue grammar; tree-sitter-wasms declares its own package license as Unlicense (text sha256 6b0382b16279f26ff69014300541967a356a666eb0b91b422f6862f6b7dad17e). Per-grammar upstream versions for the tree-sitter-wasms artifacts are not published in the package = UNKNOWN. This is a distribution license-mapping gap for leader/DS5 scope; DS2 does not declare whole-APK license closure.

**FACT**: official tarball hashes re-fetched this round: pi-lens 1b4c3c58da4acde02e89293abb7935697c872116fc347fe5cb7f7b01a6c16060, web-tree-sitter 6636457aca5e6945fb73671362ae19c9c4e513bb516a53d58c4a2b4d12533e0f, tree-sitter-wasms 66a54a9bbb2685e8f61b458cef1474db54e72979ee2de168e8b602b562350dd0, tree-sitter-bash d4b2819508ea97cb8953fff7e304a610d443007bd395c8f03a15de9a8ae4a6f9, tree-sitter-yaml 30dbdc539dcfa905252a0d1772270d457d58ceddfa3d6a4fac564f02837241ba.
