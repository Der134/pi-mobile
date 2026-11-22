# DS5 接入清单 — schemaDocuments 新引擎窄增量

**FACT**：本清单只描述如何把本轮已验的窄增量装进 DS5 的新引擎资产与新 App；它**不是**发布批准，也不代表 App/设备门已通过。来源：[REPORT.md](REPORT.md)、[BUNDLE-DELIVERY.json](bundles/BUNDLE-DELIVERY.json)、[CHANGED_FILES.json](CHANGED_FILES.json)。

## 0. 不要做的事

- 不要用资产16 的旧 `dist/bundle` 与本轮新 bundle 混装；旧 5 个 chunk 名必须整组消失。
- 不要用 16 覆盖 16；资产版本由 DS5 统一升到 **>16**（本轮未改任何资产字节/清单）。
- 不要把本交付的 `corrected/` 或 `patches/` 当 App assets 装进 APK；本目录是交接证据。
- 不要改 `pi.tgz`/`npm.tgz` 以外语义：本轮只动 pi-apk 的 4 个源文件语义（2 个运行模块）+ bundle，不动六个扩展包、不动 pi-schema、不动 settings/auth/MCP/route 本地修改。

## 1. 产品增量（二选一，按 DS5 构建路线）

### A. 从官方源码构建（推荐，若 DS5 有完整 TS 工具链）

1. 以 commit `f9a26365568127461c47a07a37dcb42c140a3ac5` 的官方源码为基。
2. `git -c core.autocrlf=false apply --check patches/product-source-schema-documents.patch` → apply（本交付已在 pristine 副本验证 check/apply exit 0，后像哈希见 [ASSEMBLY.json](checks/ASSEMBLY.json)）。
3. 按该仓库原构建流程产出 `packages/ai/dist`、`packages/coding-agent/dist`，再按 BUNDLE-V2 的 `build-current-runtime-bundle.mjs` 打 bundle。

### B. 直接对资产16 运行树打补丁（最小改动）

1. 解出资产16 的 `pi-apk` 运行树。
2. `git -c core.autocrlf=false apply --check patches/product-runtime-modules-schema-documents.patch` → apply（已在本轮 pristine 运行树验证 check/apply exit 0；后像哈希见 [CHANGED_FILES.json](CHANGED_FILES.json) `runtimeModules`）。
3. 用 BUNDLE-V2 的 `build-current-runtime-bundle.mjs`（参数：pi-apk 路径、`F:/Pi/node_modules/esbuild`，esbuild 0.28.2）重建 `dist/bundle`；或直接使用本轮 [bundles/schema-documents-bundle-runtime.zip](bundles/schema-documents-bundle-runtime.zip)（82 成员，SHA256 `ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87`）整组替换。

## 2. 包内验收（DS5 侧，必须与真实新字节绑定）

| 检查 | 判据 |
|---|---|
| bundle 成员集 | 恰好 82 成员；替换后 `cli-runtime.js` = `2bc4d13751c1463e61d2459c2a5bec8b5ad7222531e7d4a872f5447edc05561e`；`cli.js` 启动器 = `e79626f2…`；2 个含 patch 的 chunk = `9a8a60ee…`（validator）与 `50a40385…`（wrapper） |
| 旧 chunk 清理 | `chunk-E33XPFWN.js`、`chunk-G23KJOTN.js`、`chunk-NLM6QUWZ.js`、`execute-XREECSN4.js`、`virtual-modules-WPLKW6OW.js` 必须不存在 |
| pi-schema 补丁保持 | 43 个 pi-schema 输入哈希与资产16 完全一致（[PATCHED-BUILD.json](checks/PATCHED-BUILD.json) `schemaInputsMatchAsset16=true`） |
| 本地修改保持 | `auth-storage.js` `09c4d43f…`、`package-manager.js` `fd0f6a7c…`、`settings-manager.js` `a9ea96ba…`、`mcp/config.js` `bf6ad262…` 四处哈希不变 |
| 最小行为门 | 在新引擎上重跑本交付 [tests/probe_green.py](tests/probe_green.py)（换 TEMP/engine 路径）与 [tests/probe_modules.mjs](tests/probe_modules.mjs)；预期 green pass、module checks 7/7 |
| 旧行为门 | 重跑 [tests/run_schema_cli.py](tests/run_schema_cli.py) 11/11 与 [tests/P2_six_package_load.py](tests/P2_six_package_load.py) 六包加载；expected 不改 |

