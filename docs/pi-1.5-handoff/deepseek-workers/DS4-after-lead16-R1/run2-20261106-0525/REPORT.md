# DS4-after-lead16-R1 run2 — schemaDocuments 完整消费链（宿主独立复跑轮）

**分类**：每条实质结论标 FACT / INFERENCE / ASSUMPTION / UNKNOWN；FACT 带本轮原始文件或命令。
**范围**：只做 schema 消费者增量——让扩展/SDK 工具的可选本地元数据 schemaDocuments 真正到达实际 bundled 校验器。不重复已接收六包调查，不操作设备，不构建 APK，不做发布/全集兼容声明。
**前序关系（FACT）**：deepseek-workers/DS4-after-lead16-R1/ 已有 2026-11-06 04:05–04:51 另一 root session 的完整交付（171 文件，TEMP 已清理）。按派发「若已有交付用唯一新子目录，不覆盖」，本轮输出到 run2-20261106-0525/；前序 scripts/patches/tests 仅作参考输入复制到本任务根（精确路径适配差异见 checks/REUSE-ADAPTATIONS.json），未直接执行旧路径脚本，未覆写旧证据。本轮为独立解包、独立打补丁、独立重建 bundle、独立跑红/绿/类型/回归。

## 0. 结论摘要

- **FACT**：未修资产16 shipped bundle（cli launcher SHA256 e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774）上，带 schemaDocuments 的扩展工具仍被旧路径校验：原 suite case 3（no-validation vocabulary）被错误拒绝、工具执行 0 次。证据 checks/REGISTRY-RED.json（executions 0 / faux 2 / isError true / expected >= 10）。
- **FACT**：窄增量为 2 个运行模块 + 4 个官方源码文件：Tool.schemaDocuments 类型、validateToolArguments 显式 registry 分支（仅显式提供时传 schemas 并绕过 only-parameters WeakMap）、ToolDefinition 字段、两个显式投影（wrapToolDefinition / createToolDefinitionFromAgentTool）。补丁 SHA256：source 4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c、runtime 631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc；两份均 apply --check/apply 通过，且由本轮 originals→patched 重新生成与之一致（checks/PATCH-APPLY.json、checks/ASSEMBLY.json）。
- **FACT**：用 BUNDLE-V2 官方 build-current-runtime-bundle.mjs（+ official-oauth-load.ts companion，esbuild 0.28.2）重建隔离运行入口：未修基线重建与资产16 **82/82 文件逐字节一致**（cli e79626f2…，metafile 输入 2759，pi-schema 输入 43）；修后重建仅 8 个 bundle 成员变化、5 个旧 chunk 名被 5 个新名替代，43 个 pi-schema 输入与 4 个本地修改模块全部不变（checks/BASELINE-BUILD.json、PATCHED-BUILD.json、BUNDLE-INPUT-MAP.json）。
- **FACT**：在**重建后的真实 dist/bundle/cli.js** 上：原 1/2/3 文档可达用例、有效/无效对照、coercion 42、unresolvedRefs 拒绝、无 schemaDocuments 旧工具、同 parameters/不同 registry 的连续/交错/更新全部通过（12 工具、13 次 faux 调用、预期执行次数 1/0 精确成立），checks/REGISTRY-GREEN.json；模块级缓存/投影/不泄漏 7/7（checks/MODULE-CHECKS.json）。
- **FACT**：类型证据：tsc 6.0.3，pi-ai 严格样例 exit 0；coding-agent strict sample 在 baseline 报 5 个 schemaDocuments 不存在错误（96 错）→ 修后 91 错、schemaDocuments 0、新增 0（checks/TSC-SUMMARY.json）。
- **FACT**：定向回归：11/11 固定 schema CLI（真实 rebuilt bundle，checks/SCHEMA-MAIN-CLI-rebuilt.json）、六包加载 34 工具/44 命令、ask/todo/dialogs、powerline 矩阵（5 绿场景 exit0 + 2 原版红场景 exit1，pass=true）均通过；红例保留。
- **UNKNOWN**：App 完整门、设备、资产版本号、动态 MCP 标准文档输入、shipped d.ts、整仓 tsc 仍缺各自证据（OPEN-ITEMS.json）。本轮无设备/APK/发布结论。

## 1. 输入、环境与边界

**FACT｜共同源码基线**：FINAL16/candidate-source.zip 427,334,154 B / 622 成员 / SHA256 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659；testzip 通过、无绝对路径/../符号链接成员；解包到自建 D 盘任务根。来源 checks/prep.json、checks/INPUTS-VERIFY.json。

