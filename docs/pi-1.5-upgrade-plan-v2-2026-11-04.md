# PiPocket 追随 pi 1.5.0：升级计划 v2

日期：2026-11-04。本文**取代** [v1（15:55 版）](pi-1.5-upgrade-worker-plan-2026-11-04.md)，v1 原文保留不改。拍板依据：用户 2026-11-04 对 O1–O6 的答复；修订依据：[独立审查](pi-1.5-upgrade-worker-plan-review-2026-11-04.md)、[W0 审计（R1–R4 补正后）](pi-1.3-to-1.5-audit-2026-11-04.md)、[W0 审查](pi-1.3-to-1.5-audit-review-2026-11-04.md)。

## 0. 拍板记录与 v2 相对 v1 的变化

| 编号 | 用户拍板 | 对计划的影响 |
|---|---|---|
| O1 | **文档只读预览**（不把内容发给模型） | 期二只做 App 内阅读；**不改 `attach.dart` 的"PDF/Office 拒绝"**，不接 `prompt.images`/`prompt.message`；W7 选型排除"引擎侧解析送模型"路线 |
| O2 | **让桌面这 6 个包在手机可用；必要时允许重构** | 期一新增"扩展矩阵 + 宿主重构 + 逐包适配"三个工作包（W1/W4/W5）；范围从"不破坏"改为"可加载、可调用、界面有落点"；允许改 App 侧与引擎侧（引擎侧改造单列决策点） |
| O3 | **拆两期** | 期一＝引擎+扩展（W0–W6）；期二＝文档只读（W7–W10）；两期各自独立发布、独立验收 |
| O4 | **允许覆盖安装，接受** | 本文显式授权：手机/平板覆盖安装，但必须过 `AGENTS.md` §5.3⑥ 安全门并保留回滚包；无设备时设备项记 UNVERIFIED |
| O5 | **1.5.0 风险自担** | 仍锁 1.5.0；W2 开工前复核 dist-tags；保留"回装旧 APK + 保留旧资产"的回滚路径；不因 1.5.0 新而无补丁阻塞 |
| O6 | 模型分工由用户解决 | v1 的"建议模型"列**删除**，改为"角色/能力要求" |

v2 另修 v1 的 5 个 P0 与主要 P1（见审查 §5）：W0 改为**消费审计**而非重做；每个 W 规定产出路径与交接；写作用域与并行改由文件所有权决定（§6）；W2 写死打包脚本位置并同步测试夹具；验收改为可机器判定的判据（§7）；补发布物、十文档回扫、真机纪律、MCP D23 例外。

## 1. 目标与非目标

**期一（引擎与扩展）目标**：内嵌引擎 1.3.0→**1.5.0**（assetVersion 递增）；桌面 6 个扩展在手机上达到 §3 定义的"可用"；会话/配置/工作区链路不回归；出一版可侧载 release APK。

**期二（文档只读）目标**：应用内只读查看 PDF、图片、TXT/Markdown；Office 文本抽取为**可选项**（W7 定）；不自动上传、不发送模型。

**非目标（两期都适用）**：
- 不把文档内容发给模型（O1）；
- 不升级/替换桌面上 6 个包的版本（除非 W1 证实必须且用户批准）；不替用户改 `C:\Users\12648\.pi`；
- 不打 AAB、不做 Play 上架（沿用 v1.4.4 的 AAB=N/A 决策）；
- 不新增与本期无关的 UI/功能（每 W 的"非目标"见 §4/§5）。

## 2. 输入与基线（派发前必须绑定）

