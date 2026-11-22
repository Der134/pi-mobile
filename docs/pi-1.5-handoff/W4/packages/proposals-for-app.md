# proposals-for-app.md — 六包结果对 App 侧的改动需求（交 w4-proto / W6-A）

日期：2026-11-04，Asia/Singapore。作者：w4-pack（task-2）。
本文是**需求与判据**，不是已实施代码；w4-pack 未改 `pipocket/app/lib/**`。实施归 w4-proto；W6-A 负责集成与设备复验。
证据前缀：`evidence/` = `docs/pi-1.5-handoff/W4/packages/evidence/`。所有结论按 AGENTS §5.7 标记 FACT/INFERENCE/UNKNOWN。

**证据环境（FACT）**：目标资产 = W3 candidate pi.tgz（sha256 `65fb4a06…f7baf8b8c`，pi 1.5.0）解压的 `pi-apk`；六包 = W1 隔离 npm 树固定版本（integrity 与 W1 表逐一 MATCH，见 `evidence/source/six-packages-integrity-check.json`）；Node v24.21.0；Windows x64；RPC `--mode rpc --no-session --offline`；模型驱动仅本地 faux（w1faux/w1-model，零计费）；web 受控端点为本机 127.0.0.1 HTTP。**不是 Android/真机证据**。

---

## A. extension_ui.dart（widgetKey / ANSI / editorText / 对话框 timeout）

### A1 SetWidget 按 widgetKey 存、按 key 清（阻断“同 placement 互相覆盖”）
- **事实（FACT）**：pi 1.5.0 的 `extension_ui_request` setWidget 帧同时带 `widgetKey` 与可选 `widgetPlacement`；宿主必须按 key 存/清。实测帧（`evidence/logs/p2b-dialog-edge-summary.json` 的 ffFrames、`p3p4-summary.json` todo widgetFrames、`p4b-lens-summary.json`）：
  - 两个自定义 widget 同 placement 缺省：`{widgetKey:"w4-widget-a", widgetLines:[...ANSI...]}`、`{widgetKey:"w4-widget-b", widgetLines:[...]}`；
  - 启动/关闭清帧：`{method:"setWidget", widgetKey:"powerline-top"}`（无 widgetLines、无 placement）、`powerline-secondary/bash-transcript/status/pending-send/queue-preview/last-prompt`、`subagent-async`、`rpiv-todos`。
- **现状（FACT，回源）**：`app/lib/extension_ui.dart:88-98,165-170,188-193` 的 `SetWidgetRequest` 不带 widgetKey，bridge.widgets 以 placement 为键；`ui/engine_page.dart:911-915` 直接逐行 Text。
- **需求（INFERENCE→实现判据）**：
  1. `SetWidgetRequest` 增加 `widgetKey`（String，缺省用 `'(no-key)'` 占位，不得回退到 placement 覆盖）；
  2. `bridge.widgets` 改为 `Map<String, WidgetState{lines?, placement}>`；`widgetLines == null` 只删该 key；删除 key 不存在时 no-op；
  3. **不得**用 placement 作为主键或清空单位；不得把“收到某 key 的 clear”当作识别终端组件/工厂组件的依据（R3 条件）；
  4. 验收：脚本同时发 `w4-widget-a`/`w4-widget-b`（同 placement）→ 两个都保留；发 `w4-widget-a` clear → 只剩 b；7 个 powerline key 启动清帧互不影响。

### A2 ANSI 清理
- **事实（FACT）**：`setStatus` 帧 statusText 含 ANSI，例：`"\u001b[39m\u001b[2mLSP Inactive\u001b[22;39m"`（pi-lens status，`evidence/logs/p3p4-summary.json` statusFrames；W1 亦记录）；setWidget lines 也可含 ANSI（web-activity 用 theme.fg；本轮回环帧 `w4-a red` 带 `\u001b[31m…\u001b[39m`）。
- **需求**：显示层（engine_page/extension 面板）统一 strip ANSI（CSI/OSC 最小集）；**原始 frame 仍保留**（EngineLog/证据不得清洗）。
- **验收**：含 ANSI 的 status/widget 展示无 ESC 字符，原始帧 JSON 逐字节保留。