**FACT｜内部资产**：pi.tgz 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505（15,063,211 B）、npm.tgz cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866（51,181,628 B）、engine_manifest.json 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2 = {assetVersion:16, piVersion:1.5.0}；解包后 pi-apk = @earendil-works/pi-coding-agent 1.5.0，package bin = dist/bundle/cli.js。

**FACT｜官方源码**：C1-R4/archives/pi-official.tgz 1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3（10,425,575 B）/ commit f9a26365568127461c47a07a37dcb42c140a3ac5；解包为 src-official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5。

**FACT｜双仓（开工快照）**：root HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9（porcelain 2276 行，含根仓 scratch 未跟踪）；app HEAD 7182ed947b97aba909dd39858d0ac0455b53262f（53 行）。本轮未改 app/、未提交任何仓库；root 仓只新增本交付子目录。快照 root-status-before.txt、app-status-before.txt。

**FACT｜TEMP 所有权**：D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510，由本 worker 新建；每个新命令经 D:\PiAndroidDispatch\pi-1.5-final-20261106\Run-DS4.cmd（内部调用 AGENTS §5.8 的 Use-ProjectTemp.cmd）；开工 Verify-Environment.py PASS（TEMP/TMP/TMPDIR=D:\PiAndroidTemp\temp；python/node/powershell 子进程同落点）。收尾清理见 CLEANUP.json。

**FACT｜工具链**：node D:/Programs/nodejs/node.exe；esbuild F:/Pi/node_modules/esbuild 0.28.2（官方 bundle 构建输入，构建脚本参数）；tsc 6.0.3（D:/Programs/cursor/.../typescript/lib/_tsc.js）。离线类型环境 @types/node + 同源依赖树经目录联接 F:/Pi/node_modules（只读目标、未修改；仅 tsc harness 使用，不随交付运行），见 checks/TYPE-ENV.json。无新运行依赖。

**ASSUMPTION**：官方 build 脚本对解包运行树可确定性重建 → 已由基线 82/82 逐字节一致与两次修后重建一致验证，不再是假设。

## 2. 红例（真实未修 bundle）

**FACT**：使用原 probe schema/data/expected（原 suite case 3，对象包装 {value:{numberProperty:1}}、原子数据不变），仅把试验字段名改为拟议 schemaDocuments，在未修资产16 bundle 上执行（由交付 harness scripts/probe_red.py 在 pristine pi.tgz 重解包引擎上复跑，cli launcher e79626f2…）：

| 项 | 观察 |
|---|---|
| faux 调用次数 | 2 |
| 工具执行次数 | 0 |
| tool_execution_end.isError | true |
| 错误文本 | Validation failed for tool "probe_registry": - value.numberProperty: expected >= 10 |
| stderr | 空 |
| 结论 | 旧入口未把 registry 传给 compile；原 3 仍错拒，功能未通过 |

**FACT**：原始帧与 argv/exit 见 checks/REGISTRY-RED.json、REGISTRY-RED.stdout.jsonl、REGISTRY-RED.stderr；复跑命令见 checks/RED-RERUN-COMMANDS.json。
**INFERENCE**：该红例只证明「缺 registry 时原 3 错误拒绝」，不证明原 1/2 的 metaschema 机制可达；1/2 在 consumer 层与既有「无条件显式 formats」策略同结果，故不以结果碰撞冒充机制（见 §6）。

## 3. 消费链回源（同一 16 运行时）

**FACT**：实际链路与文件：

| 环节 | 运行时/源码位置 | 观察 |
|---|---|---|
| 扩展注册 | pi-apk/dist/core/extensions/loader.js registerTool | 保存 ToolDefinition 引用，不复制字段 |
| Extension 类型 | 源 packages/coding-agent/src/core/extensions/types.ts | ToolDefinition.parameters 之前无本地文档字段 |
| 正向投影 | dist/core/tools/tool-definition-wrapper.js wrapToolDefinition | 逐字段投影，新增字段默认被丢弃 |
| 反向投影 | 同文件 createToolDefinitionFromAgentTool | 同上；SDK overrides 重建 definition 用 |
| AgentTool | pi-agent-core dist types（源 packages/agent/src/types.ts） | AgentTool extends pi-ai Tool，参数 schema 在 Tool.parameters |
| validate 调用 | pi-agent-core/dist/agent-loop.js（validateToolArguments(tool, preparedToolCall)） | 只传 tool + call，无需改调用点 |
| compile | pi-ai/dist/utils/validation.js | 原 compile(schema,{formats,coerce,unresolvedRefs})，无 schemas |
| 缓存 | 同文件 WeakMap | 仅按 parameters 对象缓存 |
| pi-schema | 本地 patched 运行时 pi-schema/dist/{resolver,policies}.js | schemas 注册文档；$schema→$vocabulary 决定 validation/format 策略 |
| provider 投影 | pi-ai/dist/utils/transcript.js toToolDeclaration | 只保留 name/description/parameters/constrainedSampling |

