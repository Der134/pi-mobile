# DS4-after-lead16-R1 — schemaDocuments 完整消费链（宿主实现轮）

**分类**：本报告每条实质结论标注 FACT / INFERENCE / ASSUMPTION / UNKNOWN；FACT 带原始来源文件或命令。  
**范围**：只做 schema 消费者增量——让扩展/SDK 工具的可选本地元数据 `schemaDocuments` 真正到达实际 bundled 校验器。不重复已接收的六包调查，不操作设备，不构建 APK，不给发布结论。

## 0. 结论摘要

- **FACT**：实际 `dist/bundle/cli.js` 上，未修代码对带 `schemaDocuments` 的扩展工具仍按旧路径校验——原 suite case 3（no-validation vocab）被错误拒绝、工具执行 0 次；红证据见 [REGISTRY-RED.json](checks/REGISTRY-RED.json)、原始帧 [REGISTRY-RED.stdout.jsonl](checks/REGISTRY-RED.stdout.jsonl)。
- **FACT**：窄增量为 4 个源码文件 + 2 个运行模块：`Tool.schemaDocuments` 类型、`validateToolArguments` 显式 registry 分支、`ToolDefinition.schemaDocuments`、两个显式投影（`wrapToolDefinition` / `createToolDefinitionFromAgentTool`）。源码 patch 见 [product-source-schema-documents.patch](patches/product-source-schema-documents.patch)（SHA256 `4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c`），运行模块 patch 见 [product-runtime-modules-schema-documents.patch](patches/product-runtime-modules-schema-documents.patch)（SHA256 `631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc`）。
- **FACT**：用 BUNDLE-V2 官方构建脚本重建隔离运行入口；未修基线重建与资产16 **82/82 文件逐字节一致**（cli.js `e79626f2…`），修后重建仅 8 个 bundle 成员变化、5 个旧 chunk 名被 5 个新名替代，43 个 pi-schema 补丁输入与 4 个本地修改模块全部保持不变。新 archive：`ddbd6a22…`（2,197,399 B，82 成员）。
- **FACT**：在**重建后真实 `dist/bundle/cli.js`** 上：原 case 1/2/3 的文档可达用例、有效/无效对照、coercion 42、unresolvedRefs 拒绝、无 `schemaDocuments` 旧工具、同 parameters/不同 registry 的连续/交错用例全部通过（12 个工具、13 次 faux 调用、预期执行次数 1/0 精确成立），见 [REGISTRY-GREEN.json](checks/REGISTRY-GREEN.json)。
- **FACT**：缓存隔离与两个投影用直调 patched 模块的测试覆盖（[MODULE-CHECKS.json](checks/MODULE-CHECKS.json)）；provider HTTP 请求体由本地 fetch stub 捕获，只含 `description/name/parameters`，无 `schemaDocuments` 或本地文档标记。
- **FACT**：类型证据：pi-ai 侧严格 `tsc` exit 0（含负断言 `@ts-expect-error`）；coding-agent 侧同一次编译在 baseline 出现 5 个 `schemaDocuments does not exist` 错误、修后恰好全部消失且新增 0 个（其余 103 个为离线环境既存缺口）。见 [TSC-SUMMARY.json](checks/TSC-SUMMARY.json)。
- **FACT**：定向回归：11/11 固定 schema CLI 用例、六包加载、ask/todo/dialogs、powerline 矩阵均通过；unfixed 红例保留。
- **UNKNOWN**：App 完整门、设备、资产版本号、动态 MCP 文档输入、shipped d.ts 等仍缺证据（[OPEN-ITEMS.json](OPEN-ITEMS.json)）。本轮**没有**设备/APK/发布结论。

## 1. 输入、边界与环境

**FACT｜共同源码基线**：`FINAL16/candidate-source.zip` 427,334,154 B / 622 成员 / SHA256 `7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`；`testzip` 通过、无绝对路径/.. /符号链接成员；解包到自建 D 盘 TEMP。来源：[checks/prep.json](checks/prep.json)。

