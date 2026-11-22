# Lens/native license closure re-verification (DS2 R1)

**FACT**: input hashes re-checked this round: cargo offline registry sha256 2215242e2f8347b2ad7e1f6568ad2d308175de3826818a76d929ef3ae589c0ec; ast-grep 0.51.0 source tar 62cde5200aa8cd3b0b0d6e6f65cbbe5de33f0b9b863fdde1fee073fd2dcf7ba4; Cargo.lock 57745d9c8d7f072add89f9924d2f68613a0b2a23bed28386f2456818096fb65b; two builds both 0343c679206edbd146c12dba75528b11cb5d4fd3177db3aa58f60fa308b43866; shipped libast_grep.so ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def.

**FACT**: 15 crates with no common LICENSE/COPYING/NOTICE file inside the crate archive: 15/15 re-verified this round - crate archive sha matches record, .cargo_vcs_info.json commit equals the recorded upstream commit, Cargo.toml license expression matches, and the 15 upstream license texts were re-fetched from raw.githubusercontent.com at those commits with matching sha256/bytes.

**FACT**: 254/254 text-carrying crate rows re-verified against the offline registry (262 resolved rows minus 8 ast-grep workspace crates whose archives are expected absent and map to the ast-grep root LICENSE).

**FACT**: compile set = 217 crates, identical in both build stderr logs (sha 3ff4b411.../5468069d...); metadata packages = 290; all 15 upstream-text crates are in the compile set. Shipped-binary string scan finds 67 linked crates; 66 match resolved rows and inquire-0.9.4 matches the 15-crate upstream-text set (0 unmapped).

**FACT**: workspace crates (7) map to the ast-grep root LICENSE; the source tar LICENSE is CRLF (1098 B, sha 9929990d721f73985503498a0182a0214df5a7fe47723eb9ba355579d609fe05) while the official pinned-commit LICENSE is LF (1077 B, sha 81471889c77b2161a3e4dcdb1b2e6ca382e485766132d92d5fe1d7497e7dd2d9); CRLF->LF normalized content is byte-equal. Both hashes recorded; neither text is fabricated.

**FACT**: lens distribution 1678/1678 members match lens-assets-manifest.json; 17 official npm tarballs verified in the accepted prior round; this round re-fetched pi-lens/web-tree-sitter/tree-sitter-wasms/tree-sitter-bash/tree-sitter-yaml tarballs and re-verified all grammar wasm members.

**UNKNOWN**: whole-APK non-lens members (Flutter engine, libnode, bash/ICU/fonts, Dart/AndroidX) are out of DS2 scope (DS2-RECEIPT.md) and belong to DS5 final APK closure. Grammar notice gaps in GRAMMAR-MAPPING.md remain open for leader/DS5 legal scope. No legal opinion claimed.