### A3 editorText 一次性消费 + 挂载回读（与 w4-proto 协调，避免重复实现）
- **事实（FACT）**：`set_editor_text` 是 fire-and-forget；`app/lib/extension_ui.dart:109-116,196-197` 写入 `editorText`；`chat_page.dart:271-274` 在 initState 订阅后直接写 `_input.text`，bridge 缓存无回读；聊天页未挂载时事件丢失。本轮实测帧：`{method:"set_editor_text", text:"W4 editor text"}`（`p2b-dialog-edge-summary.json` ffFrames）。
- **需求**：
  1. bridge 提供**一次性消费**接口（如 `takeEditorText()`），读取后清空；聊天页挂载时先回读；
  2. 已挂载实时接收路径保留（直接写输入框），但消费后不得重复应用；
  3. 空字符串语义：清空输入框且视为已消费（不得回填旧草稿）；
  4. 会话/引擎切换时丢弃旧文本（`cancelAll` 已清 editorText，保持）；
  5. 验收：四场景（已挂载实时/未挂载后挂载/空串/切换引擎）逐一有纯 Dart 测试。

### A4 对话框 timeout 字段与 pending 清理判据
- **事实（FACT，本轮实测）**：带 timeout 的 dialog 帧含 `timeout`（实测 `{method:"select", title:"W4 timeout title", options:["T1","T2"], timeout:2500}`）；**超时在引擎侧自动解决**：2.5s 后 dialog 返回 undefined，工具/命令收到 `result=undefined elapsed=2510`（`p2b-dialog-edge-summary.json`），客户端无需回执；**迟到回执**被引擎忽略（无 error 帧、无崩溃；同证据 session1 帧记录）。
- **现状（FACT）**：`extension_ui.dart` 未解析 timeout 字段，也无超时本地清理；`ExtensionUiHost` 弹层不会自动关闭；R4 条件记载 App 只有 `pending.remove(id)` 为空才返回 null。
- **需求（判据）**：
  1. `ExtUiRequest` 增加 `int? timeout`（dialog 帧解析）；
  2. 宿主在 timeout 到期时关闭对应弹层并从 pending 移除（避免用户对已失效对话框继续操作）；
  3. pending 清理判据：超时→本地移除；引擎停止/重启→`cancelAll()`（已有，须在停止路径调用并复验）；收到 `extension_ui_response` 前无 pending 记录→不回发；
  4. 验收：timeout 弹层在 ≈timeout+0.5s 内消失；此后用户操作不产生第二份回执；引擎重启后旧 id 回执不发送。

## B. extension_ui_host.dart（并发/超时/取消）

- **事实（FACT）**：引擎允许两个对话框**同时挂起**；宿主可**倒序回执**：实测 `/w4-ui concurrent` 同时出 select(A1/A2) + confirm(B)，先回 confirm 再回 select，结果 `["A2",true]`（`p2b-dialog-edge-summary.json`）。select 取消返回 `{cancelled:true}`；ask_user_question 取消 → 工具结果 `cancelled:true / "User declined to answer questions"`（`p2-ask-summary.json` 2b）。
- **需求**：
  1. 两个并发弹层各自独立（按 id 关闭/回执），不得“关一个取消全部”；
  2. 引擎停止时全部弹层关闭并回 cancelled（现有 cancelAll 的 UI 侧配合）；
  3. 超时按 A4 关闭单层；
  4. **不要求** App 为 rpiv-ask 单独实现多选 UI：multiSelect 在 RPC 退化为 input 文本输入（帧 title 含 “comma-separated” 指令，placeholder `1,3; custom answer`），现有 TextField 宿主可用；验收：回答 `1,3; plus custom text` 回传后工具 details.selected/answer 正确（引擎侧已实测）。
- **验收**：并发倒序、取消、超时、引擎重启四项均有控件级测试（Flutter widget test 不可用则以纯 Dart 逻辑 + 设备手测交 W6-A）。

## C. ui/engine_page.dart（扩展信息面）

