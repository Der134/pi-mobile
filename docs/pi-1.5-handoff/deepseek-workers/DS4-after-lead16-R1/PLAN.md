# PLAN — DS4-after-lead16-R1: schemaDocuments 完整消费链

**状态**：执行中。目标：让扩展/SDK 注册的工具携带可选本地元数据 `schemaDocuments`（URI→schema 文档映射），经 Extension→ToolDefinition→AgentTool（两个显式投影）→`validateToolArguments`→pi-schema `compile({schemas})` 真正到达校验器；显式 registry 分支绕过 parameters-only WeakMap 缓存；无该字段的工具行为/缓存完全不变。实际 `dist/bundle/cli.js` 重建后红→绿，并回归原九项 expected、11 项 CLI、六包/ask/todo/powerline。无设备操作、无产品全集声明。

## 事实基线（FACT）

- 产品基线：`FINAL16/candidate-source.zip` 427,334,154 B / 622 成员 / SHA256 7deca59b…9659（prep.py 复核通过）。
- 引擎：`pi.tgz` 0b38ddf1…c505、`npm.tgz` cb7359b4…2866、`engine_manifest.json` 31dfc95e…52a2 → assetVersion 16 / pi 1.5.0；解包后 `pi-apk` = @earendil-works/pi-coding-agent 1.5.0。
- 官方源码：`C1-R4/archives/pi-official.tgz` SHA256 1015146c…aea3 / commit f9a26365568127461c47a07a37dcb42c140a3ac5。
- 实际运行时链：`pi-apk/dist/core/extensions/loader.js` registerTool → `dist/core/tools/tool-definition-wrapper.js`（wrapToolDefinition 行 7 前字段投影、createToolDefinitionFromAgentTool 行 30）→ `node_modules/@earendil-works/pi-agent-core/dist/agent-loop.js:498` `validateToolArguments(tool, preparedToolCall)` → `node_modules/@earendil-works/pi-ai/dist/utils/validation.js:12` compile（无 schemas）→ pi-schema（本地 patched：policies.js/resolver.js 读 $schema→$vocabulary/$schemas）。
- 模型声明：`pi-ai/dist/utils/transcript.js` toToolDeclaration 只投影 name/description/parameters/constrainedSampling，故 schemaDocuments 不会进 provider 请求。
- 本地 pi-schema 是 schema-nine-fix 的 patched 运行时（vocabulary/format/content/cross-draft），本增量不改 pi-schema、不改其 formats 策略。

## 步骤与每步判据

| # | 动作 | 判据（命令/观察） |
|---|---|---|
| 1 | 新建自有 D 盘 TEMP（D:\PiAndroidTemp\workspaces\…），验 zip 完整哈希/ZIP 安全/622 成员，解包，验 pi/npm/manifest 哈希；记双仓 HEAD/status；解官方源码 | prep.py 全断言通过、TEMP.json 落盘（已通过） |
| 2 | 回源追踪 Extension/SDK→包装→AgentTool→prepareArguments/validateToolArguments→compile 及反向重建；确认所有投影点/类型/缓存 | 已定位上述文件与行；grep schemaDocuments=0；两个投影点 + agent-session 投影确认 |
| 3 | 用当前未修 bundle 跑红例：扩展工具带 `schemaDocuments`，原 case3 schema/data（对象包装、原子数据不变），faux 固定工具调用 | executions=0、calls=2、tool_execution_end isError=true、错误含 `expected >= 10`、raw frames 固化 |
| 4 | 源码窄 patch：`packages/ai/src/types.ts`(Tool.schemaDocuments)、`packages/ai/src/utils/validation.ts`(显式 registry 分支+绕过缓存)、`packages/coding-agent/src/core/extensions/types.ts`(ToolDefinition)、`packages/coding-agent/src/core/tools/tool-definition-wrapper.ts`(两投影) | 源码 patch 可 apply-check；tsc 严格类型样例通过（Cursor/本地 tsc）；无运行依赖变化 |
| 5 | 运行模块窄 patch：pi-ai dist validation.js、coding-agent dist wrapper.js；记录 before/after SHA256 | 修改文件哈希变化、其余文件不动；node --check 语法通过 |
| 6 | 用 BUNDLE-V2 官方 build 脚本副本（改输出到自有 TEMP 引擎）重建 `dist/bundle`；先做未修基线重建一致性对照 | 基线重建 82 成员哈希=资产16（或差异被解释）；新 bundle 输入包含改后 validator/wrapper、43 个 pi-schema 输入哈希不变 |
| 7 | 绿色行为测试（真实 dist/bundle/cli.js）：case1/2/3 文档可达、有效/无效对照、coercion 42、unresolvedRefs 拒绝、无 schemaDocuments 旧工具回归、恰执行一次/零执行 | 全部断言通过；provider 请求帧不含 schemaDocuments；原始 expected 不改 |
| 8 | 缓存/隔离单测（patched dist 模块直调）：同 parameters/不同 registry 连续、交错、registry 更新；参数/schema/registry 原值不变；无全局注册表 | 无串校验、原对象深度相等；旧 WeakMap 路径行为不变 |
| 9 | 回归：原 11 schema CLI 适配用例、六包加载、ask/todo/powerline 实际 bundle、SDK 注册路径 | 原 expected 全过；红例保留；失败分列不合并 |
| 10 | 交付：REPORT/INPUTS/CHANGED_FILES/OPERATIONS/checks/OPEN-ITEMS、产品与运行模块分开 patch、后像、SHA256（不自包含）、DS5 接入清单；TEMP 耐久归档后按归属清理 | 双读哈希一致；旧证据不覆写；无设备/发布声明 |

## 假设与边界（ASSUMPTION/UNKNOWN）

- ASSUMPTION：官方 build 脚本 + 本地 esbuild 0.28.2 可对 16 运行树做确定性重建；若基线重建与资产16 字节不同，则先解释差异再决定是否用重建结果做绿例。
- ASSUMPTION：pi-schema patched 运行时的 `schemas` 选项语义与官方 CompileOptions 类型一致（已在 dist/policies.js 复核）。
- UNKNOWN：模型思考档位不可见 → UNKNOWN，不伪称 high。
- 边界：不做设备/APK、不重写封存文件、不新增全局注册 API/缓存框架/远程取 schema；1/2 的 metaschema 机制在 consumer 层与既有全局 formats 同结果，须单列机制证据，不用结果碰撞冒充。