| 输入 | 值（本文写作时） | 用法 |
|---|---|---|
| 计划 v1（不再执行） | 127 行 / sha256 `EFFC70E7…6AF7FF9` | 历史对照 |
| W0 审计（**权威输入**） | 801 行 / sha256 `E6CE837B0711FCFEC33900E3FD3C3B8F49E0CC784444873DAC3B5099A1C0CA4A`；含 §6a（L138–211）与 §12（L774–800） | W0/W2/W3 的唯一矩阵来源 |
| W0 审查 | 172 行 / `888BB34A…4D4F803` | R1–R4 要求已并入审计；W0 核对 |
| 独立审查 | [审查文档](pi-1.5-upgrade-worker-plan-review-2026-11-04.md) | 本计划的修订依据 |
| AGENTS.md | `A7794BF5…1C42F1` | 全部 W 必读 |
| 桌面 pi | 1.5.0（`F:\Pi\node_modules\@earendil-works\pi-coding-agent\package.json:3`；`~/.pi/agent/settings.json` `lastChangelogVersion=1.5.0`） | 参考环境 |
| 桌面扩展 | pi-web-access 0.46.0 / rpiv-ask-user-question 2.15.0 / rpiv-todo 2.15.0 / pi-lens 4.4.8 / pi-powerline-footer 0.22.0 / pi-subagents 0.84.0（+ 本地 `magpie.ts`） | W1 清单 |
| 官方资源 | `pi.dev/docs/latest`（1.5.0）、`pi.dev/packages`、`pi.dev/changelog`；包内 `docs/` 44 份；GitHub wiki **为空** | W0/W2/W3 |
| 设备现状 | 平板 v1.4.4/253、手机 v1.4.3/252（`PROJECT.md:17`）；本轮开始时无设备连接 | O4 |

**FACT（必须遵守）**：审计文件在 17:15–17:27 被另一个并发进程改写三次（`93C0565 → 300F20CD → E6CE837B`），**不是本计划团队**。任何 W 开工第一步都必须核对上表 sha256；变了先停手报 lead，不得混用两版矩阵。

## 3. 六包"在手机可用"的定义与实现分档

**定义（验收口径）**：包在手机 App 内安装/加载后，同时满足——
1. **能加载**：出现在 `get_commands`/工具表，或引擎日志有明确加载记录；
2. **能调用**：其工具/命令可被模型调用并返回结果（不要求每个子功能）；
3. **交互有落点**：阻塞式对话框（select/confirm/input/editor）有 App 界面；
4. **可视化有交代**：status/widget/footer 类在 App 有明确落点，或**明确降级提示**（不允许静默消失）；
5. **不崩**：加载与调用不得导致引擎崩溃/自愈循环。

**三档实现**：

| 档 | 含义 | 是否改代码 |
|---|---|---|
| T1 | 现状即可用（工具/对话框直接走 RPC） | 否 |
| T2 | App 宿主重构后可用（不改引擎） | 改 App 侧 |
| T3 | 需引擎侧改造或上游支持（**决策点，见 §10**） | 待定 |

**逐包判定（FACT 证据见审查 §4.3/§4.4，扩展证据 `_scratch/pi-1.5-plan-review-2026-11-04/extensions/findings.md`）**：

| 包 | 手机现状 | 目标档 | 需要的工作 | 验收 |
|---|---|---|---|---|
| pi-web-access | 工具走 RPC 可用；`/curator` 用了 `pi.exec("open"|"cmd")`，Android 无这些命令；widget 只在引擎页显示 | T1 + T2 | ① `/curator` 在 Android 降级为 App 内提示/禁用；② widget 落点按 T2 统一处理；③ 联网工具照常（网络出网在 App 侧不限制） | 工具调用成功；`/curator` 给出明确"Android 不支持该子命令"而不是静默失败 |
| rpiv-ask-user-question | 自带 RPC 回退（`rpc-fallback`），对话框走 select/input | T1 | 验证 select/confirm/input 三种回执；无代码 | 三个对话框各一次往返成功 |
| rpiv-todo | 工具/命令可用；overlay 是 terminal 型 | T1 + T2 | ① 工具/命令保留；② overlay 在 App 有落点（方案见 §10-2） | `/todos` 可用；overlay 要么显示要么明确提示 |
| pi-lens | **认证范围 `>=0.86.1 <1.5.0`（本机 4.4.8）**；依赖 `@ast-grep/cli` + `@ast-grep/napi`（npm 无 android 平台包）；有 `no-ast-grep` 开关可关辅助服务 | **T3** | 先实测：1.5.0 下加载 + `astGrep.enabled=false` 是否可用；不行则三选一（§10-1） | 有明确结论：可用（给证据）/ 降级可用 / 明确不兼容（给上游证据） |
| pi-powerline-footer | 立身 API `setFooter/setHeader/setEditorComponent/custom` 在 RPC 全 no-op；widget 为工厂函数形态被 pi 丢弃 | **T3** | 二选一（§10-2）：A 定义为"功能等价映射（App 已有模型/上下文/状态栏），包可加载但不出界面"；B 引擎侧补 RPC 转发（改内嵌引擎，需维护补丁） | 按选择给出验收：A 给"可加载 + 不崩 + App 信息面存在"；B 给 footer/header 帧与渲染截图 |
| pi-subagents | 工具走 RPC；子进程 spawn（`node:child_process`）在 Android 需验证（`PIPOCKET_NODE_BIN`/PATH shim 是否够） | T2/T3 | 验证一次真实 subagent 委派；不行则宿主注入 spawn 环境或降级为"建议桌面使用" | 一次委派成功（或明确失败原因） |
| （本地）`magpie.ts` | 桌面本地扩展，注册 2 个 provider | 不在手机范围 | 仅记录，不要求 | — |