**FACT｜内部资产**：`pi.tgz` `0b38ddf1…c505`（15,063,211 B）、`npm.tgz` `cb7359b4…2866`（51,181,628 B）、`engine_manifest.json` `31dfc95e…52a2` = `{"assetVersion":16,"piVersion":"1.5.0"}`；解包后 `pi-apk` = `@earendil-works/pi-coding-agent 1.5.0`，package bin = `dist/bundle/cli.js`。

**FACT｜官方源码**：`C1-R4/archives/pi-official.tgz` `1015146c…aea3`（10,425,575 B）/ commit `f9a26365568127461c47a07a37dcb42c140a3ac5`；解包后用于回源与 patch 基准。

**FACT｜双仓状态（开工前快照）**：root HEAD `69ec483749f2139a548b6e2de4df968ca04e81b9`（porcelain 2276 行，含本轮 docs 交付目录未跟踪项），app HEAD `7182ed947b97aba909dd39858d0ac0455b53262f`（53 行）。快照文件：[root-status-before.txt](root-status-before.txt)、[app-status-before.txt](app-status-before.txt)。本轮未改 app/、未提交任何仓库。

**FACT｜TEMP 所有权**：`D:\PiAndroidTemp\workspaces\pipocket-ds4-r1-20261106-b6ea8742`，由本 worker 新建；入口按 AGENTS.md §5.8 使用 `disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`（`TEMP/TMP/TMPDIR=D:\PiAndroidTemp\temp`）。未被自动审批拒绝的 C 盘初版 TEMP 已按“自有、解析后路径严格在系统 TEMP 内”核验后删除（22,573 files，目录消失）。

**FACT｜模型与工具**：会话模型 `auto/deepseek-v4.1-flash`；思考开关/档位在本入口不可见 ⇒ **UNKNOWN**，不伪称 high。可用本地文件/终端/Python/Node；未用图像能力（本任务无截图步骤）。

**ASSUMPTION**：BUNDLE-V2 的官方 build 脚本 + 本地 esbuild 0.28.2 能对该运行树做确定性重建。该假设已被基线重建 82/82 逐字节一致与修后二次重建一致所验证（见 §4）。

## 2. 红例复现（真实未修 bundle）

**FACT**：使用原 `probe-registry-main.py` 的 schema/data/expected（原 suite case 3，对象包装 `{value:{numberProperty:1}}`、原子数据不变），仅把试验字段名改为拟议 `schemaDocuments`，在**未修** `dist/bundle/cli.js`（SHA256 `e79626f2dd6f94aa45d30f3fa63cd84319a6eefcd150b353cfaf274366926774`，与 leader 复审红例同一 CLI 身份）上执行：

| 项 | 观察 |
|---|---|
| faux 调用次数 | 2 |
| 工具执行次数 | **0** |
| `tool_execution_end.isError` | true |
| 错误文本 | `Validation failed for tool "probe_registry": - value.numberProperty: expected >= 10` |
| 结论 | 旧入口未把 registry 传给 compile；原 3 仍错拒，功能未通过 |

**FACT**：原始帧与完整 argv/exit 见 [REGISTRY-RED.json](checks/REGISTRY-RED.json)、[REGISTRY-RED.stdout.jsonl](checks/REGISTRY-RED.stdout.jsonl)、[REGISTRY-RED.stderr](checks/REGISTRY-RED.stderr)（stderr 空）。  
**INFERENCE**：这一红例只证明“缺 registry 时原 3 错误拒绝”，**不**证明原 1/2 的 metaschema 机制可达；1/2 的 consumer 层结果与既有“无条件显式 formats”策略同结果，故本报告不用结果碰撞冒充机制（见 §6）。  
**FACT**：红例发生在重建前；基线重建成 82/82 同资产16 后，红例所绑定的 CLI 身份仍是同一 `e79626f2…`。

## 3. 消费链回源（同一 16 运行时）

**FACT**：实际链路与文件：