### C1 按 widgetKey/statusKey 渲染 + ANSI（同 A1/A2）
- 判据：每个存在的 key 一行；clear 只清该行；无 ANSI；不把 clear 呈现为“组件丢失”。

### C2 解析 `PI_SUBAGENT_ASYNC_JSON:` 快照（pi-subagents 0.84 唯一可靠异步数据面）
- **事实（FACT）**：后台/异步 run 期间 setWidget `subagent-async` 的 widgetLines 为单元素 `["PI_SUBAGENT_ASYNC_JSON:"+JSON]`（`p6-subagents-summary.json` background.asyncFrames，19 帧，含 running→failed 状态迁移；children[].model=`w1faux/w1-model`）；前缀/结构来自 0.84 `src/runs/background/async-status-snapshot.js`（`encodeAsyncStatusSnapshotWidget`）。
- **需求**：解析前缀 JSON → 渲染 runs[]（id/label/state/startedAt/endedAt/children）；`omitted.byteLimitExceeded` 时提示“快照被截断”；clear 帧清空该面板。
- **验收**：脚本化帧（已完成/失败/运行中）→ UI 三态正确；快照状态优先于 run 目录推断（见 D2）。

### C3 固定能力说明（静态清单，不以帧推断）
- 逐包固定说明（依据 W1 固定版本源码 + 本轮实测）：
  - pi-powerline-footer 0.22.0：footer/header/editor/custom 为终端组件，RPC 不产生任何帧（本轮 0 个此类帧；`p5-powerline-summary.json` factoryOnlyMethods=[]），App 显示“终端状态栏/编辑器在 App 不渲染；状态信息见本页/会话统计”。
  - rpiv-todo 2.15.0：overlay 是工厂 widget，RPC 只发 clear（`p3p4-summary.json` todo.widgetFrames 仅 1 帧无 widgetLines）；显示“终端叠加层不显示，任务面板见下方（工具卡/快照）”。
  - pi-lens 4.4.8：`setWidget("pi-lens")` 被自身 mode 门禁抑制（RPC 不发）；只显示 `pi-lens-lsp` status 文本。
  - pi-web-access 0.46.0：`web-activity` 是字符串数组 widget（可传），按 widgetKey 渲染即可；行内 ANSI strip。
- **验收**：5 个受影响包在扩展面板各有至少一条可见说明；说明文案不得声称“已检测到工厂组件”。

## D. async_runs.dart / team_runs.dart（pi-subagents 0.84 数据面）

- **事实（FACT，本轮真实后台 spawn 产物）**：根目录 `<TMP>/pi-subagents-user-12648/`（0.84 命名；`chat_page.dart:2108` 的 `_loadAsyncRuns` 只匹配前缀 `pi-subagents-` 仍命中；`async_runs.dart` 仅约 376 行，无 :2108），其下 `async-subagent-runs/<runId>/` 文件：
  - `subagent-log-<runId>.md`：`- **Mode:** single`、`- **CWD:** …`、`- **Started:** ISO`、`- **Ended:** ISO`、`- **Duration:** 449ms`、`- **Session:** …\run-0\session.jsonl`（字段名与 `async_runs.dart` 的 `_field(logText,'Mode'/'Started'/'Ended'/'Duration'/'Session')` 兼容）；
  - `process-terminal.json`：`{version:1,state:"observed",runId,instances:[{kind:"runner",exitCode:0,signal:null}],resumeDisposition:"unavailable"}`；
  - `output-0.log`（本次失败 run 为 0 字节）、`status.json`、`events.jsonl`、`mission.json`、`control/*-inbox-closed.json`、`.active-runs/`、`.terminal-runs/`；
  - 证据：`evidence/logs/p6-subagents-summary.json`（runArtifacts）、会话内 shell 输出的 run 目录清单与文件原文。
