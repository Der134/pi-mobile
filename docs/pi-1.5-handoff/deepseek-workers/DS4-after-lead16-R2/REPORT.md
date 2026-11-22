# DS4-after-lead16-R2 — 真实 SDK / 具区分力 registry / 类型分层 / 构建预检 补证轮

**分类**：每条实质结论标 FACT / INFERENCE / ASSUMPTION / UNKNOWN；FACT 带本轮原始文件或命令。
**范围**：本轮是 R1 run2 交付（F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525，210 行清单）被 leader 条件接收后的补证/返工轮。**不新增产品运行字节**，不重做六包调查，不操作设备，不构建 APK，不做发布/全集/schema 全通过声明。
**对 R1 文档口径的更正（FACT）**：R1 的 FINAL-CHECKS tscPass 与 REPORT 相关表述按 DS4-CORRECTIONS.json 更正：严格 ai 样例通过、同离线环境 coding-agent delta 通过，但完整 coding-agent tsc 未通过；R1 bundle 中 JSON 展开的四工具不能证明共享 parameters 身份——本轮新增真实 SDK 对象图证据，而不是改写 R1 结论。

## 0. 结论摘要

- **FACT**：真实 SDK 入口已打通并红→绿。未修资产16 bundle 上 createAgentSession({customTools}) 丢弃 schemaDocuments，case 3 被旧路径拒绝（executions 0，error expected >= 10），见 checks/SDK-CUSTOMTOOLS-RED.json；修补后实际 bundle 上同一 SDK 入口 10 工具/14 次工具调用全部按 expected 执行（有效恰 1 次、无效 0 次，共 7 次执行），coercion 42、unresolvedRefs 拒绝、legacy 回归、共享 parameters 身份、registry 原地更新（text 拒绝、7 为 number）、provider 声明不含本地元数据均通过，见 checks/SDK-CUSTOMTOOLS.json。
- **FACT**：AgentTool override 路径已打通。bundle 导出的 AgentSession + baseToolsOverride 经 createToolDefinitionFromAgentTool（反向投影）→ wrapToolDefinition（正向投影）→ agent loop 校验/执行：override_ok 有效恰执行 1 次、override_bad 无效 0 次，参数对象与 docs 对象身份保持，provider 声明仅 name/description/parameters，见 checks/SDK-AGENTTOOL-OVERRIDE.json。
- **FACT**：具区分力的 registry 更新测试已补，并对旧缓存实现建立会失败的红例：原始未修模块对 registry 用例 unresolved 拒绝（产品红）；模拟旧参数缓存（patched 源去掉 cache-bypass 的对照实现）在共享 parameters/不同 registry 下错误接受 text、更新后仍接受 text、替换 registry 被忽略（三红）；修补后模块三项全绿（更新后 text 拒绝、7 接受且值类型 number），原对象未被修改，见 checks/MODULE-REGISTRY-DISCRIMINATION.json。
- **FACT**：原九反例 expected 与编号保持不变，逐项标明真实消费者机制：case 3 有真实 SDK 文档可达红→绿；case 1/2 结果一致但机制是 pi-ai 无条件显式 formats，自定义 metaschema registry 机制未证明；其余行仅保留包级继承证据/UNKNOWN。134 表未改，见 checks/ORIGINAL-NINE-MECHANISM.json、checks/NINE-PACKAGE-LEVEL.json。
- **FACT**：类型口径已分层并更正：ai 严格样例通过（exit 0）；coding-agent 同离线环境 baseline 96 错 → 修后 91 错（移除 5 个 schemaDocuments 错误、新增 0）；剩余 91 = 87 个 TS2307 + 4 个其他（auth-storage TS2722、auth-storage TS2322、find.ts TS2694 PlatformPath、child-process.ts TS7016 cross-spawn）。**完整 coding-agent tsc 未通过，不声称通过。** 六文件已复制并给出绝对引用/输入哈希，见 checks/TSC-SUMMARY.json、tests/typecheck/。
- **FACT**：构建预检与成员实核：12 个必需输入先预检存在再启动有 rmSync 的官方构建；基线重建 82/82 与资产16逐字节一致；修后重建实际 82 成员、8 changed/5 removed/5 added、43 个 pi-schema 输入与 4 个本地模块不变；且 R2 独立重建 82 个成员哈希与接收的 R1 bundle archive 全部一致（跨轮可复现），见 checks/PREFLIGHT.json、BASELINE-BUILD.json、PATCHED-BUILD.json、BUNDLE-IDENTITY-R1.json。
- **FACT**：R2 无新增运行字节：接收的 R1 两份补丁（4fc5d6dc…、631391a7…）与 bundle archive（ddbd6a22…，2,197,399 B，82 成员）哈希不变；R2 只新增证据、测试、构建归档和文档。DS5 仍按统一新 assetVersion（>16）接入并跑完整 App 门。
- **UNKNOWN**：完整 coding-agent tsc、可分发 typed SDK 声明（资产16 无 d.ts，本轮未产出声明产物）、App 完整门、设备、动态 MCP 标准文档输入、case 1/2 的 metaschema 机制、134 表其余行外部条件仍缺各自证据（OPEN-ITEMS.json）。

