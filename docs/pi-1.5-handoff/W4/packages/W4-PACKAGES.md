# W4-PACKAGES.md — 六包在 pi 1.5.0（W3 候选资产）上的加载/注册/调用/交互/降级验证

> **INFERENCE（2026-11-05 补审）**：仅接收为部分实现/隔离集成输入；W4 主功能与协议缺口未关闭。正式安装前须补齐相应实现、关键回归与恢复条件。当前补充补丁和证据边界以 [补审记录](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md) 为准。

日期：2026-11-04，Asia/Singapore。作者：w4-pack（task-2）。
范围：派发 v3 W4 第 4、5 条及第 6 条中与本工作相关部分 —— 六包在**隔离环境**中逐包五格验证、必要适配决策、W6-A 设备待验清单。**不是手机/平板验收**。
证据：`evidence/`（本目录下），所有结论带 FACT/INFERENCE/ASSUMPTION/UNKNOWN 标记。逐项改动需求见 `proposals-for-app.md`（已交 w4-proto）。

---

## 0. 结论边界（先读）

- **FACT**：本轮环境 = W3 candidate `pi.tgz`（sha256 `65fb4a06…f7baf8b8c`）解压的 `pi-apk` **1.5.0**（6418 文件）+ W1 隔离 npm 树的六包固定版本（integrity 与 W1 表逐一 MATCH）+ Node v24.21.0 + Windows x64 + RPC `--mode rpc --no-session --offline`。所有会话 `PI_CODING_AGENT_DIR`/`HOME`/`USERPROFILE` 隔离，`TMP/TEMP` 指向工作区；启动时删除名字匹配 `API_KEY|TOKEN|SECRET|CREDENTIAL` 的环境变量。
- **FACT**：模型驱动一律使用本地 faux provider（`w1-faux.ts`，`createFauxCore`，provider `w1faux` / model `w1-model`，cost=0）；web 受控端点为本进程内 `127.0.0.1` HTTP server。**未发起真实计费模型请求**，也未向真实搜索服务发起请求。
- **FACT**：六包版本与 integrity 未漂移：pi-web-access 0.46.0、@juicesharp/rpiv-ask-user-question 2.15.0、@juicesharp/rpiv-todo 2.15.0、pi-lens 4.4.8、pi-powerline-footer 0.22.0、pi-subagents 0.84.0；`package.json` sha256 `2cce1aa5…`、`package-lock.json` sha256 `eec87a22…` 与 W1 源树逐字节相同（`evidence/source/six-packages-facts.json`、`six-packages-integrity-check.json`）。
- **UNKNOWN（不可外推）**：Android 手机/平板上的引擎运行、六包主功能、真实供应商/网络、后台 spawn、LSP/原生二进制、设备 npm/settings 路径 —— 全部交 W6-A；本机无物理设备（adb 未用于本轮，W3 已记录空设备列表）。

## 1. 方法与环境

| 项 | 值 / 证据 |
|---|---|
| 工作区 | `C:/Users/12648/AppData/Local/Temp/w4-pack-224340-4939`（系统临时目录；开工时唯一新建；未写他人目录） |
| 引擎入口 | `node <ws>/pi/pi-apk/dist/bundle/cli.js --mode rpc --no-session --offline` |
| Agent 配置 | `<ws>/agent/settings.json` 只含六条 `packages`；未复制真实 auth/models/sessions |
| RPC 夹具 | `repro/w4-rpc.mjs`（由 W1 `rpc-lib.mjs` 改写：强制 --offline、HOME 隔离、敏感 env 删除、waitFor/respond/finish） |
| 探针扩展 | `repro/w4-probe-ui.ts`（只注册 `w4-ui` 命令 + session_start 环境 JSON；不改六包源码） |
| faux | `repro/w1-faux.ts`（W1 原样复制，未改） |
| 基线 | `evidence/logs/p0-registry.json`：34 工具（24 扩展/六包 + 8 内建 + codemode/tool_search）、57 命令（45 extension-source：六包 42 + llama/mcp 2 + 探针 1） |
| 命令/退出码 | `evidence/commands.jsonl`；原始帧在各 `*-raw.json`（transcript 含 dir=in/out/note 与时间戳） |

**ASSUMPTION**：E1（本机 1.5.0 桌面宿主 + 固定 npm 树）的注册/帧行为可作为 Android 目标宿主的**预期基线**，但不能替代设备验收；若设备 loader/依赖闭包不同（裁剪资产缺 jiti/peer 别名），基线必须重测。

## 2. 六包五格总表