- **关键差异（FACT）**：本次 run **失败**（scout 子代理模型 `w1faux/w1-model:low` 在 spawn 的运行器中不存在 → `subagent-log` Summary “Model not found”），但 `process-terminal.json` 的 runner `exitCode: 0`、且 log 有 Ended/Duration ⇒ 现有 `_state()` 会判 **已完成**；而 `PI_SUBAGENT_ASYNC_JSON` 快照明确 `state:"failed"`。
- **需求（INFERENCE）**：
  1. `async_runs.dart`：目录前缀兼容 `pi-subagents-*`（现状 OK）；新增读取 `status.json`（或 events.jsonl）判定步骤失败，优先于 exitCode；
  2. 更稳方案：引擎页/团队页以 `PI_SUBAGENT_ASYNC_JSON` 为权威状态（App 已有 extension_ui 通道），文件扫描作为详情补充；
  3. `team_runs.dart`：0.84 前台结果 details 结构为 `{mode,runId,results:[{index,agent,exitCode,outputState,usage,model,artifactPaths}], missionId…}`；异步回执 details 为 `{mode,runId,asyncId,asyncDir,launchContractDigest,…}`。现有从 tool 卡 args/output 推导不回归；建议补“async 运行中/失败”展示使用 asyncId。
  4. 验收：用 `evidence/logs/p6-subagents-summary.json` 的真实文件样本（可复制为测试夹具）做纯 Dart 解析测试：已完成/失败/运行中/启动中（pending）四态；失败 run 不得显示“已完成”。
- **UNKNOWN**：Android 上 0.84 后台 spawn（node 垫片 + piPackageRoot + 真实 provider）未验证；W6-A 必须补验，不能以本轮桌面 spawn 结构证据代替。

## E. settings.json 写入协调（powerline；SettingsManager 所有权）

- **事实（FACT，回源 + 实测）**：pi-powerline-footer 0.22.0 的 `/powerline placement|preset` 直接写 settings.json，绕过 SettingsManager：
  - `index.ts:618-642` `writePowerlineSetting`：读全局 `<PI_CODING_AGENT_DIR>/settings.json` 与项目 `<cwd>/.pi/settings.json`；**若项目文件已有 `powerline` 键→写项目文件，否则写全局**；两者都 JSON.parse 失败则拒绝写（不覆盖损坏文件）；
  - `paths.ts:19-26`：全局路径 = `PI_CODING_AGENT_DIR` 或 `~/.pi/agent`。
- **实测（FACT）**：全局 settings 预置 6 packages + `w4Sentinel` + `model`，执行 `/powerline placement above` 后：packages/sentinel/model 全部保留，新增 `powerline:{preset:"default",placement:"above"}`（`evidence/logs/p5-powerline-summary.json` globalScope）。项目 `.pi/settings.json` 预置 `{powerline:{preset:"minimal"},projSentinel}`，执行 `/powerline placement below` 后：项目文件保留 preset/sentinel 并更新 placement，全局字节未变（同证据 projectScope）。
- **需求（w4-proto / W6）**：
  1. App 的 SettingsManager 写 settings.json 时必须**保留未知键**（读-改-写合并，不得整体替换）；新增回归测试：写入一次 App 设置后，`powerline` 与哨兵键仍在；
  2. 若 App 与扩展并发写，按“最后写者合并”而不是替换；对 `/powerline` 命令，App 只在聊天页透传（disposition handled），不重复持久化；
  3. 文档化所有权：`powerline` 键归扩展写，App 只读展示；`packages` 等归 App/SettingsManager；
  4. 验收：`/powerline placement` 后 settings.json 其他字段不丢；App 改设置后 `powerline` 字段不丢；损坏 JSON 时扩展拒绝写（已有行为）不得被 App 覆盖成半份。
- **UNKNOWN**：设备侧 pi 的 user npm/settings 路径与桌面不同（W1: 设备 npm 根 = `<pihome>/npm`）；W6-A 需在设备确认 `PI_CODING_AGENT_DIR` 与 App 的 SettingsManager 指向同一文件。

## F. Android 降级/拦截点（web-access；命令级）