## 1. 输入、环境与接收核验

**FACT｜本包入口与环境**：D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/Run-DS4.cmd 启动所有命令；Verify-Environment.py PASS（TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，python/node/powershell 子进程同落点）。本轮任务根 D:/PiAndroidTemp/workspaces/DS4-R2-20261106-1105，交付目录 F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2。

**FACT｜固定输入**：candidate-source.zip 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659（427,334,154 B / 622 成员）；pi.tgz 0b38ddf1…c505；npm.tgz cb7359b4…2866；engine_manifest 31dfc95e…52a2（16/1.5.0）；官方源码 pi-official.tgz 1015146c…aea3（commit f9a26365…），见 checks/prep.json、INPUTS.json。

**FACT｜R1 接收核验**：本轮按 R1 的 SHA256.json 逐行复算 210 行，0 不匹配（R1 实际 213 文件 = 210 清单 + 3 元文件）；R1 父交付 tests/typecheck 六文件与 run2 记录哈希一致；复制为 received-r1/ 与 bundles/RECEIVED-PRODUCT-INPUTS.json，见 checks/RECEIVED-R1-VERIFY.json。

**FACT｜双仓**：root HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9（porcelain 2276 行）；app HEAD 7182ed947b97aba909dd39858d0ac0455b53262f（53 行）。本轮未改 app/、未提交任何仓库，只新增本交付目录。

## 2. 本轮七项返工/补证的关闭映射

| 返工项 | 本轮证据 | 状态 |
|---|---|---|
| 1 固定 run2 两补丁/bundle/43+4；不把无 d.ts 当旧回归；若声称 typed SDK 必须给声明产物 | 补丁与 bundle 哈希不变；R1 六文件复制+哈希+绝对引用；d.ts 与 typed SDK 明确 UNKNOWN | FACT：字节固定；typed SDK 未声称 |
| 2 真实 SDK createAgentSession customTools 与 AgentTool override | SDK 绿/红/override 三份 checks，真实 bundle 入口到校验器与执行 | FACT：绿；红例保留 |
| 3 修 registry-update coercion 碰撞；对旧缓存建红例；真实图身份 | 新判别探针：更新后 text 拒绝、7 为 number；旧缓存对照三红；真实 SDK 对象图身份保持 | FACT：通过（新增证据，不改接收文件） |
| 4 原 1/2 机制不能用结果撞；保留九反例 expected/对象包装；逐项标机制/继承/UNKNOWN | ORIGINAL-NINE-MECHANISM + NINE-PACKAGE-LEVEL + SDK case3 对照 | FACT：expected 不变，机制分离 |
| 5 REPORT/FINAL-CHECKS tsc 口径；87 TS2307 与其余 4 项分层；六文件可复跑 | TSC-SUMMARY 三层标签 + 错误分层 + 六文件复制/引用 | FACT：口径更正 |
| 6 归档官方构建入口+companion；先预检后 rmSync；按实际成员/旧5新5/43+4 核 | build/ 归档 + safe runner + PREFLIGHT + 实际成员核 + 跨轮哈希 | FACT：通过 |
| 7 补证与必要窄增量、真实 SDK 帧；无新字节不重打 APK；未闭项 UNKNOWN | 本轮无新运行字节；证据齐；UNKNOWN 保留 | FACT：按边界交付 |