| 包 | 加载 | 注册 | 调用（可执行主功能） | 交互（对话框/帧） | 降级/缺口 | 证据 |
|---|---|---|---|---|---|---|
| pi-web-access 0.46.0 | PASS | PASS 5 工具 + 4 命令 | PASS 受控本地端点 fetch_content（readable，133B，5.3s）；web_search 无凭证返回配置错误 | 无 web-activity 内容帧（本轮探针期）；notify/setStatus 通道可用 | Android：/websearch 终端 curator、/google-account 浏览器 cookie、xdg-open 不可用；真实搜索 provider 需凭证/网络 = UNKNOWN | p0,p1 |
| rpiv-ask 2.15.0 | PASS | PASS 1 工具（model-only）0 命令 | PASS select 3 题流程（Beta / One+Three+custom / 自定义文本）；cancel 路径 cancelled=true | PASS select/confirm/input/editor 真往返；multiSelect 退化为 input 文本；timeout 引擎侧 2.5s 自动 resolve；并发 2 对话框倒序回执 | 无包缺口；App 需 timeout/pending 清理与既有 4 对话框宿主 | p2/p2b/p2c |
| rpiv-todo 2.15.0 | PASS | PASS 1 工具 + 1 命令 | PASS create/update/list；entry_appended rpiv-todo-state 快照 | PASS /todos → notify；overlay 工厂只发 clear（无 widgetLines） | overlay 不可传；App 用工具快照/entry 派生任务面板（路线 A） | p3 |
| pi-lens 4.4.8 | PASS | PASS 13 工具 + 9 命令；status 帧 | PASS 9 个工具在 Windows 实测成功（含 ast_grep_outline/search、project_report、symbol_search）；3 个 situational 工具激活+参数校验可达 | setStatus pi-lens-lsp（含 ANSI）；widget 被自身 mode 门禁抑制（无帧） | Android 原生供应链缺口：@ast-grep/napi、cli 0.51.0 无 android 平台包；无 LSP server；路线 A = 可运行子集 + 明确降级（逐工具见 §4.2） | p4b/p4c/p4d |
| pi-powerline-footer 0.22.0 | PASS | PASS 0 工具 + 9 命令 | PASS /powerline（toggle/placement/preset）、/powerline-perf、/vibe 等 disposition=handled；placement/preset 真实写 settings.json | PASS 无 footer/header/editor/custom 任何帧（协议边界）；setWidget 清帧 23 个；setStatus stash | 路线 A：信息等价 + 明确不渲染；**配置写入协调**见 §4.5 与 proposals §E | p5 |
| pi-subagents 0.84.0 | PASS | PASS 4 工具 + 19 命令 | 前台 async:false 委派 **PASS**（scout，faux 模型，exitCode 0，cost 0，artifact context.md）；后台 async spawn **真实发生**但子会话模型解析失败（本地执行器进程无扩展 provider） | PASS PI_SUBAGENT_ASYNC_JSON 快照帧（running→failed）；run 目录/日志/终止标记齐全 | Android 后台 spawn/node 垫片/真实 provider = UNKNOWN；取消/重启 re-adoption = UNKNOWN | p6/p6a/p6b/p6c |

## 3. 逐包五格细节

### 3.1 pi-web-access 0.46.0

- **加载（FACT）**：六包一起加载，stderr 为空（`evidence/logs/p0-load-raw.json`、`p0-registry.json`）。
- **注册（FACT）**：工具 `web_search, source_check, fetch_content, get_search_content, web_enable`；命令 `websearch, curator, google-account, search`（`p0-registry.json`；源码 `index.ts:1429/1984/2005/2196`、`registerCommand` 2306/2573/2615/2663，回源复核）。
- **调用（FACT，受控本地端点）**：faux 模型发起 3 次工具调用（`p1-web-raw.json` transcript）：
  1. `fetch_content({url:"http://127.0.0.1:<port>/page.html"})` → **成功**（isError=false，5259ms），readable 模式提取标题 `W4 Local Page`、正文含 `W4-LOCAL-CONTENT-7f3a`，133B；`details.mode="readable"`、responseId 生成。测试前置：`<agent>/web-search.json` 写入 `{"ssrf":{"allowRanges":["127.0.0.0/8"]}}`（`evidence/workspace/web-search-config.json`），这是包内文档化的 SSRF 配置面，不是源码补丁。
  2. `fetch_content({url:"http://localhost:<port>/page.html"})` → **被默认 SSRF 策略拒绝**：`Error: Blocked internal hostname: localhost`（22ms）。说明 Android 上访问本机/内网地址默认不可行，需要显式配置，属于安全边界而非缺陷。
  3. `web_search({query, provider:"openai"})` → 无凭证明确错误：`OpenAI web search unavailable. Either: /login … or web-search.json openaiApiKey … or OPENAI_API_KEY`（`details.isError=true`）；未发起真实搜索请求，isError 由本地配置检查产生（**FACT**：12ms、无外网标记；**UNKNOWN**：无法证明整个进程树零网络）。
- **交互（FACT）**：本轮探针期间未观察到 `web-activity` 内容帧（grep `p1-web-raw.json` 0 命中）；W1 记录该 widget 为字符串数组（可传，含 ANSI），活动更新时发送。select/notify/setStatus 子协议本身可用（见 ask/powerline 证据）。
- **降级（FACT 源码 + 决策）**：
  - `/websearch`：打开终端 curator 交互界面（`loadCuratorBootstrap`+TUI），RPC 下 `custom()` 返回 undefined ⇒ Android/App **不可用**，App 应本地拦截并提示（不发给引擎、不出网）；
  - `/google-account`：读 Chromium 浏览器 cookie profile（`isBrowserCookieAccessAllowed` / Gemini Web），Android 无该 profile ⇒ **不可用**，提示仅桌面浏览器登录可用；
  - `/curator`：切换 workflow 设置（无 UI 依赖）⇒ 可用；`/search`：用 `ctx.ui.select` 浏览已存结果 ⇒ 可用（App select 宿主已具备）。**口径澄清（FACT，REVIEW MAJOR-2）**：`/curator` 与 `web_search` 的 curator 浏览器视图**不是同一路径**——浏览器视图属 `/websearch`/`web_search` 流程；W1:108 把 `/curator` 一并列为“不能依赖 xdg-open”属**过度外推**，W4-PROTOCOL/补丁/测试不得据此拦截或给 `/curator` 降级提示；
  - 打开浏览器：非 win32/darwin 走 `spawn("xdg-open",[url])`（`index.ts:540`），Android 无该命令（ENOENT 被 catch）⇒ 需提示“Android 无系统浏览器打开通道”；
  - `curatorRemote` 可把本地 curator 绑 0.0.0.0（W1 §3.1）⇒ App 设置面禁止/警示。
- **UNKNOWN**：真实 web_search/source_check provider（需用户凭证与真实网络）；Android 出网策略/代理；`get_search_content` 分页实测（未单独调用）；Android 上 npm root -g 路径。

### 3.2 @juicesharp/rpiv-ask-user-question 2.15.0