**FACT**：本轮仅在上述 2 个运行模块与 4 个源码文件做窄改；未改 pi-schema、未改 formats 策略、未改 agent-loop 调用点。

## 4. 窄增量实现

**FACT**：两补丁内容（与 review 的 SCHEMA-DECISION.md 逐条一致）：
- pi-ai Tool 增加可选 schemaDocuments?: NonNullable<CompileOptions["schemas"]>（沿用既有 schema 映射类型，类型导入不增加运行依赖）。
- validateToolArguments 读取 tool.schemaDocuments；仅在 !== undefined 时 compile(..., {formats, coerce, unresolvedRefs:"reject", schemas}) 且不写/不读 WeakMap；无该字段完全走原路径与缓存。
- 扩展 ToolDefinition 增加同字段；两个显式投影双向保留；未加入模型声明与 provider 请求。

**FACT**：应用与可复现性：两份补丁在各自 pristine 副本上 git -c core.autocrlf=false apply --check/apply 均 exit 0；本轮 originals→patched 重新生成的 unified diff 与所用补丁逐字节一致；后像哈希记录于 checks/PATCH-APPLY.json 与 after-images/。

## 5. 真实 bundle 重建

**FACT｜基线（未修）重建**：用官方脚本对解包 pi-apk 重建 dist/bundle：82/82 文件与 shipped 资产16 逐字节一致（diffs=[]），cli launcher e79626f2…，metafile 输入 2759、pi-schema 输入 43，stdout：Built dist\bundle (82 files, 9.2 MiB)。证据 checks/BASELINE-BUILD.json 与 logs/build-baseline.stdout.txt。

**FACT｜修后重建**：应用 2 个运行模块补丁后重建：82 成员；changed=8（chunks/chunk-4XFXH5BV.js、chunks/chunk-O5CCM2IZ.js、chunks/chunk-YFTZOAZN.js、chunks/execute-YSMM3KQ2.js、chunks/virtual-modules-KUS5ZGMT.js、cli-runtime.js、index.js、rpc-entry.js）；removed=5（chunks/chunk-E33XPFWN.js、chunks/chunk-G23KJOTN.js、chunks/chunk-NLM6QUWZ.js、chunks/execute-XREECSN4.js、chunks/virtual-modules-WPLKW6OW.js）；43 个 pi-schema 输入路径与哈希不变；4 个 local-modification（auth-storage.js/package-manager.js/settings-manager.js/mcp/config.js）哈希不变；cli launcher SHA 仍 e79626f2…。每个变更成员到输入的映射（含被打补丁的 2 个模块）见 checks/BUNDLE-INPUT-MAP.json。
**FACT｜交付归档**：bundles/schema-documents-bundle-runtime.zip，SHA256 ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87，2,197,399 B，82 成员；zip testzip 通过、读回哈希与文件一致（checks/ASSEMBLY.json、bundles/BUNDLE-DELIVERY.json）。

## 6. 绿例（重建后真实 dist/bundle/cli.js）

**FACT**：checks/REGISTRY-GREEN.json：pass=true、failures=[]、13 次 faux 调用、stderr 空、exit 0。12 个工具逐一核对执行次数与 tool_execution_end：

| 工具 | 预期 | 实际执行 | 说明 |
|---|---|---|---|
| probe_vocabulary（原3 文档可达） | 1 | 1 | no-validation vocabs 被正确接受 |
| probe_format_valid | 1 | 1 | 有效 format 值通过 |
| probe_coerce | 1 | 1 | 字符串 "42" coerced 为数字 42（record coercedN=42） |
| probe_legacy | 1 | 1 | 无 schemaDocuments 旧工具照常 |
| probe_docs_a_valid / probe_docs_b_valid | 1 / 1 | 1 / 1 | 同 parameters、不同 registry 各自正确 |
| probe_format_false / probe_format_true（原1/原2 对照） | 0 | 0 | isError true |
| probe_unresolved | 0 | 0 | unresolvedRefs 拒绝且错误含 unresolved reference |
| probe_legacy_invalid | 0 | 0 | 旧工具非法值仍拒绝 |
| probe_docs_a_invalid / probe_docs_b_invalid | 0 / 0 | 0 / 0 | 交错不串校验 |

