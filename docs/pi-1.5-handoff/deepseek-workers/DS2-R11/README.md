# DS2-R11：六扩展在平板上的登记、加载与可调用面证据（2026-11-09）

> 上一轮：[DS2-R10](../DS2-R10/README.md)（停止-启动竞态修复）。本轮**无 App 代码改动、无新 APK**；
> 设备 = 实体平板 `02888C1205441540`，被测包 = R10 已装包 `com.pipocket.pipoc.leadrecheck.debug`
> （base.apk sha `73c4d6bd…`，R10 交付物）。

## 1. 本轮目标

把"六扩展"从**设备上存在**推进到**同一安装包内可证实的登记 + 加载 + 可调用面**：
用测试扩展 `probe-six.ts`（命名带 probe- 前缀）在 `session_start` 时读取 pi 的
`pi.getCommands()` / `pi.getAllTools()` / `pi.getActiveTools()`，把每条命令与工具的
`sourceInfo`（来源包名+版本）落到 `/data/.../files/probe-six.log`；再用 App 输入框发送扩展命令，
从引擎日志的 `[ext-ui notify]/[ext-ui setStatus]/[ext-ui setWidget]` 帧取证。

## 2. 部署（FACT）

- 设备上 `files/npm/pipocket-extensions/node_modules` 已存在六包（版本逐一读取 package.json 核实）：

| 包 | 版本 | 入口（pi.extensions） |
|---|---|---|
| pi-lens | 4.4.8 | ./dist/index.js（+ skills） |
| pi-powerline-footer | 0.22.0 | ./index.ts |
| pi-subagents | 0.84.0 | ./bundle/index.js（+ skills/prompts） |
| pi-web-access | 0.46.0 | ./dist |
| @juicesharp/rpiv-ask-user-question | 2.15.0 | ./index.ts |
| @juicesharp/rpiv-todo | 2.15.0 | ./index.ts |

- 测试配置（当轮结束后已删除，快照见 `evidence/tablet/r11-settings-with-six-packages.json`）：
  `settings.json` 的 `packages` = 上述六个 `npm:<pkg>@<ver>`；`engine_args.json` 仅注册 probe-six 并给 `PROBE_LOG`。
- 引擎启动后打开会话（聊天页）触发 `session_start`，探针落盘 4 条记录（commands/all_tools/active_tools/session_start）。

## 3. 加载与可调用面（FACT，`evidence/tablet/r11-probe-six.log`）

总量：**commands 56**（extension 44 / prompt 6 / skill 6）；**all_tools 34**（builtin 10 + 扩展 24）；
**active_tools 28**。逐包归属（`sourceInfo.source` 即 `npm:<pkg>@<ver>`，来自 pi 自身注册表）：

| 扩展 | 工具（all_tools） | 命令（get_commands） | 关键证据 |
|---|---|---|---|
| pi-lens 4.4.8 | **13**：lens_diagnostics, symbol_search, effective_config, project_report, module_report, read_symbol, read_enclosing, pi_lens_activate_tools, ast_grep_search, ast_grep_replace, ast_grep_outline, lsp_navigation, lens_diagnostic_mark | **13**（lens-toggle…lens-allow-edit + 4 个 skill 命令） | 同上 + 前轮矩阵 21 条 tool_result |
| pi-powerline-footer 0.22.0 | 0（TUI 组件型） | **9**：cd, reply, queue, powerline, stash-history, bash-mode, powerline-perf, bash-reset, vibe | 6 个 widget 帧 + `/powerline-perf` notify |
| pi-subagents 0.84.0 | **4**：subagent, contact_supervisor, bg_wait, subagents_enable | **27** | `/subagents-doctor` 触发 `subagent-slash` 状态帧；subagent-async widget |
| pi-web-access 0.46.0 | **5**：web_search, source_check, fetch_content, get_search_content, web_enable | **4**：websearch, curator, google-account, search | 加载面有；调用面见 §5 UNKNOWN |
| rpiv-ask-user-question 2.15.0 | **1**：ask_user_question | 0 | 加载面有；调用面见 §5 UNKNOWN |
| rpiv-todo 2.15.0 | **1**：todo | **1**：/todos | `/todos` notify 原文见 §4 |