## 3. 真实 SDK 入口证据

**FACT｜入口身份**：dist/bundle/index.js 的 createAgentSession / AgentSession / ModelRuntime / SessionManager / SettingsManager / DefaultResourceLoader；模型为本地 faux（经 ModelRuntime.registerProvider 注册，fake key，无网络/无真实供应商/无凭证）；agent loop、transcript 投影、validator、执行器均为本轮实际运行模块。

**FACT｜customTools 红（未修 bundle）**：pristine asset16 解包（cli launcher e79626f2…、wrapper 02fe785c…）上：createAgentSession({customTools}) 中 schemaDocuments 被投影丢弃（hasDocs false）、case 3 工具执行 0 次、调用被旧路径拒绝（expected >= 10）、provider 声明仍被剥离。checks/SDK-CUSTOMTOOLS-RED.json。

**FACT｜customTools 绿（修补后重建 bundle）**：10 工具/14 次工具调用：有效工具恰执行 1 次（orig_vocab、coerce、legacy_ok、shared_a、shared_b 各 1；update_tool 2），无效工具 0 次（7 次拒绝），共 7 次执行；coercion 42 为 number；unresolvedRefs 拒绝；无 schemaDocuments 旧工具回归；共享 parameters 对象身份在两个 wrapped AgentTool 中保持；registry 原地更新后 text 拒绝、7 接受且值类型 number；provider 可见声明 10 条均为 description/name/parameters，本地标记不存在；参数/registry 原值未被校验修改。checks/SDK-CUSTOMTOOLS.json（21/21 断言）。

**FACT｜AgentTool override**：AgentSession + baseToolsOverride（AgentTool 携带 schemaDocuments）：反向投影→正向投影→agent loop 校验/执行；override_ok 有效恰 1 次、override_bad 无效 0 次；参数与 docs 身份保持；provider 声明 2 条均剥离；见 checks/SDK-AGENTTOOL-OVERRIDE.json（9/9 断言）。

## 4. registry 更新与旧缓存红例（模块层）

**FACT｜判别输入**（checks/MODULE-REGISTRY-DISCRIMINATION.json）：
- 共享 parameters/不同 registry：修补后 shared_b 对 text 拒绝（旧 string 缓存会错误接受）、number 5 接受且值类型 number；交错调用不串。
- 更新后：text 必须拒绝（旧缓存会接受）、7 必须接受且值类型为 number（旧缓存返回 string）。
- 替换：同一 parameters 对象换新 registry 对象时，修补后按新 registry 校验；旧缓存忽略替换。
- 原对象：parameters 与两份 docs 在调用后 JSON 相等且身份未变。
- 红例对照：原始未修模块对 registry 用例全部 unresolved 拒绝（产品红）；模拟旧参数缓存（patched 源去掉 cache-bypass 的对照实现，文件哈希记录）三项均错误通过（共享串值、更新被忽略、替换被忽略）。
**FACT｜生效实现**：本轮运行模块 validation.js 哈希 2e7eac3b…，原始模块 5d26e3a8…；缓存分支在显式 registry 时不读写 WeakMap。

## 5. 原九反例机制（不替代、不改表）