| 环节 | 运行时文件 / 位置 | 观察 |
|---|---|---|
| 扩展注册 | `pi-apk/dist/core/extensions/loader.js` `registerTool()`（第 235 行附近） | 保存 ToolDefinition 引用，不复制字段 |
| Extension 类型 | `pi-apk/dist/core/extensions/types.js` / 源码 `packages/coding-agent/src/core/extensions/types.ts:599` | `ToolDefinition.parameters` 之前无本地文档字段 |
| 正向投影 | `dist/core/tools/tool-definition-wrapper.js` `wrapToolDefinition`（原第 7 行位置） | 逐字段投影，新增字段被丢弃 |
| 反向投影 | 同文件 `createToolDefinitionFromAgentTool`（原第 30 行位置） | 同上；AgentSession 用它对 SDK overrides 重建 definition |
| AgentTool 类型 | `node_modules/@earendil-works/pi-agent-core/dist/types.d.ts`（源 `packages/agent/src/types.ts:469`） | `AgentTool extends Tool`（pi-ai），参数 schema 在 `Tool.parameters` |
| prepareArguments | `pi-agent-core/dist/agent-loop.js:475-478` | 仅执行工具自带 shim，不注入 registry |
| validate | `pi-agent-core/dist/agent-loop.js:498` → `validateToolArguments(tool, preparedToolCall)` | 只传 tool + call |
| compile | `pi-ai/dist/utils/validation.js:12`（原） | `compile(schema,{formats,coerce:true,unresolvedRefs:"reject"})`，无 `schemas` |
| 缓存 | 同文件原第 4 行 | `WeakMap` 仅按 parameters 对象缓存 |
| pi-schema | 本地 patched 运行时 `pi-schema/dist/{resolver,policies}.js` | `schemas` 注册文档；`policies.js` 读 `$schema`→`$vocabulary` 决定 validation/format 策略 |
| provider 投影 | `pi-ai/dist/utils/transcript.js` `toToolDeclaration` | 只保留 `name/description/parameters/constrainedSampling`，本地字段不会进声明 |

**FACT**：`grep schemaDocuments` 在未修运行时为 0 命中；`pi-ai`/`pi-agent-core` 中无 `schemas:` 使用（仅 pi-schema 自身）。  
**FACT**：两个显式投影之外，`agent-session.ts` 的 `getAllTools()`（UI ToolInfo）与 `session-share.ts`（分享元数据）也挑字段，但它们是展示/导出面，不在校验链上；本轮不把本地文档塞进 UI 或分享数据（边界见 §8）。  
**INFERENCE**：只改 `validateToolArguments` 不够——字段必须先在两个投影处保留、并在类型上声明，否则 Agent 仍是旧对象。

## 4. 实现与构建

### 4.1 源码窄 patch（4 文件）

**FACT**（完整后像见 [after-images/source](after-images/source)，SHA256 见下）：

| 文件 | before → after |
|---|---|
| `packages/ai/src/types.ts` | `cf5c4507…9f75` → `29c0c7b6…6751` |
| `packages/ai/src/utils/validation.ts` | `78675918…67ad` → `27a097f4…6080` |
| `packages/coding-agent/src/core/extensions/types.ts` | `78cfd493…391b` → `a478e9d8…9735` |
| `packages/coding-agent/src/core/tools/tool-definition-wrapper.ts` | `dcc1e90f…7519` → `3f87a1dd…fcc1` |

- `Tool` 增加可选 `schemaDocuments?: NonNullable<CompileOptions["schemas"]>`——**使用 pi-schema 既有 schema 映射类型**，无新类型/新依赖；注释明确“本地校验元数据，不进模型声明与 provider 请求”。
- `validateToolArguments`：当且仅当 `tool.schemaDocuments !== undefined` 时，`compile` 传 `schemas` 并**绕过** WeakMap（每工具每调用编译）；无该字段路径逐字节保持原逻辑与缓存。
- `ToolDefinition` 增加 `schemaDocuments?: Tool["schemaDocuments"]`（Extension 注册面）。
- `wrapToolDefinition` 与 `createToolDefinitionFromAgentTool` 各补一行投影，保留同一对象身份。

**FACT**：两 patch 均在 pristine 副本上 `git -c core.autocrlf=false apply --check`（exit 0）→ `apply`（exit 0），结果与 patched 文件哈希一致（[ASSEMBLY.json](checks/ASSEMBLY.json) 的 `patches.*.allMatch=true`）。