> 说明：`pi-lens` 与 `pi-powerline-footer` 是"6 包可用"里唯一不能靠 App 宿主重构直接达成的两个；其余 4 个在 T1/T2 内可解。**不要为了凑"6/6"而静默跳过这两个**，W5 必须给出带证据的结论。

## 4. 期一工作包（W0–W6）

> 通用约定：每个 W 只写自己的产出目录 `F:\workspace\pi-upgrade-2026-11-04\handoff\<W>\`（**共享交接区，在副本之外**，所有 W 可读）；证据最终由 W6 复制到仓库 `_scratch/pi-1.5-upgrade-2026-11-04/`。每个 W 的提示词见 §11。

### W0 基线冻结与输入绑定（0.5 天）

**输入**：v1 计划、审计（当前 hash）、审查、桌面环境、两个仓库 HEAD。
**做**：① 记录根/pipocket HEAD 与工作树状态；② 核对审计 sha256 与行数（变了停手）；③ 产出 Delta 清单：a) 审计已覆盖、不重做的类别；b) 仍需运行证据的项（P-R/P-S/P-E/P-H/P-A/P-I/P-C/P-F）；c) v2 新增输入（12 包、1.4.0 单版本、官方无 Android 资产、settings 新键、MCP OAuth、六包版本）；d) 本机 pi 结构（F:\Pi 顶层 1.1.0 残留 vs 嵌套 1.5.0）。
**产出**：`W0-DELTA.md`。
**验收**：不重跑矩阵；每条引用可回源；W1/W2/W3 能直接按 Delta 开工。

### W1 六包运行时矩阵（1 天，可在副本外做）

**输入**：W0 Delta；桌面 `~/.pi/agent`（只读）；设备可用时优先真机。
**做**：① 桌面隔离实测：临时 `PI_CODING_AGENT_DIR`（系统临时目录，复制不移动）加载六包，记录加载日志、工具/命令表、对话框、版本兼容三态；② 手机实测：App 内 `pi install npm:<包>` 安装六包（**允许，O4**），逐包记录同上；③ 输出逐包矩阵（现状/目标档/证据/缺口）。
**非目标**：不升级包、不改桌面 `.pi`、不改 App 代码。**测试安装的六包属于用户可见配置**：W6 收尾时按 `AGENTS.md` §5.3⑦ 与用户确认「保留为用户配置」或「删除并复读空态」，二者选一留证，不得默默留下。
**产出**：`W1-EXTENSIONS.md`（含逐包证据与 §3 表更新）。
**验收**：7 个实例都有结论；pi-lens 有"加载成功/失败 + astGrep 开关"证据；设备结论与桌面结论分列。

### W2 引擎资产 1.5.0（1–2 天）

**输入**：W0 Delta；`_scratch/pi130-2026-10-20/tools/{assemble,closure,smoke130}.mjs`；`pipocket/docs/progress.md:2492-2497`；审计 §5 W3 清单。
**做**：① 只取 1.5.0（开工先 `npm view … dist-tags`，变了报 lead）；② 重跑 closure，对账 npm 树↔pi.tgz 成员，重点 pi-schema@1.5.0 / jiti 2.7.0 / quickjs-wasi 3.6.2 / photon-node 0.3.4 / typebox 1.3.27；③ 更新 `engine_manifest.json`（assetVersion+1、piVersion 1.5.0）与 `asset_bundle_test.dart` 夹具（`:33,55,67,80,99,195` 硬编码 1.3.0/v12）；④ 隔离启动验证：`--version`、`get_state`、`get_commands`、会话恢复、扩展加载、退出清理；⑤ 保留旧资产与回滚路径。
**产出**：`W2-ENGINE.md` + tgz/hash/闭包清单。
**验收**：资产版本与实测一致；闭包 0 缺；旧会话可读；`dart analyze` 0；`run-logic-tests.ps1` 全绿（新基线要在报告里写实际数字）。

### W3 协议、配置与用量适配（1 天）

**输入**：W0 Delta、W2 可运行资产、审计 §6a/§12。
**做**：① **不再做 RPC 文档对照**（1.3↔1.5 四文档逐字节相同）；做 RPC 帧回归（P-R）与 `extensions.md`（pi-schema/TypeBox）、`tui.md`、`mcp.md`（OAuth `clientRegistration` auto/dcr/cimd）、`message-types.md`（responseModel）、settings 新键（`selfUpdateCommand`/`extensionChangelogVersions`）的适配核对；② pi-schema 强转（P-S/S2，用审计已跑样例）；③ MCP 配置写回不丢字段（P-C，D23 直写例外照旧）；④ pi-ai 直接消费者（pi-subagents 4 符号、pi-web-access `clampThinkingLevel`、rpiv-todo `StringEnum`）双路径验；⑤ 只改证实差异；不改 RPC 协议。
**产出**：`W3-PROTOCOL.md`（差异表 + 最小补丁 + 未验证项）。
**验收**：关键事件不丢、不串请求；旧会话/设置可读；无依据的差异不写代码。

### W4 扩展宿主重构（T2 部分，2–3 天）

**输入**：W1 矩阵、W3 结论。
**做**（只改 App 宿主，不改引擎）：① `widgetKey` 语义（当前以 placement 为键会互相覆盖，`extension_ui.dart:165-170,188-193`）；② `setWidget` **工厂函数形态**支持（1.5.0 RPC 只转字符串数组，工厂被丢弃——App 侧要明确"收到字符串数组才渲染"并在丢弃时给提示）；③ `set_editor_text` 落地到输入框（当前只存不消费，`:129,197,222`）；④ 多扩展 widget/status 隔离与清理；⑤ 扩展命令/工具表在 App 的展示（`get_commands` 已有）；⑥ 统一"降级提示"组件（用于 T3 项，不静默）。
**非目标**：不改 `engine_service.dart` 协议层（归 W3）；不改 RPC 协议；不改六包源码。
**产出**：`W4-HOST.md` + 组件/测试清单。
**验收**：每个 T2 项有前后对比截图/单测；多扩展并发不互相覆盖；降级提示可见。

### W5 六包逐包适配（2–3 天，依赖 W4）

**输入**：W1 矩阵、W4 宿主。
**做**：按 §3 表逐包落地：pi-web-access（`/curator` 降级）、rpiv-ask（回执）、rpiv-todo（overlay 落点）、pi-lens（T3 实测 + 结论）、powerline（按 §10-2 选择）、subagents（spawn 验证）。每包一条"证据链"：加载证据→调用证据→界面证据/降级提示。
**产出**：`W5-PACKAGES.md`（逐包 6 行：状态/证据/缺口/结论）。
**验收**：6 包各有明确结论；不出现"未验证"混充"可用"；T3 项必须引 §10 的决策。

### W6 期一集成、设备验收与发布（1–2 天）

**输入**：W0–W5 全部报告。
**做**：① 回源核对；② 回归：`dart analyze` 0 + `run-logic-tests.ps1`（基线 logic 58/58→新值）+ 运行时（runtime 134/134 若仍适用）；③ 设备：按 O4 序列（构建→手机→平板），每步 dump+断言；④ 版本/发布物（§7.3）；⑤ 十文档回扫（§7.4）；⑥ 覆盖矩阵 + 独立验收。
**产出**：`W6-PHASE1.md`、`COVERAGE.md`、release APK + 哈希。
**验收**：见 §7。

## 5. 期二工作包（W7–W10）

### W7 文档只读方案定稿（0.5–1 天）

**输入**：O1=只读；现有 `attach.dart`（不改）；pubspec（`archive ^4.3.0`，无 xml/PDF 依赖）。
**做**：① 能力矩阵：PDF（Android `PdfRenderer` 只渲染不抽字，必须写明）、图片（缩放/格式）、TXT/MD；② Office 文本抽取作为**可选项**：对比 `archive+xml`（已有 archive，缺 xml）与现成库，给许可/体积/离线判据；③ 三条硬判据：+5 MB 体积上限、许可白名单（MIT/BSD/Apache-2.0；GPL/AGPL 不可）、离线可用；④ 资源上限（文件≤?MB、页数≤?、像素/内存上限）；⑤ 明确不做：扫描 OCR、旧二进制 Office、原版式还原、发送模型。
**产出**：`W7-DOCS.md`（推荐 + 备选 + 限制）。
**验收**：每个承诺格式有实测方法；不可实现的不写成支持。

### W8 解析层（纯 Dart，1–2 天）

**做**：PDF 页数/页面渲染数据、图片尺寸、文本/MD 读取、（可选）OOXML 文本抽取；错误分类（加密/损坏/超限/不支持）；纯 dart 单测走 `run-logic-tests` 同款脚本；不碰 UI。
**产出**：`W8-PARSER.md`。
**验收**：样本集（中文/图文/表格/多页/加密/损坏）跑通或明确失败；资源上限生效；无 UI 依赖。

### W9 预览 UI 接入（1 天，依赖 W8 与期一合并）

**做**：文件入口（现有目录/附件入口只作入口，不改发送逻辑）、预览页（图片缩放、文本/MD、PDF 逐页）、错误提示、资源释放（句柄/临时文件/bitmap）。
**非目标**：不改 `attach.dart` 的拒绝文案与能力边界；不新增"发送模型"。
**产出**：`W9-UI.md` + 截图。
**验收**：手机+平板（可用时）各格式一张有效内容截图；错误场景有具体提示；退出重开不泄漏。

### W10 期二集成与发布（1 天）

同 W6 的清单（回归、版本、发布物、十文档回扫、覆盖矩阵），只覆盖期二范围。
**产出**：`W10-PHASE2.md`。

## 6. 依赖、并行与写作用域（文件所有权）

```
W0 ──> W2 ──> W3 ──┐
 └──> W1 ──────────┼──> W4 ──> W5 ──> W6(期一)
                   │