- **加载/注册（FACT）**：加载成功；注册 `ask_user_question`（model-only），无命令（`p0-registry.json`）。
- **调用（FACT，`p2-ask-summary.json` + `p2a-ask-tool-raw.json`）**：
  - 一次工具调用 3 题：q1 单选（select 帧 options 形如 `1. Alpha — first option`；回执 `"2. Beta — second option"`）→ 答案 `Beta`（kind=option）；q2 multiSelect → **input 帧**（title 含 “comma-separated” 指令，placeholder `1,3; custom answer`），回执 `"1,3; plus custom text"` → selected=`["One","Three"]`、answer=`plus custom text`；q3 自定义文本回执 `"typed custom answer delta"` → kind=custom；
  - 取消：回执 `{cancelled:true}` → 工具结果 `User declined to answer questions`，details.cancelled=true；
  - **FACT**：tool 结果 content 与 details.answers 均由扩展生成，App 只需承载对话框。
- **交互（FACT，探针扩展 `/w4-ui` 直接驱动 ctx.ui；同类子协议）**：select/confirm/input/editor 四种真实往返全部成功（`p2c-dialogs-summary.json`：confirm=true、input="w4 typed value"、editor="line1-edited\nline2-edited"）；timeout 帧带 `timeout:2500`，引擎 2.51s 自动返回 undefined（host 无需回执）；迟到回执被引擎忽略；两个并发对话框（select+confirm）倒序回执均成功（`["A2",true]`）；select 取消 → undefined。
- **降级/缺口（FACT+需求）**：多选在 RPC 退化为自由文本（包设计），App 无需复刻 TUI 问卷；App 需要：解析 `timeout`、超时关闭弹层、pending 清理、并发独立（见 proposals §A4/B）。
- **UNKNOWN**：Android 设备 UI 往返；`preview` 选项的长标题截断表现（未测试）；i18n peer 动态导入缺省行为（未测）。

### 3.3 @juicesharp/rpiv-todo 2.15.0

- **加载/注册（FACT）**：1 工具 `todo` + 1 命令 `todos`（`p0-registry.json`；源码 `todo.ts`、`index.ts:128/163-170`）。
- **调用（FACT，`p3p4-summary.json`）**：create → `Created #1: W4 todo probe task (pending)`；update id=1 status=completed → `Updated #1 (pending → completed)`；list → `[completed] #1 W4 todo probe task`；details.tasks 快照含 id/subject/status/nextId。
- **交互（FACT）**：每次 create/update 产生 `entry_appended`（`customType:"rpiv-todo-state"`，data 为完整快照）；setWidget `widgetKey:"rpiv-todos"` **仅 1 帧且无 widgetLines**（工厂被 RPC 丢弃）；`/todos` 命令 prompt → disposition=handled + notify `No todos yet. Ask the agent to add some!`（新会话空态）。
- **降级方案（决策，路线 A）**：App 任务面板数据来源 = ①工具结果 details.tasks（实时、逐调用）或 ②会话自定义条目 `rpiv-todo-state`（回放/压缩后仍可派生）；操作 = 只读展示（新建/更新由模型工具驱动；App 不伪造工具调用）；更新时机 = tool_execution_end / entry_appended 帧到达后；等价字段 = id/subject/description/activeForm/status/blockedBy/owner/metadata（schema 文档 `docs/tool-schema.md`，回源）。**明确提示**：终端 overlay 在 App 不渲染（不静默消失）。
- **UNKNOWN**：设备上工具/命令；compact/tree 后 entry 回放呈现（桌面可测但本轮未测）；Android 上 entry 存储位置/权限。

### 3.4 pi-lens 4.4.8

- **加载/注册（FACT）**：13 工具 + 9 命令（`p0-registry.json`；与 W1 一致）；启动即 `setStatus("pi-lens-lsp", "\u001b[39m\u001b[2mLSP Inactive\u001b[22;39m")`（11 帧，ANSI；`p3p4-summary.json` statusFrames）。
- **调用（FACT，Windows E1；`p4b/p4c/p4d-lens-summary.json`）**：
  - 激活：`pi_lens_activate_tools` **schema 只接受 5 个 situational 工具名**（`ast_grep_search, ast_grep_replace, ast_grep_outline, lsp_navigation, lens_diagnostic_mark`）；首次传 12 名 → 校验失败（真实错误，见 §7.2）；合法列表 `["ast_grep_outline","ast_grep_search"]` 激活成功，返回“Available starting next turn.”（**下一轮才生效**）。
  - 实测成功（isError=false）：`ast_grep_outline`（3 项：alpha / Beta / r）、`ast_grep_search`（AST 匹配）、`lens_diagnostics`（mode=full，调用成功，1022B；原文明确 “No files diagnosed yet… NOT the same as 0 diagnostics”——**无诊断结论，不能读作 0 问题**）、`project_report`（冷缓存返回 build 中→重试后成功，447B）、`symbol_search`（重试后成功，208B）、`effective_config`（1169B，含 13 工具 enabled 列表）、`read_symbol`（`function alpha sample.ts:1-3`）、`read_enclosing`（同）、`module_report`（JSON，exports=2/symbols=3）。
  - 激活后可调用但参数校验失败（未完成行为验证）：`ast_grep_replace`（要求 `rewrite` 字段）、`lsp_navigation`（要求 `operation` 字段）、`lens_diagnostic_mark`（要求 `line`+`message`）。这些工具**已注册/可激活/可路由**，行为未验证 = UNVERIFIED。
  - widget：`setWidget("pi-lens")` 被包内 `supportsTuiWidget(mode)` 门禁在 RPC 直接 return，无 widget 帧（FACT，`p4b-lens-summary.json` widgetFrames 只有 powerline/subagent 的 key）。