### 4.2 运行模块窄 patch（2 文件）

**FACT**：

| 运行文件 | before → after |
|---|---|
| `node_modules/@earendil-works/pi-ai/dist/utils/validation.js` | `5d26e3a8…4e3f` → `2e7eac3b…8d97` |
| `dist/core/tools/tool-definition-wrapper.js` | `02fe785c…10c` → `683c063d…b970` |

两个模块均 `node --check` 通过。运行 patch 与源码 patch 语义一一对应，独立交付（DS5 若从官方源码构建，用源码 patch；若直接对资产16 运行树打补丁，用运行模块 patch）。

### 4.3 隔离重建（官方规则）

**FACT**：复制 BUNDLE-V2 的 `build-current-runtime-bundle.mjs` + `official-oauth-load.ts` 到自有目录（未改封存文件；脚本哈希见 [INPUTS.json](INPUTS.json)），以自有解包 pi-apk 为 repoRoot、`F:/Pi/node_modules/esbuild` 0.28.2 构建：

1. 基线重建（先恢复 pristine 两模块）：**82/82 文件哈希与资产16 完全一致**，`cli.js`=`e79626f2…`；stdout `Built dist\bundle (82 files, 9.2 MiB)`（[build-baseline.stdout.txt](checks/logs/build-baseline.stdout.txt)、[BASELINE-BUILD.json](checks/BASELINE-BUILD.json)）。
2. 修后重建：82 成员，**8 个变化**（2 个含 patch 模块的 chunk + 3 个入口 + 5 个因 chunk 改名而变化的引用文件；5 个旧 chunk 名移除、5 个新名加入）。新旧 cli.js 启动器不变（内容相同）；真正路由变化在 `cli-runtime.js`（`1b872d56…`→`2bc4d137…`）。
3. **43 个 pi-schema 输入哈希全部等于资产16**；4 个本地修改模块（auth-storage / package-manager / settings-manager / mcp config）哈希与 `pipocket-local-modifications.json` 完全一致（[PATCHED-BUILD.json](checks/PATCHED-BUILD.json)、[ASSEMBLY.json](checks/ASSEMBLY.json)）。
4. 再次重建（基线与修后各一次）仍逐字节一致 ⇒ 重建确定性成立（[rebuild-cycles.json](checks/logs/rebuild-cycles.json)）。

**FACT｜新 bundle 交付物**：[schema-documents-bundle-runtime.zip](bundles/schema-documents-bundle-runtime.zip) SHA256 `ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87` / 2,197,399 B / 82 成员；zip 读回逐成员哈希一致（[BUNDLE-DELIVERY.json](bundles/BUNDLE-DELIVERY.json)）。

**INFERENCE**：因为基线重建与资产16 逐字节相同，修后重建的差异可归因于两个 patch 模块及其导入链，而非构建环境漂移。

## 5. 绿色行为证据（重建后真实 bundle）

**FACT**：`dist/bundle/cli.js`（重建后）以扩展 `pi.registerTool` 注册 12 个受控工具，faux 固定 13 次响应；结果（[REGISTRY-GREEN.json](checks/REGISTRY-GREEN.json)）：

| 工具 | 用例 | 预期 | 实际 |
|---|---|---|---|
| probe_vocabulary | 原 case 3：no-validation vocab，invalid number 仍有效 | valid / 执行 1 | valid / 1，参数原样 `{value:{numberProperty:1}}` |
| probe_format_false / probe_format_true | 原 case 1/2 invalid ipv4 | invalid / 执行 0 | invalid / 0（见 §6 机制说明） |
| probe_format_valid | 同 metaschema 下 valid ipv4 | valid / 执行 1 | valid / 1 |
| probe_coerce | number schema，参数 `"42"` | 执行 1 且 coercion 42 | n=42（number） |
| probe_unresolved | schemaDocuments 非空但 `$ref` 未注册 | invalid / 执行 0 | 0，错误含 “unresolved reference” |
| probe_legacy / probe_legacy_invalid | 无 schemaDocuments 旧工具 | 1 / 0 | 1 / 0（旧行为） |
| probe_docs_a_valid / b_valid | 同一 parameters 对象、不同 registry | 各自 valid / 各 1 | 1 / 1，无串校验 |
| probe_docs_a_invalid / b_invalid | 同一 parameters 对象、故意跨 registry 非法 | 各自 invalid / 各 0 | 0 / 0 |

