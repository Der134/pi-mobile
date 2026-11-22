# DS5 接入清单（DS4-after-lead16-R1 run2 窄增量，宿主侧已验）

**范围（FACT）**：只含 schemaDocuments 消费链窄增量；不含 App、设备、正式 APK、发布结论。所有哈希均为本轮交付文件实测。

## 1. 产品补丁（两份，分开）

| 补丁 | SHA256 | 作用 |
|---|---|---|
| patches/product-source-schema-documents.patch | 4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c | 官方源码 4 文件：Tool.schemaDocuments 类型、validateToolArguments 显式 registry 分支（绕过 parameters-only WeakMap）、ToolDefinition 字段、两个显式投影 |
| patches/product-runtime-modules-schema-documents.patch | 631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc | 实际运行模块 2 个：pi-ai dist validation.js、coding-agent dist tool-definition-wrapper.js |

- 语义：仅当工具显式携带 schemaDocuments 时才向 pi-schema compile 传 schemas；无该字段工具继续走原 formats/coerce/unresolvedRefs 与 WeakMap。无全局注册 API、无新缓存框架、无新运行依赖、不进入模型/provider 请求。
- 两份补丁均已 git -c core.autocrlf=false apply --check + apply 验证，并由本轮树内 originals→patched 重新生成（与参考输入逐字节一致），见 checks/PATCH-APPLY.json。

## 2. 引擎运行包（bundle）

- 归档：bundles/schema-documents-bundle-runtime.zip，SHA256 ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87，2197399 字节，82 成员。
- 变更：8 个成员字节变化（5 个新 chunk 名 + cli-runtime.js/index.js/rpc-entry.js）；旧 5 个 chunk 名应删除，禁止旧 chunk 与新 chunk 混用。
- 不变：43 个 pi-schema 补丁输入、4 个既有 local-modification 模块（auth-storage.js / package-manager.js / settings-manager.js / mcp/config.js）哈希与资产16一致；dist/bundle/cli.js launcher SHA 仍 e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774。
- 装配方式：用 BUNDLE-V2 官方 build-current-runtime-bundle.mjs（+ official-oauth-load.ts companion，esbuild 0.28.2）对解包 pi-apk 运行树重建；基线重建 82/82 与资产16逐字节一致（证据 checks/BASELINE-BUILD.json），修后重建见 checks/PATCHED-BUILD.json 与 checks/BUNDLE-INPUT-MAP.json。

## 3. DS5 必须做的事

1. 将本 bundle 的 82 个成员整体替换 pi-apk/dist/bundle（先删旧目录再放新文件；不得只覆盖同名文件）。
2. 同步 runtime 2 个模块（或使用产品补丁重放）到 pi-apk 运行树；保持 4 个 local-modification 模块与 43 个 pi-schema 输入不变。
3. 由 DS5 统一分配 assetVersion > 16 的新值并更新 engine_manifest.json / 相关冻结清单；不得沿用 16 或复用旧字节。
4. 重打 App 后跑完整 App 门（本增量只负责宿主 JS 引擎链与 bundle 证据）；设备矩阵归 DS6。

## 4. 已验证范围（可复核）

- 未修红例：executions 0 / faux 2 / isError true / expected >= 10（checks/REGISTRY-RED.json，pristine asset16 引擎）。
- 修后绿例：12 工具 / 13 faux 调用，有效工具恰执行 1 次、无效 0 次；coercion 42；unresolvedRefs 拒绝；无 schemaDocuments 旧工具回归（checks/REGISTRY-GREEN.json）。
- 模块级：7 项缓存隔离/投影/不泄漏检查全过（checks/MODULE-CHECKS.json）；provider HTTP 请求体只含 description/name/parameters。
- 11/11 固定 schema CLI 用例（checks/SCHEMA-MAIN-CLI-rebuilt.json）；六包加载 34 工具/44 命令；ask/todo/dialogs、powerline 矩阵通过。
- 类型：tsc 6.0.3，ai 严格样例 exit 0；coding-agent baseline 96 错（含 5 个 schemaDocuments 缺失）→ 修后 91 错、0 schemaDocuments、0 新增（checks/TSC-SUMMARY.json）。
