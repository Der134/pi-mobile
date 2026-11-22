# Lens v4 资产冻结决定（Leader，2026-11-06）

**决定（FACT/INFERENCE）**：接受 DS2 候选 lens 资产 **v4** 为最终组合的 **frozen lens asset candidate**：
- `lens-assets.tgz` SHA256 `6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7`（13,594,771 B）
- `lens-assets-manifest.json` SHA256 `7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d`（241,878 B，version 4、files 1691、piLensVersion 4.4.8）
- 解包后 1,691 成员 / 68,201,121 B，单一顶层 `package/`，mode 全 0o644，无目录/链接/特殊成员。

**范围限制**：这是**资产字节级冻结**，不是最终 APK/引擎身份，不关闭设备矩阵、P6、LSP 稳定性；最终引擎 assetVersion 不在本决定内（临时 17 不得复用/顺延，组合时另行分配并同字节记录）。

## 1. 与源资产的关系（FACT，本会话独立复算）

- 源：`source-lens-assets-v2.tgz` `de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563`（1,678 成员）。
- 独立 diff（逐成员 SHA256）：**0 removed**；**changed 仅 1 个** `package/npm/node_modules/pi-lens/dist/index.js`；**added 13 个** `package/notices/tree-sitter-*.wasm.LICENSE`（c/cpp/css/cue/go/html/java/javascript/json/python/rust/tsx/typescript）。
- 1691 成员 manifest 与 tgz 逐成员比对：**0 mismatch**。
- 证据：`evidence/lens-v4-freeze/LENS-AUDIT.json`。

## 2. JS 变更审计（FACT）

本会话对 `dist/index.js` 做源/候选全文 diff：**仅 2 个 hunk**（`evidence/lens-v4-freeze/index.js.diff.txt`）：
1. `getToolVerificationTimeout`：仅 Android 平台把校验预算下限抬到 `max(base, 120000)`；非 Android 原样。对应设备 `tsc --version` 在 ndk_translation 下 >10 s 的误判。
2. `SgRunner.doEnsureAvailable` 前置受管工具发现：仅 `process.platform==="android"` 且 `PIPOCKET_LENS_TOOLS_DIR` 存在时，复用既有 `discoverManagedTool("ast-grep")`；只接受 **绝对路径**、`realpathSync` 后 **不在项目 cwd 内**、且 `probeCommand(realManaged, [])` 通过；随后 `return true`，否则落回原 PATH/npx/global 分层。
- **INFERENCE**：该分支不绕过项目信任门——项目内/相对路径会被排除，PATH/npx 层仍受 `trustedProject` 约束；受管二进制来自 App 自带 nativeLibraryDir（`libast_grep.so`），属应用自有内容。

## 3. 许可/NOTICE 覆盖（FACT）

- `GRAMMAR-NOTICE-MAP.json` 18 行：5 行既有 notice、13 行新增；本会话逐行对 tgz 成员复算：**18/18 wasm 成员 hash 匹配**、**13/13 新增 notice hash 匹配**、**5/5 既有 notice hash 匹配**。
- 13 份新增 notice 对应上游版本/提交映射仍以该 map 为准；组合时须随最终 NOTICE/license 清单一起发布，不能只把 tgz 打进 APK。

## 4. APK 绑定（FACT，独立复核）

debug APK `d3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81` 内：
- `assets/flutter_assets/assets/engine/lens-assets.tgz = 6e8572ae…`、`lens-assets-manifest.json = 7ed6719d…`（与冻结字节一致）；
- `lib/arm64-v8a/libast_grep.so = ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def` = manifest `nativeSha256`；
- 同时 `pi.tgz=0b38ddf1…`、`npm.tgz=cb7359b4…`、`engine_manifest.json=31dfc95e…`（16/1.5.0）与固定输入一致。
- 证据：`evidence/lens-v4-freeze/APK-BINDING.json`。

## 5. 设备侧证据与边界（FACT/UNKNOWN）

- DS2 自有模拟器：debug APK 上真实安装 v3→v4、marker `{"assetVersion":4,"files":1691}`、受管链接指向 nativeLibraryDir、LSP 日志两次 `LSP Active: typescript, ast-grep`、12/13 矩阵中的工具结果（`checks/P3-candidate-lens.json`、`P9-install-rebuild.json`、`P10-lsp-*`）。
- 平板：本会话 17:1x 的受控模型/ `/probe-state` 往返使用的是自有探针 APK（`7b89de2e…`，来自 FINAL16+阶段 A 预检），**未绑定 lens v4**；故 v4 在平板上的运行证据要等最终组合包安装后补，不得沿用本轮平板结论。
- **UNKNOWN**：tsserver 冷启动/首次响应稳定性（LSP-TSSERVER-STABILITY 仍 OPEN）；此项不改变 v4 资产“仅超时下限 + 受管发现”的变更事实，但影响 identity-gated 工具行的设备验收。

## 6. 最终组合必须满足（条件）

1. 逐字节使用上述 tgz+manifest，不得重打包/改 mode/改成员；任何改动重新开冻结。
2. 最终 manifest/APK 记录三个哈希（tgz、manifest、native）并给出 APK 内绑定复核。
3. 引擎 assetVersion 与 lens manifest version 分开记录；不得把临时 17 当成最终版本号。
4. 13 份 notice 进入最终分发 NOTICE/license 清单。
5. 设备矩阵仍按原判据在最终包上执行；本冻结不替代 P10/P6/P9 行。