**FACT**：全程 13 次 faux 调用、stderr 空、exit 0；`pass=true`。  
**FACT｜provider 不泄漏**：独立测试对 pi-ai 的 `openai-completions` `streamSimple` 注入本地 fetch stub，捕获到真实请求 `POST http://127.0.0.1:9/v1/chat/completions`；请求内 `function` 键恰为 `description, name, parameters`，`schemaDocuments` 与文档体标记（`LOCAL-DOC-ONLY-MARKER`）均不出现，parameters 与原 schema 深度相等（[MODULE-CHECKS.json](checks/MODULE-CHECKS.json)）。  
**FACT｜缓存与投影**：直调 patched 模块的 7 项断言全部通过：交错/更新 registry 不串校验、参数与文档对象深度不变且身份不变、旧 unresolvedRefs 行为不变、`wrapToolDefinition`/`wrapToolDefinitions`/`createToolDefinitionFromAgentTool` 保留同一文档对象身份、无字段时不凭空生成。

## 6. 关于原 suite 1/2 的机制边界（不冒充）

**FACT**：consumer 侧 pi-ai 一直显式传 `formats`；pi-schema patched `policies.js` 的语义是“metaschema 声明 format-assertion vocabulary 时合并 builtin formats，否则使用调用方 formats”。因此 case 1/2 的 invalid ipv4 在“有/无 registry”两种情况下都会被同一条 formats 规则拒绝——**结果相同，不能证明 metaschema 被读取**。  
**FACT**：本轮用两个独立证据补足可达性，而不改既有 format 策略：① case 3 的 valid/invalid 差异只能由 registry 解释（无 registry 时 minimum 被强制）；② 包级 compile 探针在**不传 formats** 时，注册 format-assertion metaschema 会使 invalid 被拒、未注册时按 annotation 通过——证明文档确实被 policy 读取。  
**INFERENCE**：若未来要求 consumer 层按 metaschema 决定是否断言 format，需要修改 pi-ai 的无条件 `formats` 策略，这是 leader 已明确不在本轮的范围（SCHEMA-DECISION 第 6 条）。  
**UNKNOWN**：该更深策略是否需要做，缺 leader 决定（[OPEN-ITEMS.json](OPEN-ITEMS.json) `SCHEMA-FORMAT-CASES-1-2-MECHANISM`）。

## 7. 类型检查

**FACT**：使用本地 Cursor 自带 TypeScript 6.0.3（`_tsc.js`；仓库 devDependency 声明 7.0.2 但离线不可得，版本差异记录在案），tsconfig 等价仓库 `tsconfig.base.json`（strict / verbatimModuleSyntax / erasableSyntaxOnly / NodeNext / allowImportingTsExtensions / skipLibCheck / noEmit），workspace paths 指向官方源码 checkout：

- **FACT**：pi-ai 侧（`packages/ai/src/types.ts` + `utils/validation.ts` + 严格类型样例）：`tsc` **exit 0**；样例含 `@ts-expect-error` 负断言（文档值必须是 JSON schema，不能是数字），未被抑制即通过。
- **FACT**：coding-agent 侧（`extensions/types.ts` + `tool-definition-wrapper.ts` + 扩展类型样例）：baseline 108 错（含 5 个 `schemaDocuments does not exist on ToolDefinition/AgentTool`），修后 103 错（**恰好移除这 5 个，新增 0**，样例 0 错）；其余 103 个是离线环境既存缺口（tarball 未含 provider data JSON、缺 `@types/proper-lockfile`/`semver`/`cross-spawn`/`hosted-git-info`、`@types/node` 26 与仓库 pin 22 的 `path.PlatformPath` 差异），baseline/patched 两侧完全相同。
- **UNKNOWN**：完整仓库 `tsc` 在离线环境不可得（[OPEN-ITEMS.json](OPEN-ITEMS.json) `SCHEMA-DOCS-REPO-TSC`）；不把“增量无新错”写成“全仓通过”。