- **Android 原生缺口（FACT，回源 npm 树）**：
  - `@ast-grep/napi@0.51.0`：`optionalDependencies` 只有 linux-x64/arm64、darwin-x64/arm64、win32-x64/ia32/arm64（`evidence/source/ast-grep-napi-package.json`；napi targets 列表同样无 android）；本机实际装的是 win32-x64-msvc 的 `ast-grep-napi.win32-x64-msvc.node`；
  - `@ast-grep/cli@0.51.0`：`optionalDependencies` 同样无 android（`evidence/source/ast-grep-cli-package.json`）；
  - LSP server（typescript-language-server / vscode-langservers-extracted / pyright / clangd / bash-language-server）在 npm 树中**不存在**（checked false）；
  - 运行期有 try/catch 降级（`loadAstGrepNapi` 失败→不可用；CLI 不可用→“ast-grep CLI not found…”），因此不会崩，但相关工具不可用。
- **路线 A（推荐，逐工具矩阵）**：见 §4.2。**路线 B（原生替代/补依赖）**：为 Android arm64 构建 @ast-grep/napi（或改用可随包的纯 JS 解析/树-sitter wasm）+ 随包 LSP server；需上游/构建链支持，超出 W4 最小范围，记录为 W6 决策项，未实施、不改 pi-lens 源码（上游基线 `f9a26365568127461c47a07a37dcb42c140a3ac5`）。
- **UNKNOWN**：Android 上哪些工具可跑（napi 缺包但 outline 可能走 CLI/其他路径，需设备实测）；review graph 构建在设备上的资源消耗；1.5.0 认证范围外（包声明 `>=0.86.1 <1.5.0`，无运行时硬拦截，已加载成功但未认证）。

### 3.5 pi-powerline-footer 0.22.0

- **加载/注册（FACT）**：0 工具 + 9 命令：`cd, reply, queue, powerline, stash-history, bash-mode, powerline-perf, bash-reset, vibe`（`p0-registry.json`）。
- **调用（FACT，`p5-powerline-summary.json`）**：`/powerline placement above|below` → disposition=handled + notify “Powerline placement set to: X”，并**真实写入 settings.json**；`/powerline` toggle → notify enabled/disabled + 7 个 setWidget 清帧 + setStatus(stash) 清帧；`/powerline-perf`、`/vibe off`、`/todos` 均 handled。
- **交互（FACT，协议边界）**：整个会话 `setFooter/setHeader/setEditorComponent/custom` **0 帧**（`factoryOnlyMethods=[]`）；setWidget 均为清帧（无 widgetLines）；RPC 下这些终端组件为 no-op。**不得**要求 App 检测/渲染未发出的帧（dispatch 第 4 条、W1 R3）。
- **降级（决策：路线 A = 信息等价 + 明确不渲染）**：逐项映射见 §4.5。App 已具备的数据面：`get_state`（model/thinkingLevel/sessionId/messageCount）、`get_session_stats`（tokens/cost/usage）、SessionManager（工作区/cwd）、engine_page 的 `gitStatus`/`npmStatus`、`setStatus("stash")` 帧（若扩展设置，App 状态卡可显示）。**没有等价物**的：queue 预览、stash 历史选择器、bash-mode 编辑器、welcome/header、自定义 editor 组件 ⇒ App 明确显示“终端组件，App 不渲染”，不伪造。
- **配置写入协调（FACT + 需求）**：扩展直接写 `<PI_CODING_AGENT_DIR>/settings.json`（`index.ts:618-642`、`paths.ts:19-26`；若项目 `.pi/settings.json` 已有 `powerline` 键则写项目文件）。实测：全局预置 6 packages + `w4Sentinel` + `model`，`/powerline placement above` 后 packages/sentinel/model **全部保留**，新增 `powerline:{preset:"default",placement:"above"}`；项目预置 `{powerline:{preset:"minimal"},projSentinel}`，写后项目 preset/sentinel 保留、placement 更新、全局字节不变（`p5-powerline-summary.json`）。⇒ App SettingsManager 必须读-改-写保留未知键（proposals §E）。
- **B 路线（引擎/RPC 补丁）**：未采用；若 W6 决定，需在 `rpc-mode.js` 的 setFooter/setHeader/setEditorComponent/custom 处分帧/序列化，记录上游基线 `f9a26365568127461c47a07a37dcb42c140a3ac5`、补丁与维护方式；本轮未做（避免侵入引擎资产）。
- **UNKNOWN**：Android 设备上命令/通知行为；`/queue`、`/stash-history`、`/bash-mode` 的 RPC 完整分支（部分依赖 custom，拿 undefined 后走不同路径，未逐条验证）；设备 settings 路径与 App 一致性。

### 3.6 pi-subagents 0.84.0

- **加载/注册（FACT）**：4 工具 `subagent, contact_supervisor, bg_wait, subagents_enable` + 19 命令（`p0-registry.json`，与 W1 一致）。
- **调用（FACT）**：
  - **前台委派成功**（`p6c-summary.json` / `p6c-subagent-fg2-raw.json`）：`subagent({agent:"scout", task:"…", async:false})`，父会话模型 = 本地 faux `w1faux/w1-model`；结果 details：`{mode:"single", runId:"d0aaae2e…", results:[{agent:"scout", exitCode:0, outputState:"present", usage:{input:0,output:6,cost:0,turns:1}, model:"w1faux/w1-model:low", artifactPaths:{...}}], missionId, …}`；mission completed；artifact `…/outputs/<runId>/context.md` 内容 = 子代理输出。**零计费**（faux cost=0）。注意：`subagent` 默认 `asyncByDefault`，首次未带 `async:false` 时被 detach（异步），见下。
  - **后台 spawn 真实发生但失败**（`p6-subagents-summary.json` / `p6b-subagent-bg-raw.json`）：`subagent({…, async:true})` 返回 detached 回执（`asyncId/asyncDir`）；实际 spawn 了 runner 进程并生成 run 目录/日志/终止标记；终态 `failed`，原因 = 子会话模型 `w1faux/w1-model:low` 在 runner 进程内不存在（`subagent-log-<id>.md` 的 Summary: `Model "w1faux/w1-model:low" not found`）——本地执行器没有扩展注册的 provider（**受控局限，不是包缺陷**）。runner `process-terminal.json: state=observed, instances[0].exitCode=0`。
  - **停止**：`/subagents-stop` → disposition=handled；因后台 run 已失败，未观测到实际取消运行中 run（UNKNOWN）。