- **事实（FACT，源码 + 实测）**：pi-web-access 0.46.0 注册 5 工具 + 4 命令（`index.ts:1429,1984,2005,2196`；`registerCommand` 于 2306/2573/2615/2663；本轮 get_commands 4 条）。命令依赖：
  - `/websearch`：打开“web search curator”终端交互界面（`loadCuratorBootstrap` + TUI），RPC 下 `custom()` 返回 undefined ⇒ **Android/App 不可用**（明确提示，不静默）。
  - `/search`：浏览已存搜索结果，使用 `ctx.ui.select`（RPC 可弹，App 已有 select 宿主）⇒ **可用**。
  - `/curator`：切换 workflow 设置（headless 配置读写）⇒ **可用**（无 UI 依赖，本轮 disposition=handled 类证据来自命令表/源码）。**注意（REVIEW MAJOR-2）**：不要因为“curator 浏览器视图”而拦截 `/curator`——浏览器视图属于 `/websearch` 与 `web_search` 工具流程；`/curator` 与它不是同一路径。W1:108 对 `/curator` 的表述属过度外推，w4-proto 的补丁/测试不得把 `/curator` 写成不可用或加降级提示。
  - `/google-account`：读 Chromium 浏览器 cookie profile（Android 无该 profile 路径）⇒ **不可用**，提示“需桌面浏览器登录 Gemini Web；Android 不支持”。
  - 工具：`web_search`/`source_check` 需 provider 凭证（本环境无凭证时返回明确错误：“OpenAI web search unavailable… set openaiApiKey…”；未发起真实请求，见 `p1-web-summary`）；`fetch_content` 可本地/外网抓取（本轮 127.0.0.1 受控端点成功：readable 模式 133B，标题/正文标记正确；`localhost` 默认被 SSRF 拒绝：“Blocked internal hostname: localhost”）；`get_search_content` 依赖先前搜索缓存（可本地验证返回“无结果”类错误）；`web_enable` 动态激活工具（Pi≥0.86 条件已满足）。
  - 打开浏览器降级：非 win32/darwin 分支 `spawn("xdg-open",[url])`（`index.ts:540`），Android 无此命令 ⇒ ENOENT 被调用方 catch；相关功能应提示“Android 无系统浏览器打开通道”。
- **App 拦截点建议（INFERENCE）**：
  1. 聊天页命令发送前按固定白名单拦截：**仅** `/websearch`、`/google-account` → 本地提示（`_notices`，不发给引擎，不出网），文案依据 = 上述源码能力；`/search`、`/curator` 放行（**不得拦截 `/curator`**，REVIEW MAJOR-2）；
  2. 扩展面板显示“联网工具需要供应商密钥（web-search.json）；Android 不支持浏览器 cookie；`/websearch` 的终端搜索选单在 App 内不可用（`/curator` 的 workflow 配置切换不受影响）”；
  3. `curatorRemote` 配置（0.0.0.0 暴露）在 App 设置面禁止/警示（W1 §3.1）。
- **验收**：两个拦截命令有本地提示且不产生引擎 prompt 帧；`/search` 空结果仍走 select/notify 正常；`fetch_content` 对本地 HTTP 端点的成功/SSRF 拒绝两类错误可见。

## G. 六包一致性回归（W6-A 用）

1. 加载/注册：34 工具（24 扩展）/57 命令（45 extension-source；其中六包 42 条）——新宿主若改变扩展加载路径须重测（`evidence/logs/p0-registry.json`）。
2. 命令集回归：web 4 / todo 1 / lens 9 / powerline 9 / subagents 19（+2 llama/mcp，+probe 1 仅夹具）。
3. 主功能五格：见 `W4-PACKAGES.md`；设备侧全部 UNKNOWN，需 W6-A 用真实 provider/真实网络补验。

## H. 不要做的事

- 不得把“收到 clear 帧”当作“该扩展有终端组件/工厂组件”的检测依据（R3）；
- 不得用 App 自绘制 footer/editor 冒充 powerline 主功能完成；A 路线 = 信息等价 + 明确不渲染，逐项数据来源/更新时机见 W4-PACKAGES §4.5；
- 不得在未验证情况下声称 subagents 后台 spawn 在 Android 可用（本轮桌面 spawn 结构可达但子进程模型解析失败；设备 UNKNOWN）；
- 不得修改六包源码来“消除”终端组件限制（无必要的包补丁；如需 B 路线须记录上游基线 `f9a26365568127461c47a07a37dcb42c140a3ac5` 与维护方式）。