**FACT**：类型样例与 tsconfig 已复制到 [tests/typecheck](tests/typecheck)，供 DS5/leader 复核。

## 8. 回归（重建后 bundle）

| 回归 | 结果 | 证据 |
|---|---|---|
| 原 11 项 schema CLI（BUNDLE-V2/SCHEMA-MAIN-CLI.json 同一组用例、同一 expected） | **11/11 pass**，faux 2 次，exit 0，network hook 无 DENIED | [SCHEMA-MAIN-CLI-rebuilt.json](checks/SCHEMA-MAIN-CLI-rebuilt.json) |
| 六扩展包加载/注册 | **pass**，六包版本不变（web-access 0.46.0 / ask 2.15.0 / todo 2.15.0 / lens 4.4.8 / powerline 0.22.0 / subagents 0.84.0），并集 34 tools / 44 commands | [P2-six-load.json](checks/P2-six-load.json) |
| ask/todo/dialogs | **pass**：ask 三种问答、todo 四步、四种 dialog、并发、600ms timeout、7 个 dialog 请求 | [P8-ask-todo-dialogs.json](checks/P8-ask-todo-dialogs.json) |
| powerline 矩阵 | **pass**：5 个绿场景 exit 0，2 个原版红场景 exit 1（红例为受控原 index.ts 替换，非产品修复） | [P4-powerline-matrix.json](checks/P4-powerline-matrix.json)、[P4-run-exits.json](checks/P4-run-exits.json) |
| SDK 注册路径 | 扩展注册→两投影→校验→执行由 green 探针覆盖；类型样例覆盖声明面 | 同上 |

**FACT**：所有 expected 均保持原值，未改、未删、未合并编号；红例（REGISTRY-RED、P4 两个 before 场景）保留原始退出码与帧。  
**FACT**：P8 首跑曾因夹具位置（`../ds4-dialog-probe.ts` 解析到 `TEMP/tools`，而夹具只复制到 `TEMP/tools/scenarios`）退出 1；把同一批夹具同时复制到 `TEMP/tools` 后通过。该失败属环境布置，不是产品缺陷，未改任何断言（详见 [OPERATIONS.jsonl](OPERATIONS.jsonl)）。

## 9. 未关闭项与边界（摘要）

完整列表见 [OPEN-ITEMS.json](OPEN-ITEMS.json)。要点：

- **UNKNOWN**：新引擎装入 App 后的完整门（analyze/logic/runtime/实际 CLI/设备）由 DS5/DS6 执行；本轮只证明宿主 JS 运行时与真实 bundle。
- **UNKNOWN**：资产版本由 DS5 统一给 >16；本轮**未改** `engine_manifest.json`、`pi.tgz`、`npm.tgz` 任何字节。
- **UNKNOWN**：扩展自定义 in-process provider 会看到 transcript 中 `toolsAdded` 的本地字段；内置 provider 的序列化请求不会。是否要把自定义 provider 也隔离，是新契约决策。
- **ACCEPTED BOUNDARY**：动态 MCP 仍无标准文档输入；未加远程取 schema、未加新 MCP 字段、未加 App UI。
- **UNKNOWN**：显式 registry 分支每次校验编译一次（无新缓存框架，按决定）；性能未测。
- **UNKNOWN**：pi.tgz 未 ship `.d.ts`，扩展作者对已安装包编译看不到新字段；源码/声明已补，若要“可分发类型”需 DS5 的打包决定。

## 10. 失败与复盘（供 leader）

**FACT｜本轮失败/返工**：
1. P8 首跑失败：夹具相对路径解析位置错误（环境布置，非产品）；修复方式为同一批夹具复制到两个目录，断言未改。
2. assembly 首跑失败：本地修改清单键含 `pi-apk/` 前缀导致路径拼接错误；修正后重跑，patch 与 archive 已在前一次写出但哈希在重跑中重新校验。
3. C 盘初版 TEMP（prep 首跑）因脚本输出目录 bug 建在 C 盘，已按“自有+路径严格在系统 TEMP 内”删除 22,573 文件后改在 D 盘；删除过程未被审批拒绝。
4. 离线环境完整仓库 tsc 不可得（缺生成 JSON 与 @types），改用 baseline/patched 错误集差分 + pi-ai 侧严格 clean 的证据组合；不把它写成全仓通过。