- **交互（FACT）**：async 快照 widget `subagent-async`：19 帧字符串数组单元素 `"PI_SUBAGENT_ASYNC_JSON:"+JSON`（running→failed 状态迁移；children[].model=`w1faux/w1-model`、thinking=low；caps/omitted 字段）；前缀与编码来自 `src/runs/background/async-status-snapshot.js`（`evidence/source/subagents-async-status-snapshot.js`）。run 目录实际命名 `<TMP>/pi-subagents-user-12648/`（不是 `pi-subagents-uid-<uid>` 固定形式，但 `pi-subagents-` 前缀匹配），其下 `async-subagent-runs/<runId>/` 含 `subagent-log-<runId>.md`（Mode/CWD/Started/Ended/Duration/Session）、`process-terminal.json`、`process-terminal-candidate.json`、`output-0.log`（本次 0B）、`status.json`、`events.jsonl`、`mission.json`、`control/*-inbox-closed.json`、`.active-runs/`、`.terminal-runs/`、`runner.stdout/stderr.log`。
- **0.84 数据面复核（FACT/INFERENCE，交 proposals §D）**：`async_runs.dart` 的文件名/字段解析对 0.84 **仍兼容**（log 的 `- **Field:**` 格式未变）；但**失败判定有误判风险**：本次 run 失败而 `process-terminal` exitCode=0 + log 有 Ended/Duration ⇒ 现逻辑会判“已完成”，应改以 `PI_SUBAGENT_ASYNC_JSON` 快照（state=failed）或 `status.json` 为准。`team_runs.dart` 的 tool 卡推导不回归；建议补 asyncId/missionId 展示。
- **node 垫片事实**：`src/shared/node-executable.js` 在 `process.execPath` 非 node/nodejs 时回退字面量 `"node"`（win32 为 `node.exe`）；App `engine_service.dart:556-595` 有 `<support>/bin/node` 垫片（W1/D27），但 **0.84 + Android 未验证**（UNKNOWN）。
- **UNKNOWN**：Android 前台/后台真实委派（真实 provider、可能计费 ⇒ 需用户授权）；后台 runner 在 Android 的 node 垫片/piPackageRoot/peer 别名；取消/重启 re-adoption；workflow/fleet 等 19 命令的设备行为。

## 4. 决策记录（含逐项矩阵）

### 4.1 总决策
- **D1**：六包**不改源码**（无 patches/pkg 补丁）。理由：所有缺口都可在 App 宿主（widgetKey/ANSI/快照解析/降级提示/设置协调）或既有配置面（web-search.json、settings.json）解决；改包会引入上游分叉与固定版本漂移风险。必要适配的判据与代码需求见 proposals。
- **D2**：pi-lens 路线 **A（可运行子集 + 明确降级）**；路线 B 作为 W6 可选项记录（需原生供应链/上游配合），不实施。
- **D3**：powerline 路线 **A（信息等价 + 明确不渲染）**；B（引擎/RPC 补丁）不实施。
- **D4**：todo overlay 路线 **A（App 任务面板，数据来自工具快照/entry）**。
- **D5**：subagents 以 **PI_SUBAGENT_ASYNC_JSON 快照**为异步状态权威；文件扫描作详情。取消/重启设备项交 W6-A。

### 4.2 pi-lens 13 工具逐项（Android 路线 A）

| # | 工具 | Windows 实测 | Android 判定（依据） | 降级/替代 |
|---|---|---|---|---|
| 1 | ast_grep_search | PASS（成功） | **不可用**（@ast-grep/napi+cli 无 android；运行期降级返回不可用） | App 提示“Android 缺 AST 原生二进制”；模型改用内建 grep/find 文本搜索（非等价 AST，明确说明） |
| 2 | ast_grep_replace | 仅注册/激活/参数校验（需 `rewrite`；行为 UNVERIFIED） | **不可用**（同上） | 同上 + 明确“结构重写不可用” |
| 3 | ast_grep_outline | PASS（3 项：alpha/Beta/r） | **不可用**（同上；W1 记录 CLI 缺失报错路径） | App 可继续提供文本 grep；提示结构大纲不可用 |
| 4 | lsp_navigation | 注册/激活/参数校验（需 `operation`；行为 UNVERIFIED） | **不可用**（npm 树无 LSP server；Android 也没有） | 提示“代码智能导航不可用”；替代=文本搜索 |
| 5 | lens_diagnostics | PASS（mode=full，1022B） | **UNKNOWN**（依赖 LSP/linter 子进程；设备是否随资产提供未验） | 若不可用→状态卡显示不可用；不伪造诊断 |
| 6 | lens_diagnostic_mark | 注册/激活/参数校验（需 line+message；行为 UNVERIFIED） | **INFERENCE 可能可用**（状态记录类，纯 JS）→ 设备 UNVERIFIED | 无替代；不可用则提示 |
| 7 | symbol_search | PASS（重试后成功） | **UNKNOWN**（review graph 构建是否依赖 ast-grep/原生未确证） | 失败时提示“索引不可用”；替代 grep |
| 8 | module_report | PASS | **UNKNOWN**（同上；可能纯 JS） | 同上 |
| 9 | project_report | PASS（build 后成功） | **UNKNOWN**（同上） | 同上 |
| 10 | read_symbol | PASS | **UNKNOWN**（可能纯 JS outline） | 失败时提示；替代 read 工具 |
| 11 | read_enclosing | PASS | **UNKNOWN**（同上） | 同上 |
| 12 | effective_config | PASS | **INFERENCE 可用**（纯 JS 配置聚合） | — |
| 13 | pi_lens_activate_tools | PASS（合法 5 名列表；下一轮生效） | **INFERENCE 可用**（纯状态） | — |