**FACT**（checks/ORIGINAL-NINE-MECHANISM.json）：9 行 originalId/originalName/originalExpected 原样保留；runtime-suite 9 条 watched expected=actual 且与 originalExpected 一致；包级三例（1/2/3）在 pi-schema + 显式 registry 下 3/3 符合 expected。
- case 3：真实 SDK 文档可达（红→绿）作为消费者机制证据。
- case 1/2：消费者结果与 expected 一致，但机制是 pi-ai 无条件显式 formats；自定义 metaschema registry 机制未证明（不把结果碰撞当机制可达）。
- 其余行：仅包级继承/相关 adapted CLI 覆盖；原消费者输入机制 UNKNOWN。
- 134 行编号/owner/status 未改；未全局关闭 formats、未引入远程取 schema。

## 6. 类型证据（准确分层）

**FACT**（checks/TSC-SUMMARY.json）：
- ai 严格样例：exit 0、无错误（含 @ts-expect-error 负断言）。
- coding-agent：同离线环境 baseline 96 错 → patched 91 错；移除 5 个 schemaDocuments 错误、新增 0。
- 剩余 91 分层：87 个 TS2307（离线 tarball 缺生成型 provider 数据/部分 @types）+ 4 个其他：auth-storage.ts TS2722、auth-storage.ts TS2322、find.ts TS2694 PlatformPath、child-process.ts TS7016 cross-spawn。
- 标签：aiStrictSamplePassed=true；codingAgentSameEnvironmentDeltaPassed=true；fullCodingAgentTscPassed=false。
- 六文件（package.json、sample-ai.ts、sample-coding-agent.ts、tsconfig-ai.json、tsconfig-coding-agent.json、tsconfig.base.json）已复制到 tests/typecheck/，记录哈希、来源耐久路径、官方源码 tar 哈希/commit 与命令；配置使用相对 ../src-official/<commit>，解包官方源码后即可单独复跑。
- 资产16 本无 d.ts：不把未新增 d.ts 称为旧声明回归；若需可分发 typed SDK，须另交声明产物与严格消费证据，本轮未声称。

## 7. 构建预检、成员实核与跨轮一致性

**FACT**：build/ 归档官方 build-current-runtime-bundle.mjs（14eb4c83…）与必需 companion official-oauth-load.ts（8417cf2d…），并提供 run-safe-build.py：先核 12 个必需输入存在并记录哈希，再启动有 rmSync 的官方构建；缺少任一输入拒绝启动。checks/PREFLIGHT.json（12/12 存在）记录本轮预检。
**FACT**：基线重建 82/82 与资产16 shipped 逐字节一致（cli e79626f2…，metafile 输入 2759，pi-schema 输入 43）。修后重建实际：82 成员；changed 8（5 个新 chunk 名 + cli-runtime.js/index.js/rpc-entry.js）；removed 5（旧 chunk 名）；added 5；43 个 pi-schema 输入路径与哈希不变；4 个本地模块（auth-storage/package-manager/settings-manager/mcp config）不变；cli launcher 不变。见 checks/BASELINE-BUILD.json、PATCHED-BUILD.json。
**FACT**：R2 独立重建的 82 个成员哈希与接收的 R1 bundle archive 全部相同（跨轮可复现），见 checks/BUNDLE-IDENTITY-R1.json。

## 8. 回归

**FACT**：11/11 固定 schema CLI 用例在 R2 重建 bundle 上通过（allPass true、11 cases、fauxCalls 2、stderr 空），见 checks/SCHEMA-MAIN-CLI-rebuilt.json 与 checks/SCHEMA-MAIN-CLI-R2.json。
**FACT**：六包加载、ask/todo/dialogs、powerline 矩阵沿用接收的 R1 帧（checks/RECEIVED-R1-VERIFY.json 复核其清单；R2 重建字节与 R1 archive 82/82 相同），本轮未重复声明为新执行。
**FACT**：11 项 CLI、SDK、模块、九机制与类型证据互不互相替代；未把 faux 当真实供应商。