**FACT｜边界**：原 1/2 的 consumer 层结果与既有「pi-ai 显式传 formats」策略同结果，本轮不以结果碰撞宣称其 metaschema 机制可达；原 3 的 red→green 是本增量可达性的主证据。
**FACT｜provider 不泄漏**：模块级本地 fetch stub 捕获的请求体只含 description/name/parameters（toolsBytes 210，checks/MODULE-CHECKS.json providerRequest）。自定义扩展 provider 收到的进程内 transcript 携带本地字段（预期的本地元数据），内建 provider 构建器只投影 name/description/parameters；序列化 HTTP 请求已由 stub 验证。
**FACT｜参数隔离**：显式分支使用 structuredClone 后的参数，不修改 tool.parameters / schemaDocuments / 入参对象（模块检查）。

## 7. 缓存与投影（模块级）

**FACT**：checks/MODULE-CHECKS.json 7/7：
1) 交错 registry 不串校验；2) registry 更新在 parameters 不变时仍被观察到；3) 显式分支不修改 parameters/documents；4) 无 schemaDocuments 的 legacy 路径仍保留 unresolvedRefs 拒绝；5) legacy 与显式工具可共享一个 parameters 对象；6) wrapToolDefinition 保留 schemaDocuments 身份；7) provider 请求体不含 schemaDocuments 与本地文档标记。

## 8. 类型证据（tsc）

**FACT**：checks/TSC-SUMMARY.json：tsc 6.0.3；harness 配置零路径适配（相对 ../src-official 在本任务根自然成立）。
- pi-ai 严格样例：exit 0（含 @ts-expect-error 负断言：数字不是合法 schema 文档）。
- coding-agent：baseline 96 错（其中 5 个为 sample-coding-agent.ts 的 schemaDocuments 不存在：TS2353/TS2339）；patched 91 错、schemaDocuments 0、新增 0、sample errors 0；removed 恰好为那 5 条。其余错误为离线环境既存缺口（官方 tarball 省略生成型 provider 数据与部分 @types），基线/修后同源。
- 备注：本轮基线/修后错误总数 96/91（前序另一次环境为 108/103）；差异来自离线类型环境不同，不影响「仅移除 5 条、新增 0 条」的判据。

## 9. 定向回归（重建 bundle）

**FACT**：
- 11/11 固定 schema CLI 用例：allPass=true、exit 0、fauxCalls=2、raw Frames=97、stderr 空（checks/SCHEMA-MAIN-CLI-rebuilt.json、stdout.jsonl）。
- 六包加载：pass=true、exit 0、stderr 空、六包共 34 工具/44 命令（pi-web-access 0.46.0、rpiv-ask-user-question 2.15.0、rpiv-todo 2.15.0、pi-lens 4.4.8、pi-powerline-footer 0.22.0、pi-subagents 0.84.0）（checks/P2-six-load.json）。
- ask/todo/dialogs：ask、dialogs 两个子场景 exit 0，pass=true（checks/P8-ask-todo-dialogs.json）。
- powerline 矩阵：5 个绿场景 exit 0、2 个原版红场景 exit 1（按预期），pass=true、failedChecks=[]；red 对照仅以原版 index.ts（17a0223e…）替换同一 0.22.0 包树，green 的最终 index 为 ffb03250…（checks/P4-powerline-matrix.json、P4-run-exits.json、P4-RED-FIXTURE.json）。

## 10. 交付物与复现

**FACT｜目录**：本子目录 run2-20261106-0525/：
- REPORT.md（本文件）、PLAN.md、INPUTS.json、CHANGED_FILES.json、OPEN-ITEMS.json、OPERATIONS.jsonl、SHA256.json、DELIVERY-VALIDATION.json、FINAL-CHECKS.json、CLEANUP.json、TEMP.json、PLAN.md、ledger.tsv、root-status-before.txt、app-status-before.txt、DS5-NARROW-INCREMENT.md。
- patches/ 两份产品补丁；after-images/source（4）、after-images/runtime（2）、after-images/bundle（82）；bundles/schema-documents-bundle-runtime.zip + BUNDLE-DELIVERY.json。
- checks/：prep、baseline-files、BASELINE-BUILD、PATCH-APPLY、PATCHED-BUILD、BUNDLE-INPUT-MAP、REGISTRY-RED（+stdout/stderr）、REGISTRY-GREEN（+stdout/stderr）、MODULE-CHECKS、TSC-SUMMARY、TYPE-ENV、SCHEMA-MAIN-CLI-rebuilt（+stdout/stderr）、P2/P4/P8、P4-RED-FIXTURE、RED-RERUN-COMMANDS、INPUTS-VERIFY、REUSE-ADAPTATIONS、fixtures/、logs/（构建/tsc/CLI stdout/stderr + adapters/）。
- tests/：可复跑 harness（probe_red、probe_green、probe_modules、run_schema_cli、P2/P8/P4、cli-hook、fixtures）。
- scripts/：本轮交付 harness；scripts/extra/：本轮 executor 脚本（prep2、probe_red_baseline、restore_build_baseline、patched_build_only、adapt_reuse、run_schema_cli_step、setup_p4_original、tsc_step、copy_types、redo_red_evidence、finalize_part1、cleanup、seal）。