## 3. 打包与资产版本

1. 把打了 patch 的 `pi-apk` 重新打成新的 `pi.tgz`（保持 assets 内相对布局与可执行位）。
2. 生成新的 `engine_manifest.json`，`assetVersion` 取 DS5 统一分配的高于 16 的值，`piVersion` 仍 1.5.0。
3. 相应更新 App 侧资产（`app/assets/engine/*`）与需要引用资产版本的代码/文档；DS5 负责完整 App 门（analyze + logic + runtime + 实际 CLI）。
4. 不要把本轮的 `pi-apk` 解包目录放进 APK；只放 `pi.tgz` + `npm.tgz` + `engine_manifest.json`。

**FACT**：本轮 `npm.tgz` 未改动；六个扩展包与 npm11.19.0 原 CLI 树保持资产16 原样。本增量不需要替换 npm tree。

## 4. 类型/声明注意

**UNKNOWN**：资产16 的 `pi.tgz` 未 ship `.d.ts`（`pi-apk/dist` 只有 JS），因此扩展作者对已安装包编译时看不到 `schemaDocuments`。本轮已补源码声明并在严格 tsc 样例验证（[TSC-SUMMARY.json](checks/TSC-SUMMARY.json)）；若项目希望**分发类型**，DS5 需在打包时保留/产出 `dist/*.d.ts`，否则该字段只能在源码/本仓类型层面可见。此项属打包决定，不是 App 运行必需。

## 5. 已知边界（不要把下列当通过）

- **UNKNOWN**：完整 App 门与设备（手机/平板/模拟器）本轮未执行；DS5 重打后由对应门执行，DS6 用修正后的设备清单。
- **UNKNOWN**：动态 MCP 仍无标准文档输入；本轮未加远程取 schema、未加新 MCP 字段/协议（SCHEMA-DECISION 第 7 条边界保留）。
- **UNKNOWN**：扩展自定义 in-process provider 能读到 transcript 中的本地字段；内置 provider 序列化请求不含。若需要把自定义 provider 也隔离，属新契约。
- **UNKNOWN**：显式 registry 分支每调用编译一次（无新缓存框架，按决定）；性能未测。
- **ACCEPTED**：原 suite 1/2 的 consumer 结果与既有显式 formats 策略同结果；metaschema 可达性由 case 3 + 包级无 formats 探针证明，未改格式策略。

## 6. 证据入口

- 红：[REGISTRY-RED.json](checks/REGISTRY-RED.json)（未修 bundle，原 3 执行 0）
- 绿：[REGISTRY-GREEN.json](checks/REGISTRY-GREEN.json)（重建 bundle，12 工具/13 faux 调用）
- 构建：[BASELINE-BUILD.json](checks/BASELINE-BUILD.json)、[PATCHED-BUILD.json](checks/PATCHED-BUILD.json)、[checks/logs](checks/logs)
- 类型：[TSC-SUMMARY.json](checks/TSC-SUMMARY.json)
- 回归：[SCHEMA-MAIN-CLI-rebuilt.json](checks/SCHEMA-MAIN-CLI-rebuilt.json)、[P2-six-load.json](checks/P2-six-load.json)、[P8-ask-todo-dialogs.json](checks/P8-ask-todo-dialogs.json)、[P4-powerline-matrix.json](checks/P4-powerline-matrix.json)
- 测试脚本：[tests](tests)；后像：[after-images](after-images)