**FACT**：13 工具均已注册且可路由；Android 的“不可用”项由**供应链证据**（optionalDependencies 无 android、npm 树无 LSP server）判定；标 UNKNOWN 的工具必须在 W6-A 设备上逐项执行后才可写可用/不可用。
**替代路线（B）选项**：a) 为 Android 构建 @ast-grep/napi arm64 二进制并打包；b) 用 web-tree-sitter/纯 JS 解析作为 AST 替代（需验证 Android 兼容与体积）；c) 随包提供 LSP server（体积/资源风险）。均未实施。

### 4.3 rpiv-todo 信息等价与数据来源（路线 A）

| 原 TUI 元素 | 数据来源（App 可得） | 操作 | 更新时机 | 等价性 |
|---|---|---|---|---|
| 任务列表（id/subject/status） | 工具结果 `details.tasks`；或 `entry_appended.customType=rpiv-todo-state.data` | 查看 | 每次 todo 工具执行完成 / entry 帧 | 等价（字段齐全） |
| 详细字段（description/activeForm/owner/blockedBy/metadata） | 同上（details.tasks / entry data） | 查看 | 同上 | 等价 |
| 状态变更（pending/in_progress/completed/deleted） | 同上（status 字段） | 查看（变更由模型工具驱动） | 每次工具调用后 | 等价 |
| 块依赖（blockedBy/blocks） | `todo get` 结果的 details（含 blocks 反向边） | 查看 | 工具调用后 | 等价（需模型调用 get） |
| 终端 overlay（编辑器上方常驻） | **不可传**（工厂 widget，RPC 只发 clear） | 不渲染 | — | **不等价** → 明确提示“终端叠加层在 App 不显示，任务面板见此处” |

### 4.4 rpiv-ask 交互矩阵（App 宿主判据）

| 触发 | 帧 | App 所需行为 | 实测 |
|---|---|---|---|
| 单选 | select（title/options） | 底部弹层选项，回 `{value}` 或 `{cancelled:true}` | PASS |
| 多选 | input（title 含编号指令，placeholder） | 文本输入，回 `{value}` | PASS（selected+answer 正确） |
| 自定义答案 | select 后 input（“Type your answer:”） | 文本输入（取消回选项循环由扩展处理） | PASS（kind=custom） |
| confirm/input/editor | confirm/input/editor | AlertDialog/TextField | PASS（探针实测四类） |
| timeout | 带 `timeout` 的 dialog | 到期自动关弹层；无需回执 | PASS（引擎自动 resolve） |
| 并发 | 两个 dialog 同时挂起 | 各自独立关闭/回执 | PASS（倒序回执） |
| 取消/停止 | dialog + engine stop | cancelAll 回 cancelled；关闭弹层 | PARTIAL（cancelAll 代码存在；设备复验交 W6-A） |

### 4.5 powerline 信息等价表（路线 A）

| 原 footer/header/editor 信息 | App 数据来源 | 操作 | 更新时机 | 结论 |
|---|---|---|---|---|
| 模型/provider | `get_state.model`；`get_available_models` | 查看 | session/engine 状态变化 | 等价（App 已有） |
| thinking level | `get_state.thinkingLevel` | 查看 | 变更后 | 等价 |
| 工作区/cwd | SessionManager/`get_state` cwd 相关 | 查看 | 会话/工作区切换 | 等价 |
| git 分支/状态 | engine_page 的 `vm.gitStatus`（现有刷新链） | 查看 | 现有刷新时机 | 等价（App 已有，非本轮新增） |
| context 用量 | `get_session_stats`（context/tokens） | 查看 | turn_end/message 统计更新 | 等价 |
| tokens/费用 | `get_session_stats.usage.cost` | 查看 | 统计更新 | 等价（口径同 App 现状） |
| 状态消息（stash 等 setStatus） | bridge.statusText（按 key） | 查看 | setStatus 帧 | 等价（若扩展设置） |
| queue 预览 | **无 App 等价数据** | — | — | **不可等价** → 明确提示“终端队列组件不渲染” |
| stash 历史选择器 | **无** | — | — | 明确提示不可用 |
| bash-mode 编辑器 | **无** | — | — | 明确提示不可用（不提供伪 bash UI） |
| welcome/header 内容 | **无**（无帧） | — | — | 明确提示不渲染 |
| 自定义 editor 组件 | **无**（无帧） | — | — | 明确提示不渲染 |

### 4.6 web-access 命令可用性（Android/App）

| 命令/工具 | App 判定 | 依据 |
|---|---|---|
| `/websearch` | **不可用→拦截提示** | 终端 curator（`custom()` undefined） |
| `/curator` | 可用 | 设置切换，无 UI 依赖 |
| `/google-account` | **不可用→拦截提示** | Chromium cookie profile 不存在 |
| `/search` | 可用 | `ctx.ui.select`，App 已有 select 宿主 |
| `web_search`/`source_check` | 需 provider 凭证/网络（App 提示配置，不拦截工具本身） | 无凭证错误实测；真实请求 UNKNOWN |
| `fetch_content` | 可用（外网/本地取决于设备网络；本机受控端点 PASS） | 127.0.0.1 实测；localhost SSRF 默认拒绝 |
| `get_search_content` | 依赖先前结果缓存（无结果时错误） | 源码/工具语义；未单独实测 |
| `web_enable` | 可用（Pi≥0.86 条件满足） | 注册实测 |

### 4.7 subagents 决策

