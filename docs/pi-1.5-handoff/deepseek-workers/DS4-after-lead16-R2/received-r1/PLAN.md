# PLAN — DS4-after-lead16-R1 独立轮（run2）

**状态**：完成。每步判据均以本轮实测证据关闭，汇总见 REPORT.md；关键证据：checks/PREP、BASELINE-BUILD、PATCH-APPLY、PATCHED-BUILD、REGISTRY-RED、REGISTRY-GREEN、MODULE-CHECKS、TSC-SUMMARY、SCHEMA-MAIN-CLI-rebuilt、P2/P4/P8、ASSEMBLY、DELIVERY-VALIDATION。**目标（一句话）**：在自有 D 盘任务根内独立复跑并交付 schemaDocuments 完整消费链窄增量——扩展/SDK 工具的可选本地元数据经 Extension→ToolDefinition→AgentTool（两个显式投影）→validateToolArguments→compile(schemas) 真正到达校验器，显式 registry 分支绕过 parameters-only WeakMap；无该字段工具行为/缓存不变；用官方构建规则重建的真实 dist/bundle/cli.js 做红→绿证据。不操作设备、不构建 APK、不给发布/全集结论。

**前序关系（FACT）**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/ 已有 2026-11-06 04:05–04:51 的另一 root session 完整交付（171 文件，TEMP 已清理）。按派发「若已有交付用唯一新子目录，不覆盖」，本轮输出到该目录下唯一新子目录 run2-20261106-0525/；前序 scripts/patches/tests 仅作参考输入复制到本任务根（记录哈希与精确路径适配差异），不直接执行旧路径脚本，不覆写旧证据。

## 步骤与每步验收判据

| # | 动作 | 判据（可复核） |
|---|---|---|
| 1 | 输入核验/解包/快照：TEMP env、双仓 HEAD、candidate-source.zip、pi.tgz/npm.tgz/engine_manifest、官方 pi-official.tgz、esbuild/tsc 入口 | zip SHA=7deca59b…9659、427334154 B、622 成员、无绝对/.. /链接、testzip 通过；pi/npm/manifest 三哈希匹配；官方源码 1015146c…aea3；shipped bundle 82 成员哈希快照落 checks/baseline-files.json；4+2 原样快照落 originals/ |
| 2 | 红例（未修 shipped asset16 bundle，e79626f2…） | 工具执行 0 次、faux 2 次、tool_execution_end.isError=true、错误含 expected >= 10；原始帧固化 |
| 3 | 未修基线重建（官方 build-current-runtime-bundle.mjs） | 重建 82/82 与 shipped 逐字节一致；cli.js SHA=e79626f2…；metafile 输入数记录 |
| 4 | 窄补丁：runtime 2 模块 + 官方源码 4 文件（类型/validate/两投影） | git apply --check 与 apply 通过；后像记录 before/after SHA；无新运行依赖；无全局注册 API/缓存框架 |
| 5 | 修后重建 | 8 个 bundle 成员变化、5 旧 chunk 名→5 新名；43 个 pi-schema 输入与基线一致；4 个本地修改模块哈希不变；cli launcher SHA 仍 e79626f2… |
| 6 | 绿例（真实 rebuilt dist/bundle/cli.js）：原 1/2/3 文档可达、有效/无效对照、coercion 42、unresolvedRefs 拒绝、无 schemaDocuments 旧工具、同 parameters/不同 registry 连续/交错/更新 | 12 工具/13 faux 调用；带 registry 预期工具恰执行 1 次、无效 0 次；原 expected 不改；provider 请求体不含 schemaDocuments/本地文档标记 |
| 7 | 模块级：缓存隔离/不串校验/不修改原对象/两投影保留/legacy 路径/泄漏 | 直调 patched 模块断言全过 |
| 8 | 类型与回归：tsc 严格样例（ai exit 0；coding-agent baseline 5 个 schemaDocuments 错误→修后 0 新增 0）、原 11 schema CLI、六包加载、ask/todo/dialogs、powerline 矩阵 | 各自原判据全过；失败分列不合并；红例保留 |
| 9 | 汇编交付/双读/清理：patches、after-images、bundles、INPUTS/CHANGED_FILES/OPERATIONS/REPORT/OPEN-ITEMS/SHA256（不自包含）、DS5 接入清单 | 交付目录全文件 SHA256 双读一致；TEMP 清理前全部产物已耐久化并核验；无设备/APK/发布声明 |

## 假设与边界

- **ASSUMPTION**：官方 build-current-runtime-bundle.mjs + F:/Pi/node_modules/esbuild 0.28.2 对该运行树可确定性重建；若基线不是 82/82，先解释差异再决定后续。
- **ASSUMPTION**：前序交付的 2 个 patch 与 SCHEMA-DECISION.md 一致；本轮将其作为候选补丁在自己树内重放，并以自己的 apply/diff/构建/测试输出为准（不引用前序结论本身）。
- **UNKNOWN**：模型思考档位在本入口不可见；不伪称 high。动态 MCP 标准文档输入、shipped d.ts、App 完整门与设备证据不在本轮范围。
- **边界**：不新增全局 registerSchemaDocuments API、不私造 MCP 字段、不远程取 schema、不改 pi-schema/formats 策略、不加复杂多级缓存；不操作设备、不构建正式 APK、不写共享 App、不提交仓库。