> 说明（INFERENCE）：App 引擎页的"扩展 ×1 / 工具 ×10"是 App 本地对 `engine_args` 扩展与 builtin 工具的计数，
> **不是**六包计数；六包的权威证据是 pi 注册表的 sourceInfo（本表）。

## 4. 运行/调用证据（FACT，引擎日志帧，`evidence/tablet/r11-engine-full.log`）

1. **/todos（rpiv-todo）**：`19:00:19` 与 `19:01:56` 两次
   `[ext-ui notify] {"method":"notify","message":"No todos yet. Ask the agent to add some!","notifyType":"info"}`
   ⇒ 命令被扩展执行并回执。
2. **/lens-health（pi-lens）**：`19:02:17` notify 长文：`🩺 PI-LENS HEALTH … Tools enabled: ast_grep_search,…,
   Event loop: worst genuine block 0ms (session) · p99 25.3ms · Memory: RSS 161MB …`
   ⇒ 命令执行并读取到真实运行时数据（非静态文案）。
3. **/powerline-perf（powerline-footer）**：`19:05:36` notify
   `Set POWERLINE_DEBUG_PERF=1 and reload to enable editor profiling`。
4. **powerline 组件面**：每次引擎启动后连续收到 6 个 widget 帧（powerline-top/-secondary/-bash-transcript/-status/-pending-send/-queue-preview）
   与带内容的 `powerline-status.widgetLines`（"model unknown/unknown · thinking off / context 0/0 · cost $0 · subagents $0 / cwd …"）。
5. **/subagents-doctor（pi-subagents）**：`19:04:56` 出现 `subagent-slash running...` 状态帧后清除；另有
   `subagent-async` widget 帧。命令确实在子代理扩展内跑了，但**未捕获文本回执**。
6. 本地命令零模型调用（FACT）：App 提示"「/」本地命令零费用，永不发送给模型"；当前**未配置模型**
   （App 显示"未配置模型"、provider unknown），`/google-account` 类未识别输入只得到 `Unknown provider: unknown` 失败回执，
   无任何真实模型/计费调用。

## 5. UNKNOWN（缺什么才能判定）

1. **pi-web-access 主功能调用**（web_search/fetch_content 的真实检索或本地端点抓取）未实测：本轮 `/google-account`
   未见 notify/状态帧，无法判定是"无账号静默"还是"命令未匹配"；缺网络受控端点或凭证无关的本地抓取用例。
2. **rpiv-ask-user-question 的工具调用**未实测：`ask_user_question` 需要模型回合触发对话框；当前无可用模型 provider。
   缺一个 faux provider 回合（或 RPC 注入 prompt）与对话框自动应答。
3. **powerline/ask-user 的界面落点**：RPC 模式下 App 按固定兼容清单不渲染 powerline 组件、todo overlay 只发清除帧；
   本轮未逐帧断言 App 侧"降级提示/工具卡"的可见性。
4. 六扩展在**手机**与正式 release 包上的同等证据：未做。
5. 原始两次"清理超时"根因：仍 UNKNOWN（R10 已记录）。

## 6. 收尾（FACT）

- 已删除：`files/pihome/extensions/probe-six.ts`、`files/engine_args.json`、`files/probe-six.log`；
- 已复原：`settings.json` 移除 `packages`（复读无 packages 键）；
- 复读：App 正常前台、无 pi/libnode/ast-grep 进程、无前台服务残留；
- 六包目录保留在 `files/npm/pipocket-extensions/node_modules`（本轮未删，属于引擎安装资产；未登记即不加载）；
- 未触碰正式包 `com.pipocket.pipoc`、用户数据、其他 worker 交付与共享文档。

## 7. 交付清单

- `scripts/probe-six.ts`（测试扩展源码）与 deploy/采集/清理脚本
- `evidence/tablet/`：探针原始日志（r11-probe-six.log）、引擎日志、命令发送回放 JSONL 与截图、
  settings 快照、失败对照（首轮未触发 session_start 的 six-load-185510）
- `checks/SHA256.json`