**FACT｜复现要点**：全部命令经 Run-DS4.cmd 启动；argv/cwd/exit/日志见 OPERATIONS.jsonl；产品补丁与 bundle archive 可直接供 DS5 合入。本目录不依赖已清理的 TEMP（清理前所有交付物已落盘并双读校验）。

## 11. 复用与适配（精确差异）

**FACT**：前序交付仅作参考输入；复制到本任务根后只做路径/env 替换，断言未改，逐文件 diff 归档于 checks/logs/adapters/（索引 checks/REUSE-ADAPTATIONS.json）。替换规则：前序 TEMP 根 basename → 本轮任务根 basename；前序交付目录 → 本轮子目录；probe_green.py 中指向不存在脚本的 provider_request_probe.py 注记 → 指向实际承担该证据的 probe_modules.mjs providerRequest stub（原因记录在 REUSE-ADAPTATIONS.json）。
**FACT**：额外环境补足（非产品）：bundle 重建需 official-oauth-load.ts companion（缺它时构建在 rmSync 后失败，已恢复并重跑）；tsc 需离线 @types/node/依赖树（目录联接 F:/Pi/node_modules，只读、同用于 baseline/patched）；pristine 红 harness 需从固定 pi.tgz 再解包一份引擎（不触碰已重建运行树）。

## 12. 边界与 UNKNOWN

- **UNKNOWN**：App 完整门（DS5 将新字节装入 App 后执行）、设备证据（DS6）、assetVersion 具体值（由 DS5 统一给高于16）、shipped d.ts、动态 MCP 标准文档输入、整仓 tsc 离线缺口、模型思考档位可见性。所缺证据与责任见 OPEN-ITEMS.json。
- **FACT｜不做**：未新增全局 registerSchemaDocuments API、未私造 MCP 字段、未远程取 schema、未改 pi-schema/formats 策略、未操作设备、未构建正式 APK、未提交仓库、未覆写前序交付或封存输入。

## 13. 本轮失败与可复用教训

1) **FACT**：官方 runtime bundle 构建脚本还依赖 scriptDir 下 official-oauth-load.ts；仅复制 .mjs 会在 rmSync(dist/bundle) 之后失败，误删 shipped bundle。教训：先读构建脚本全部输入再跑；shipped bundle 必须能从固定 pi.tgz 恢复（已用 tarfile 恢复并验证 82/82）。
2) **FACT**：P4 red 场景需要 C4-R1/main-task/powerline-index.before.ts（17a0223e…）；仅同一包树替换 index 才能证明 green 来自补丁。
3) **FACT**：前序复跑曾留下 bundle 缺失时的 stale 红证据（stderr 833B/stdout 2B）；本轮用 pristine 引擎重生成一致三件套（stderr 空）。
4) **FACT**：本机 Set-Content 默认写 UTF-16 导致证据读取失败；证据文本一律用 Python UTF-8 写。
5) **FACT**：根仓 git status 有 2276 行未跟踪，直接打印会淹没输出；证据只记计数与文件快照。

## 14. 收尾复盘（给 leader 的建议）

- **FACT**：本增量的最小接口与 SCHEMA-DECISION 一致，无需扩大范围；DS5 应整体替换 82 成员、保持 43 schema 输入与 4 本地模块、分配 assetVersion >16，再跑完整 App 门。
- **INFERENCE**：原 1/2 的 metaschema 机制在 consumer 层仍不可单独证明（与既有 formats 策略同结果）；若 leader 需要机制级证据，应另设受控 formats/registry 对照，不在本增量内改策略。
- **FACT**：前序交付未被修改；本轮交付独立、可复核、可复跑。