W7 ──> W8 ─────────┴──────(等期一合并)──> W9 ──> W10(期二)
```

**写作用域（硬约束，任何 W 不得越界写别人的文件）**：

| 工作包 | 独占文件/目录 |
|---|---|
| W2 | `pipocket/app/assets/engine/**`、`engine_manifest.json`、`app/test/asset_bundle_test.dart` |
| W3 | `app/lib/engine_service.dart`、`session_manager.dart`、`settings_manager.dart`、`chat_reducer.dart`（仅协议/配置相关行） |
| W4 | `app/lib/extension_ui.dart`、`extension_ui_host.dart`、`ui/engine_page.dart`（扩展卡）、`widgets.dart`、新增扩展宿主文件 |
| W5 | 六包相关配置/界面适配；**跨表项须先向 W3/W4 提需求，不得自己改** |
| W8 | 新增解析层文件（`app/lib/docs/**` 或同级） |
| W9 | 新增预览页文件 + 最小入口改动 |

**并行规则**：W1 与 W2 可并行（不同目录）；W3 与 W4 可并行（文件不重叠）；W5 在 W4 后；W9 在期一合并后；**任何 W 不得与另一个 W 同时改同一文件**。共享交接区只写自己的子目录。

## 7. 验收判据（每项可机器判定）

### 7.1 每包/引擎

| 项 | 判据 | 命令/证据 |
|---|---|---|
| 静态分析 | `No issues found!` | `F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe analyze`（在 `pipocket/app` 下） |
| 逻辑测试 | 退出码 0 且计数 = 新基线 | `pipocket/tools/run-logic-tests.ps1`（脚本第 8 行硬编码 dart 路径） |
| 引擎启动 | `--version` = 1.5.0；`get_state`/`get_commands` 有响应 | 隔离 `PI_CODING_AGENT_DIR`，零计费 |
| 扩展加载 | 出现在工具/命令表，或日志明确 | 逐包证据 |
| 旧数据 | 1.3.0 会话副本可读、原文件哈希不变 | 副本演练 |

### 7.2 设备（O4 授权执行）

- 每步先 dump、断言 `mCurrentFocus` 含 `com.pipocket.pipoc`、截图尺寸正确；不满足 FAIL 停；
- 禁用系统返回键；开关枚举→拨→复读；测试物 `probe-` 前缀，同轮删除并复读空态；
- 覆盖安装前保留旧 APK；安装后核对回拉 `base.apk` 哈希；
- 无设备：该项 `UNVERIFIED`，不算 PASS，不阻塞代码交付；登记 TODO。
- 设备序列：构建 → 手机 → 平板；同一时段只允许一个使用者。

### 7.3 版本与发布物（W6/W10）

- 三处版本同步：`pubspec.yaml` 的 x.y.z 与 +N、`app_version.dart` 两常量；
- `engine_manifest.json` 的 assetVersion 递增、piVersion=1.5.0；
- `pipocket/releases/VERSIONS-v<新版>.md`（模板参照 `VERSIONS-v1.4.4.md`）；
- `pipocket/releases/HASH-LEDGER.tsv` 追加；`REVIEW-RISKS-<新版>.md` 更新；
- `pipocket/tools/verify-release.py` fail-closed 通过；AAB=N/A 写明。

### 7.4 十文档回扫（AGENTS §5.5）

范围 `AGENTS/PROJECT/MEMORY/DECISIONS/LESSONS/FAILURES/TODO/TROUBLESHOOTING/CHANGELOG/RESEARCH`；关键词组「当前交付/当前资产/当前基线/当前版/测试基线 N/N/当前 = N/assetVersion/piVersion」；判据 = **复扫 0 残留**，历史值显式标"历史"，每处带 `file:line`。

## 8. 风险与回滚

| 风险 | 缓解 | 回滚 |
|---|---|---|
| 引擎资产闭包缺包（jiti/pi-schema/quickjs-wasm） | closure 重跑 + 启动冒烟 | 保留旧 tgz/assetVersion，事务失败保留原数据 |
| pi-schema Breaking 影响扩展 | P-S2 + 六包实测；pi-lens 单列 | 回装旧 APK |
| 1.5.0 无补丁、插件未认证（O5 自担） | 开工重查 dist-tags；分批发布 | 旧版回装 + 旧资产 |
| 宿主重构回归（widget/editor） | 单测 + 前后截图 + 多扩展并发用例 | 回退 App 代码 |
| 设备被装 6 个 npm 扩展后污染用户环境 | 与用户确认保留/删除，删除后复读空态 | 卸载扩展 + 复读 |
| 覆盖安装丢数据 | 保留旧 APK + 备份关键配置（应用内导出） | 覆盖回旧版 |
| 文档解析库体积/许可 | +5 MB 上限、许可白名单、离线验证 | 不引入该库，缩范围 |

## 9. 交付物清单

- 期一：release APK（手机+平板验证或 UNVERIFIED）、`VERSIONS-v<新版>.md`、HASH-LEDGER 追加、六包可用性矩阵（`W5-PACKAGES.md`）；
- 期二：同一 APK 的下一版或独立版本、文档预览截图、`W7/W8/W9/W10` 报告；
- 全部 W 报告在 `F:\workspace\pi-upgrade-2026-11-04\handoff\<W>\`，W6/W10 复制到仓库 `_scratch/pi-1.5-upgrade-2026-11-04/`；
- 文档更新：PROJECT/TODO/CHANGELOG 的当前值（按 §7.4 回扫）。

## 10. 待决事项（不阻塞开工，但要在对应 W 前定）

1. **pi-lens 的 T3 方案**：A 等上游出 1.5.0 认证版（期间标"不可用"）；B 关闭该包并在 App 明确提示；C 用 App/引擎侧替代实现（新立项）。**建议先做 W1 实测，再在 W5 选择 A 或 B；C 需另批。**
2. **pi-powerline-footer 的 T3 方案**：A "功能等价映射"（App 已有模型/上下文/状态信息，包可加载但不出界面，给提示）；B 改内嵌引擎补 `setFooter/setHeader/custom` 的 RPC 转发（维护成本高）。**默认 A；B 需另批。**
3. **期二是否含 Office 文本抽取**：默认只做 PDF/图片/TXT/MD；Office 作为可选项，W7 决定前先问。
4. **设备实际可用性**：手机/平板/AVD 在开工时的状态与占用窗口。

## 11. 可直接粘的提示词（每 W 一段）

**共用前置（每个 W 都加在最前）**：

```text
你在 F:\workspace\pi-mobile 工作。开工前读：根 AGENTS.md、PROJECT.md、TODO.md、docs/pi-1.5-upgrade-plan-v2-2026-11-04.md、
docs/pi-1.5-upgrade-worker-plan-review-2026-11-04.md、docs/pi-1.3-to-1.5-audit-2026-11-04.md（先核对 sha256/行数，变了停手报 lead）。
只写本 W 的独占文件与 F:\workspace\pi-upgrade-2026-11-04\handoff\<W>\ 下的报告；不写用户 C:\Users\12648\.pi；不提交；不发布。
设备操作按 AGENTS.md §5.3 全文（L109–L138）；覆盖安装仅在本计划 §7.2 授权范围内执行，先过安全门。
每条结论标 FACT（命令/file:line）/INFERENCE/ASSUMPTION/UNKNOWN；没有运行输出不写 PASS。
遇到冲突、需扩范围、需设备/付费/改用户配置时，停手报 lead。
```

- **W0**：按 §4 W0 执行；产出 `W0-DELTA.md`；不重做矩阵。
- **W1**：按 §4 W1；桌面只读、手机按 O4 安装六包；产出 `W1-EXTENSIONS.md`。
- **W2**：按 §4 W2；输入脚本路径与 `progress.md:2492`；产出 `W2-ENGINE.md`。
- **W3**：按 §4 W3；不做 RPC 文档对照；产出 `W3-PROTOCOL.md`。
- **W4**：按 §4 W4；只改宿主；产出 `W4-HOST.md`。
- **W5**：按 §4 W5；T3 项必须引 §10；产出 `W5-PACKAGES.md`。
- **W6**：按 §4 W6 + §7；产出 `W6-PHASE1.md` 与 COVERAGE。
- **W7**：按 §5 W7；O1 只读、不改 attach；产出 `W7-DOCS.md`。
- **W8**：按 §5 W8；纯 Dart；产出 `W8-PARSER.md`。
- **W9**：按 §5 W9；等期一合并；产出 `W9-UI.md`。
- **W10**：按 §5 W10 + §7；产出 `W10-PHASE2.md`。

## 12. 证据附录

- 审查与四路证据：[审查文档](pi-1.5-upgrade-worker-plan-review-2026-11-04.md) 与 `_scratch/pi-1.5-plan-review-2026-11-04/{upstream,local,redteam,extensions}/findings.md`；
- 审计（当前）：`E6CE837B…C0CA4A`，801 行；审查文档所审版本：`93C0565E…`；
- 本计划写作时桌面环境与六包版本见 §2；官方资源面见审查 §4.1；移动端能力缺口见审查 §4.4；
- 本计划不修改 v1、审计、审查三份文档；如需回滚计划，直接废弃本文即可。

> 本文件为新增文件。v1（`pi-1.5-upgrade-worker-plan-2026-11-04.md`）保持不动，仅在文档内互相引用。