| 场景 | 结果 | 证据 | 后续 |
|---|---|---|---|
| 前台 `async:false` 委派（faux） | **PASS**，exitCode 0，cost 0 | p6c | 设备真实 provider 由 W6-A 验（需用户授权计费） |
| 默认 `async`（detached） | 回执成功；后台 runner 真实 spawn；子会话模型解析失败 | p6b | 设备真实 provider 补验 |
| 异步快照 | PASS（PI_SUBAGENT_ASYNC_JSON，19 帧） | p6b | App 解析（proposals §C2/D） |
| 取消（/subagents-stop） | disposition=handled；无 active run 可取消 | p6-subagents-summary | 需设备补验 |
| 重启/re-adoption | UNKNOWN | — | W6-A |

## 5. W1-review 补充条件落实

| 条件 | 本轮结果 |
|---|---|
| editorText 缓存回读/一次消费 | 证据 + 需求见 proposals §A3（实现归 w4-proto；本轮未改 app lib） |
| powerline 配置写入协调 | 实测全局/项目写入与字段保留（§3.5；信息等价表见 §4.5）；SettingsManager 读-改-写需求见 proposals §E |
| lens 原生缺口 | 供应链证据 + 13 工具矩阵（§3.4、§4.2）；未改 pi-lens |
| subagents 0.84 前后台/取消/重启/异步快照 | 前台 PASS、后台 spawn 到失败点、快照 PASS、取消/重启 UNKNOWN（§3.6、§4.7） |

## 6. 六包主功能可用性判定（本轮范围内）

| 包 | 本轮可判定的主功能 | 判定 |
|---|---|---|
| web-access | 工具注册 + 本地可验证抓取 + 无凭证错误 + 命令面判定 | **部分 PASS（E1/受控）**；真实联网搜索 UNKNOWN |
| rpiv-ask | 四类对话框 + 多选退化 + 取消 + 超时 + 并发 | **PASS（协议/宿主无关层）**；设备 UI UNKNOWN |
| rpiv-todo | 工具 create/update/list + /todos + entry 快照 | **PASS（工具/命令）**；overlay 不可传，App 面板方案 A |
| pi-lens | 13 注册 + 9 命令 + 9 工具 Windows 实测 + 状态帧 | **部分 PASS（Windows）**；Android 子集 UNKNOWN，原生缺口明确 |
| powerline | 9 命令 + 无终端帧边界 + 配置写入协调 | **主功能为终端组件**：路线 A 信息等价 + 明确不渲染（不算“可见 footer 可用”） |
| subagents | 前台委派 PASS + 异步快照 PASS + 后台 spawn 失败点明确 | **部分 PASS**；Android 后台/取消/重启 UNKNOWN |

**FACT**：以上不是“六包在手机/平板可用”的结论；设备主功能验收必须由 W6-A 在真实手机与平板补验（见 §9）。

## 7. 真实错误与边界（保留）

### 7.1 INC-1：未加 `--offline` 首次运行触发 npm install
- **FACT**：22:47 首次执行 `node <cli> --help`（当时 npm 副本因执行器 120s 期限被中断，13,514/13,579 文件）触发包管理器 `npm install`：stdout `added 87 packages in 27s` + `@ast-grep/cli@0.51.0` install-scripts 被阻止提示。
- **FACT（作用域）**：安装目标 = 工作区 `<ws>/agent/npm`；引擎进程 env 为隔离 `PI_CODING_AGENT_DIR/HOME/USERPROFILE`；**F:/Pi 最近 120/180 分钟被修改文件数 = 0**（23:35 与 00:2x 两次只读采样）；W1 的 10 个 guard 文件（`.pi/agent/settings.json`、`npm/package.json`、`package-lock.json`、`extensions/magpie.ts` 与六包 package.json）内容哈希与 W1 `ENVIRONMENT.json` **逐一 MATCH（00:2x 复核）**。
- **外部变更（FACT，归属 UNKNOWN）**：`C:/Users/12648/.pi/agent/models.json` 在会话窗口内被多次改写（写入进程归属未知）：mtime `22:48:57`（91,214 B）→ `23:48:59` → `00:20:54`（116,952 B）；`.pi/agent/mcp.json` 于 `00:18:46`（380 B）亦被改。两文件均不在 W1 guard 清单内；**未读取/未展开其内容（避免凭证外泄）**。W4 worker 全部命令在隔离 env 下运行且未使用这些路径（证据：工作区自生成 `settings.json`/`models-store.json`、`evidence/commands.jsonl`、F:/Pi 0 修改）；不排除外部 magpie/pi 工具、用户桌面 pi 或并行 worker 进程。**结论：不得声称“W4 未写用户配置”，也不得归因给 W4；交 lead 对账（REVIEW MAJOR-3）。**
- **FACT（版本未漂移）**：事件后删除副本、robocopy /MIR 重建，全树 13,579 文件 SHA256 比对 **0 缺/0 多/0 不同**；六包 package.json/package-lock 哈希与 W1 源树相同；六包 version+integrity 与 W1 表 MATCH。
- **UNKNOWN**：是否真实出网（无抓包/网络观测）；npm cache 命中与否。
- **处置**：此后所有会话强制 `--offline`；运行后检查 npm 树最近修改文件数 = 0；该事件**不得**写成“真实服务验证”。

### 7.2 INC-2：pi_lens_activate_tools 参数契约
- **FACT**：首次传入 12 个工具名 → 校验失败，错误列出 schema 仅接受 5 个 situational 工具（`ast_grep_search/ast_grep_replace/ast_grep_outline/lsp_navigation/lens_diagnostic_mark`）。这是**工具契约限制**（schema 设计），不是宿主/包缺陷。
- **FACT**：改传合法列表后成功；返回 “Available starting next turn.”（激活下一轮生效），同轮调用新工具仍报 not found。

### 7.3 其他边界
- **FACT**：`pi-lens` 4.4.8 认证范围 `>=0.86.1 <1.5.0` 不含 1.5.0，但无运行时硬拦截（W1 回源；本轮加载成功）⇒ “未认证可加载”，风险已知，交 W6-A 观察。
- **FACT**：web-access 的 `fetch_content` 对 `localhost` 默认拒绝，对 127.0.0.1 需 `ssrf.allowRanges` 配置；Android 上访问内网/本地服务需要显式配置（安全边界）。
- **FACT**：`pi-subagents` 默认 `asyncByDefault`：不传 `async:false` 会 detach；App 的团队页应区分 async 与非 async。
- **UNKNOWN**：模型驱动路径只覆盖 faux 脚本路径；真实供应商协议/认证/重试未验证。整个进程树网络行为未观测（W1 R1 限制延续）。

