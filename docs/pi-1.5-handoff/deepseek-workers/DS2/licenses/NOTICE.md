# 固定 lens 分发包第三方许可清单（NOTICE）

**FACT 事实**：本清单覆盖 PiPocket Android arm64 的固定 lens 分发包 = `lens-assets.tgz`（1678 文件，解包 68,185,168 B） + 单独打包的 native CLI `libast_grep.so`（51,954,736 B）。归档哈希见下；逐项清单见同目录 JSON。

- 资产归档：`de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563`（13596385 B）
- 资产清单：`7ce8cf6a28937bf234072e6aa60285c737a1416c9f650311189100afd11d485c`（240481 B，asset version 2 / pi-lens 4.4.8）
- native CLI：`ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def`（51954736 B，ELF64 AArch64）

## 1. 原生 CLI（ast-grep 0.51.0）

| 项 | 值 |
|---|---|
| 上游仓库 / 标签 | https://github.com/ast-grep/ast-grep @ 0.51.0 |
| 许可证 | MIT（`crate-licenses/ast-grep@0.51.0/ast-grep-LICENSE`，9929990d721f73985503498a0182a0214df5a7fe47723eb9ba355579d609fe05） |
| 源码归档 | `ast-grep-0.51.0-source.tar` 3430400 B / `62cde5200aa8cd3b0b0d6e6f65cbbe5de33f0b9b863fdde1fee073fd2dcf7ba4` |
| 构建产物 | 两次宿主构建均 54,480,872 B / `0343c679…b43866`；APK 实装 AArch64 `ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def` |
| Rust crate 清单 | `crates.json`：290 项（279 项 crate 归档哈希与 crate-integrity 记录一致）；许可文本见 `crate-licenses/` |

## 2. npm 包（17 项，全部与官方 tarball 逐字节一致）

`npm.json` 记录每包官方 tarball URL/Bytes/SHA256、integrity 校验、包内文件与官方 tarball 逐文件比对结果、许可文本哈希。

**FACT**：17 个包的官方 tarball integrity 全部匹配；除 `pi-lens` 的 `dist/index.js`（Android 补丁，见下）与 `web-tree-sitter` 额外合入的 2 个 grammar wasm 外，包内文件与官方发布逐字节一致。

`pi-lens@4.4.8`：官方 `dist/index.js` = `59e40189c1b4c00b5bd928ee93f474762b9df8530debca90eb363d5ab2c1749c`，分发包 = `49a69d8749a47917962c17f7bc771a70f2f28e0be618e79b7e91dc2c4f72ef43`；差异补丁 `pi-lens-android.patch` = `87dfbe113caee3dc3a2443a3b159c6860f4d4c1de0af16c3c5a60a1c7d352681`（7 hunk / 22 行变更）。补丁只改 Android 运行期路径与执行方式，上游 MIT 许可继续适用。

## 3. 语法 WASM（18 个文件）

`grammars.json` 逐项记录：分发包路径/字节/SHA256、来源包与版本、底层语法源码包与许可文本哈希。

- pi-lens `grammars/`：12 个（tree-sitter-wasms@0.1.13 的 10 个 + tree-sitter-bash@0.25.1 / @tree-sitter-grammars/tree-sitter-yaml@0.7.1 两个 override）；来源身份见 pi-lens 自带 `scripts/grammars.lock.json`。
- `web-tree-sitter/grammars/`：tree-sitter-c.wasm / tree-sitter-cpp.wasm，与 tree-sitter-wasms@0.1.13 `out/` 字节一致（额外合入，已在 npm.json 标注 onlyInBundle）。
- web-tree-sitter 运行期 wasm 3 份（tree-sitter.wasm / lib / debug）：官方包内文件。
- `pi-lens/vendor/grammars/tree-sitter-cue.wasm`：上游 eonpatapon/tree-sitter-cue@dd7b90e0 的 MIT 构建（pi-lens lock vendored 字段）。

## 4. typescript-language-server 内嵌依赖（25 项）

`tls-bundled.json` 记录 typescript-language-server@5.3.0 的 cli.mjs 内嵌的 25 个依赖包（名称/版本/官方 tarball SHA256/integrity/许可文本哈希）。

## 5. 边界与未决

- r-efi@6.0.0 and winapi-*-gnu@0.4.0 are windows/UEFI-only crates in the Cargo.lock graph: not compiled into the Android AArch64 binary, and neither the crate archives nor pinned upstream commits ship a license file. Declared licenses recorded; no text fabricated.
- The native crate LINK subset (previously reported as 217 compiling packages) was not independently recomputed here; crates.json is the verified compile-input inventory (290 entries, 279 crate archives hash-verified against crate-integrity.json).

> 本清单由 DS2 只读审计生成；许可结论不构成法律意见，最终发布审核由 leader/用户决定。
