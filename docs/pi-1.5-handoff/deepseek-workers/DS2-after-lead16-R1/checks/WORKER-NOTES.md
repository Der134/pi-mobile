# DS2-after-lead16-R1 execution notes (durable, D workspace)
Workspace: D:\PiAndroidTemp\workspaces\DS2-20261106-050111-n45ybp
Delivery: F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R1/
Started: 2026-11-06 ~05:03 +08:00
Model (runtime-declared): deepseek-v4.1-flash; thinking enabled; effort tier UNKNOWN (no selector visible).
Tools: pwsh, read/write/edit, glob/grep, run_code(Node/Python), web, terminal, MCP magpie.

## Confirmed facts (evidence in evidence/)
- F1 env verify PASS through Run-DS2.cmd: TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp, workspace root D:/PiAndroidTemp/workspaces; children python/node/pwsh all D temp. evidence: logs/ENV-VERIFY.json (to copy), command output in transcript.
- F2 candidate-source.zip sha256=7deca59b... (427,334,154 B) matches; ZIP testzip null, 622 members, no absolute/../symlink; extracted to work/source (622 files, 546,271,380 B); pi.tgz/npm.tgz/engine_manifest.json/lens-assets.tgz/libast_grep.so all hash-match spec. evidence/zip-extract.json.
- F3 prior DS2-after-lead16 SHA256.json own sha256=17540e3a... matches receipt; D dispatch SHA256.json 21/21 ok.
- F4 REPLAY re-run green: sealed DS2-R2 63 rows match (manifest c7fcc502...), git apply --check/apply exit 0, 8 post-images byte-equal, run-ds2r2-cases exit 0 (21/21+9/9), test_safety_closeout exit 0. evidence/DS2-REPLAY.json, logs/replay-*.txt.
- F5 dedicated emulator ds2r1 (AVD owned in work/avd, port 5594, API36 google_apis x86_64, arm64 translation) booted; physical tablet not present/used (adb devices empty at start; only emulator-5594 used).
- F6 fixed APK installed: com.pipocket.pipoc.lead.debug v1.4.4-debug(253), primaryCpuAbi arm64-v8a; pm path recorded. App engine assets installed through UI ("安装引擎资产"), marker assetVersion 16 / pi 1.5.0 / npm 11.19.0 hashes -1924e28b8bc57417/-6dc47f6917bf8d4b.
- F7 run-as writes DO work on this emulator (contradicts prior round's blanket SELinux claim; prior failure likely different command shape): staged pihome/settings.json {"defaultThinkingLevel":"off","packages":["pi-lens"]}, pihome/extensions/ds2r1-matrix-faux.ts (sha 8a39?? see evidence), run-id/run-nonce/series-id, sample.ts/sample.initial.ts/package.json/tsconfig.json with device sha256 readback all match. evidence/android-matrix-setup.json.
- F8 wasm distribution (lens tgz): 18 files = pi-lens/grammars 12 (10 tree-sitter-wasms@0.1.13 + bash tree-sitter-bash@0.25.1 + yaml @tree-sitter-grammars/tree-sitter-yaml@0.7.1), web-tree-sitter/grammars c/cpp 2 (tree-sitter-wasms@0.1.13 per pi-lens scripts/grammars.lock.json), web-tree-sitter runtime 3 (root/debug/lib; root hash differs from debug/lib), vendor cue 1 (pi-lens pinned commit dd7b90e..., MIT, buildCommand). Sidecars + lock hashes match distribution. Official tarball cross-check in progress (evidence/grammar-provenance.json).

## Decisions
- Use App public start/UI path (engine page buttons) + run-as staged fixture/settings; keep tab/pixel evidence.
- Engine cwd default = App support dir (no saved workspace) so fixture root = support path; this is documented as test condition (not /sdcard workspace like DS6 tablet flow).
- Do not touch physical devices; only emulator-5594.

## Outstanding
- Actual engine start/early-exit log capture; then fixture-driven 13 tool matrix; LSP TS2322/defer/suppress; AST/WASM.
- Evidence-defect fixes for prior round (hidden old/staging readback; installedAt marker).
- License closure for 15 crates + full lens/native distribution mapping.
- Delivery docs/INPUTS/CHANGED_FILES/OPERATIONS/checks/OPEN-ITEMS/SHA256.