**INFERENCE｜可复用教训**：
- 验证“字段是否到达消费者”必须在**未修 bundle**上先复现红，再重建真实 bundle 复绿；只看 unbundled/shim 会重犯原 P10 的覆盖错。
- 重建类实验先做**基线字节一致性**，再做增量；这是把“构建环境漂移”和“补丁效果”分开的最低成本手段。
- 相对路径夹具进入临时树时，要按夹具自身的 `import.meta.url` 校验落点，而不是假设复制目录。
- 缓存类修复要用“同一对象/不同 registry”的**行为差分**，而不是只看一次调用结果。

## 11. 交付物清单

- 报告/元数据：[REPORT.md](REPORT.md)、[PLAN.md](PLAN.md)、[INPUTS.json](INPUTS.json)、[CHANGED_FILES.json](CHANGED_FILES.json)、[OPERATIONS.jsonl](OPERATIONS.jsonl)、[OPEN-ITEMS.json](OPEN-ITEMS.json)、[SHA256.json](SHA256.json)
- 产品补丁：[product-source-schema-documents.patch](patches/product-source-schema-documents.patch)、[product-runtime-modules-schema-documents.patch](patches/product-runtime-modules-schema-documents.patch)
- 后像：[after-images/source](after-images/source)、[after-images/runtime](after-images/runtime)、[after-images/bundle](after-images/bundle)
- 新运行入口：[schema-documents-bundle-runtime.zip](bundles/schema-documents-bundle-runtime.zip) + [BUNDLE-DELIVERY.json](bundles/BUNDLE-DELIVERY.json)
- 证据：[checks](checks)（红/绿帧、构建记录、类型日志、回归结果）；可执行测试：[tests](tests)
- DS5 接入：[DS5-NARROW-INCREMENT.md](DS5-NARROW-INCREMENT.md)

## 12. 收尾与 TEMP 清理

**FACT**：交付物全部耐久化到本目录并通过双读哈希后，才删除自有 TEMP。清理对象 `D:\PiAndroidTemp\workspaces\pipocket-ds4-r1-20261106-b6ea8742`：删除前 25,886 个文件 / 893,337,034 B（0.832 GiB）；使用原生 PowerShell `Remove-Item -LiteralPath -Recurse -Force`，删除前核验 `GetFullPath` 相等、父目录为 `D:\PiAndroidTemp\workspaces\`、路径无 `..`；exit 0、目录消失、无自动审批拒绝、未触碰旧被拒/未知归属目录（[CLEANUP.json](CLEANUP.json)）。

**FACT**：系统 TEMP 与项目 TEMP 中本任务前缀（`pipocket-ds4-r1*` / `schema-main-cli*` / `registry-*`）复读为 0 残留；`D:\PiAndroidTemp\workspaces` 复读为空。本交付不依赖 TEMP 中任何文件：重新读取 [bundles/schema-documents-bundle-runtime.zip](bundles/schema-documents-bundle-runtime.zip) 验证 82 成员、`cli.js`=`e79626f2…`、`cli-runtime.js`=`2bc4d137…`。

**FACT**：最终双仓状态与本轮开始时一致：app HEAD `7182ed947b97aba909dd39858d0ac0455b53262f`（porcelain 53 行，未改产品文件），root HEAD `69ec483749f2139a548b6e2de4df968ca04e81b9`（新增内容仅为本交付目录这一未跟踪项）。本轮 0 条设备命令、0 安装、0 截屏。

**FACT｜设备结论**：本轮 0 条手机/平板/模拟器命令，0 安装、0 前台切换、0 截图；四层（本地/模拟器/手机/平板）中只有**宿主机本地**有证据，其余三层均未执行，不得外推。