## 9. 交付物与复现

- REPORT.md（本文件）、PLAN.md、ledger.tsv、INPUTS.json、CHANGED_FILES.json、OPEN-ITEMS.json、OPERATIONS.jsonl、SHA256.json、DELIVERY-VALIDATION.json、FINAL-CHECKS.json、CLEANUP.json、TEMP.json、root-status-before.txt、app-status-before.txt、DS5-NARROW-INCREMENT.md。
- patches/（接收的两份产品补丁，哈希不变）；bundles/（接收的 82 成员 bundle archive + RECEIVED-PRODUCT-INPUTS.json）；build/（官方构建入口+companion+safe runner+PREFLIGHT+BUILD-INPUTS）。
- checks/：SDK-CUSTOMTOOLS（绿）、SDK-CUSTOMTOOLS-RED、SDK-AGENTTOOL-OVERRIDE、MODULE-REGISTRY-DISCRIMINATION、ORIGINAL-NINE-MECHANISM、NINE-PACKAGE-LEVEL、TSC-SUMMARY、PREFLIGHT、BASELINE-BUILD、PATCH-APPLY、PATCHED-BUILD、BUNDLE-IDENTITY-R1、RECEIVED-R1-VERIFY、SCHEMA-MAIN-CLI-rebuilt/R2、PROBE-INDEX、fixtures/、logs/。
- scripts/（可复跑探针与 runner）；tests/（typecheck 六文件、schema CLI harness、探针副本）；received-r1/（接收的 R1 报告/清单/关键 checks 子集，便于本目录内交叉核对）。
- 复现要点：所有命令经本包 Run-DS4.cmd；OPERATIONS.jsonl 记 argv/cwd/exit/日志路径与哈希；不依赖已清理的 TEMP。

## 10. 边界与 UNKNOWN

- **UNKNOWN**：完整 coding-agent tsc（离线环境缺口）；可分发 typed SDK 声明（资产16 无 d.ts，本轮未产出）；App 完整门（DS5 装入新资产后执行）；设备证据（DS6）；assetVersion（DS5 统一 >16）；动态 MCP 标准文档输入；case 1/2 metaschema 机制；134 表其余行外部条件。
- **FACT｜不做**：未新增运行字节、未重打 APK、未操作设备、未提交仓库、未改接收的 R1 文件、未改 134 表、未全局关闭 formats、未远程取 schema。

## 11. 失败与可复用教训

1) **FACT**：SDK 探针最初把用户提示文本里的 schemaDocuments 字面量误当 provider 泄漏；provider 不泄漏应只按声明/请求体与唯一本地标记判定。
2) **FACT**：旧缓存红例不能直接用未修原模块证明“错误接受”，因为无 registry 时它会先 unresolved 拒绝；用 patched 源构造去掉 cache-bypass 的对照实现才能证明缓存碰撞语义（记录派生哈希）。
3) **FACT**：format 用例的 $schema 元 URI 合法出现在工具 parameters 中，不能当作泄漏标记；需用 docs 唯一标记。
4) **FACT**：Python 子进程路径需用 sys.executable，不能手写 F:/Programs/...；cwd 必须在启动子进程前存在。
5) **FACT**：R2 未新增产品字节是结论而非省略：真实 SDK 两条路径都被接收的两处投影覆盖，跨轮重建 82/82 哈希一致。

## 12. 给 leader/DS5 的结论

**FACT**：运行模块/源码链、82 成员 bundle、43+4 输入的接收范围在 R2 以真实 SDK、类型分层、九机制、预检与跨轮哈希补证后仍成立；本轮无新运行字节。**INFERENCE**：DS5 可继续把接收的 bundle+补丁作为条件接入输入，统一分配 assetVersion>16 并跑完整 App 门；typed SDK/MCP/完整 tsc 与设备证据保持 UNKNOWN，不能由本轮外推。