## 8. UNKNOWN 清单（需 W6-A 或后续授权）

1. 六包在 Android 手机/平板的加载/注册/主功能（全部）。
2. pi-web-access 真实搜索 provider/凭证、Android 出网策略/代理；`/websearch` App 拦截后的用户流程；Android 浏览器打开通道。
3. rpiv-ask 设备 UI 的四种对话框/多选退化/超时/并发；Android 输入法交互。
4. rpiv-todo 设备工具/命令、任务面板派生 UI、compact/tree 后 entry 回放。
5. pi-lens Android 上 13 工具逐项可用性（napi/cli 缺 android、LSP server 缺失；哪些纯 JS 可用需实测）、APK 体积/CPU 影响。
6. pi-powerline-footer 设备命令与 settings 写入路径（设备 `PI_CODING_AGENT_DIR` 与 App SettingsManager 一致否）、queue/stash/bash-mode 在 RPC 的完整分支。
7. pi-subagents Android 后台 spawn（node 垫片/piPackageRoot/真实 provider）、取消/重启/re-adoption、真实计费委派（需用户授权）。
8. 设备上 npm 安装六包的 integrity/版本漂移；设备 npm/settings 路径（W1: `<pihome>/npm`）。
9. 整进程树网络隔离证据（缺抓包/网络命名空间观测）。
10. `C:/Users/12648/.pi/agent/models.json` 22:48:57 / 23:48:59 / 00:20:54 三次变更与 `.pi/agent/mcp.json` 00:18:46 变更的归属（外部工具/并行 worker/用户桌面 pi 均不排除；需 lead 对账，勿展开凭证）。

## 9. W6-A 设备待验清单（手机 + 平板各自执行）

1. **环境/版本**：设备安装六包固定版本；`pi list`/包 manifest 逐版本核对 integrity；settings 只放六条 packages；确认设备 npm 根（`<pihome>/npm`）与 `PI_CODING_AGENT_DIR`；测试配置同轮清理并复读空态。
2. **引擎**：1.5.0 assetVersion 13 启动；`get_state/get_commands`；命令表 = 六包 42 条（+内建/llama/mcp）；工具表 = 六包 24 个。
3. **web-access**：真实网络/凭证授权后 `web_search`/`source_check` 一次真实调用（或明确 UNKNOWN）；`fetch_content` 对受控本地/公网 URL；`/websearch`、`/google-account` App 拦截提示；`/search` 空/有结果两态；SSRF/localhost 行为。
4. **rpiv-ask**：四种对话框 + 多选退化（`1,3; custom`）+ 取消 + 带 timeout 的对话框 + 两对话框并发 + 引擎重启 pending 清理；记录实际弹层与回执顺序。
5. **rpiv-todo**：create/update/list + `/todos`；App 任务面板派生（工具快照/entry）；overlay 不渲染提示；compact/tree 后回放。
6. **pi-lens**：13 工具逐项（先激活，注意下一轮生效）；确认哪些在 Android 可运行、哪些报缺原生/LSP；App 显示 `pi-lens-lsp` 状态与降级说明；`/lens-toggle` 等 9 命令。
7. **powerline**：9 命令；footer/header/editor 不渲染提示；`/powerline placement` 持久化后 App 设置页仍能读/写且不丢 `powerline` 键；queue/stash/bash-mode 明确提示不可用。
8. **subagents**：前台 `async:false` 真实委派（用户授权计费）；后台 `async` spawn 与 node 垫片；`PI_SUBAGENT_ASYNC_JSON` 解析 running/failed/completed；`/subagents-stop` 取消运行中 run；引擎重启后 run re-adoption；`/subagents-doctor`。
9. **App 宿主回归**：widgetKey 隔离（两个扩展同 placement）、ANSI strip、editorText 一次性消费、对话框 timeout/pending、异步快照解析、设置写回保留未知键。
10. **交付复核**：recovery APK 与三处哈希；测试残留清理；设备前台安全门与截图/UX 证据；六包主功能逐设备结论（无证据不写可用）。

## 10. 交付物与不可变项

| 项 | 值 |
|---|---|
| 本报告 | `docs/pi-1.5-handoff/W4/packages/W4-PACKAGES.md` |
| App 侧需求 | `docs/pi-1.5-handoff/W4/packages/proposals-for-app.md`（已交 w4-proto） |
| 输入绑定/漂移记录 | `docs/pi-1.5-handoff/W4/packages/INPUTS.json` |
| 证据 | `docs/pi-1.5-handoff/W4/packages/evidence/**`（80 文件；`evidence/SHA256.json` 全量哈希） |
| 补丁 | **无**（无 `patches/pkg`）；若 W6 选路线 B（lens 原生/引擎 footer），须记录上游基线 `f9a26365568127461c47a07a37dcb42c140a3ac5` 与维护方式 |
| 仓库/用户配置 | 未改 `pipocket` 跟踪文件（tracked changes=0）；`F:/Pi` 修改 0；W1 的 10 个 guard 文件内容哈希 MATCH；但 `.pi/agent/models.json`（22:48:57→23:48:59→00:20:54，91,214→116,952 B）与 `.pi/agent/mcp.json`（00:18:46，380 B）有窗口内外部分变更，**归属 UNKNOWN（不得归因 W4，也不得声称未写用户配置）**；未改六包源码 |
| 临时工作区 | `C:/Users/12648/AppData/Local/Temp/w4-pack-224340-4939`（保留供复核；清理由 lead/W6 决定） |