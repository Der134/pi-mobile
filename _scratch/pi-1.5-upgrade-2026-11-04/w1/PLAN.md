# W1 计划（ds-plan-loop）

日期：2026-11-04（Asia/Singapore）。目标一句话：**在不改桌面用户配置的前提下，产出可回源的六包（+本地 magpie.ts 第 7 实例）清单、三环境分离的加载/注册/调用/交互证据，以及交给 W4 的最小适配与文件需求。**

## 输入（已读）

- 根 `AGENTS.md`、`PROJECT.md`、`TODO.md`、`MEMORY.md`（架构约定）、`docs/pi-1.5-dispatch-v3-2026-11-04.md`、`docs/pi-1.5-upgrade-plan-v2-2026-11-04.md`、W0 审计、W0 复核、`_scratch/pi-1.5-plan-review-2026-11-04/extensions/findings.md`。
- App 宿主源码：`extension_ui.dart`、`extension_ui_host.dart`、`engine_service.dart`、`chat_page.dart`、`ui/engine_page.dart`、`resource_catalog.dart`、`local_commands.dart`、`async_runs.dart`、`team_runs.dart`。
- 桌面扩展源码：`C:\Users\12648\.pi\agent\npm\node_modules\{pi-web-access,@juicesharp/rpiv-ask-user-question,@juicesharp/rpiv-todo,pi-lens,pi-powerline-footer,pi-subagents}`；第 7 实例 `C:\Users\12648\.pi\agent\extensions\magpie.ts`。
- pi 1.5.0：`F:\Pi\node_modules\@earendil-works\pi-coding-agent`（1.5.0，嵌套依赖 1.5.0）；旧移动引擎 1.3.0：`pipocket/app/assets/engine/pi.tgz` 内 `pi-apk/dist/modes/rpc/rpc-mode.js`。

## 步骤、动作与验收

| # | 动作 | 验收（可观察） | 状态 |
|---|---|---|---|
| 1 | 冻结基线：根/pipocket HEAD、输入 sha256、桌面 `.pi` guard 哈希、adb 设备、App 版本/资产声明 | `evidence/ENVIRONMENT.json` 写入且字段非空；设备列表为空须如实记录 | 完成 |
| 2 | 只读核对 6 包元数据与完整性：完整包名/精确版本/entry/engines/peer/lock integrity/npm tree | 6 包版本与 lock integrity 全部落盘；peer 缺失仅限 host-provided | 完成 |
| 3 | 逐包源码取证：tools/commands/shortcuts、对话框、状态/组件、pi-ai 符号、child_process/原生/网络/权限 | 每条结论有 `file:line`；纯展示包按可见主功能验收 | 完成 |
| 4 | App 宿主取证：9 种 extension_ui、widgetKey vs placement、set_editor_text 消费、命令转发、subagents 数据面、无 ANSI 处理 | App 侧每条有 `file:line`；未实现项需 grep 为 0 | 完成 |
| 5 | pi 1.5.0 隔离运行 A：复制桌面 npm 到临时 agent 目录（不复制凭证），加载 6 包，RPC get_state/get_commands | 44 条 extension 命令、169/167 总命令；stderr 为空；日志 `runtime-a-*` | 完成 |
| 6 | 隔离运行 B：零模型命令 `/todos`、`/lens-toggle`、`/powerline` | `disposition=handled` + notify/setWidget 帧；`runtime-b-commands.json` | 完成 |
| 7 | 隔离运行 C/D/E/F：本地 faux provider 触发 `todo`、`ask_user_question`、pi-lens 工具、`subagent` guide | todo 结果 + ask 的 select 往返 + lens 激活后结果 + subagent 结果；零真实网络/计费 | 完成 |
| 8 | widget/footer/header/editor/custom 数据面：扩展调用来源 + pi RPC 行为（1.5.0 与旧 1.3.0 对照） | 工厂丢弃、no-op 清单、可传输字段逐条有源码行；`runtime-*` 帧佐证 | 完成 |
| 9 | 写 `W1-EXTENSIONS.md`：逐包现状/证据/最小适配/未验证/W4 文件需求 + 三环境矩阵 | 6 包 + magpie 均有结论；设备项 UNKNOWN/UNVERIFIED；不含“六包可用”结论 | 完成 |
| 10 | 收尾：复核桌面 `.pi` 未变、证据路径、结论抽检回源 | guard 哈希与开工一致；抽检 ≥6 条行号回源 | 完成 |

## 计划批判（fresh pass，仅读目标与计划）

- **漏掉的步骤？** 初版漏了「旧移动引擎 1.3.0 的 RPC 行为对照」——已补为步骤 8 的对照项（从 `pi.tgz` 提取 rpc-mode，证明 1.3.0 与 1.5.0 同为工厂丢弃/no-op，避免把旧引擎行为当假设）。也补了「桌面配置 guard 哈希前后对照」，否则只读承诺无法验收。
- **未核实的假设？** 初版假设「隔离 agent 目录 = 完全隔离」；实测发现 pi 仍会加载 `~/.agents/skills`（117 条 skill），因此隔离只对 `.pi/agent` 有效，不能宣称完全隔离——已在报告写为限制。另一假设「pi 1.5.0 会让扩展失败即退出」未证实；实测 6 包全部加载、stderr 空，该假设不成立（不再据此设计结论）。
- **更短路径？** 曾考虑用真实模型调用验证工具，但那会产生真实计费且不可复现；改用本地 faux provider 走真实 pi RPC 工具链，零网络零计费，路径更短且证据更强。保留 `/websearch` 未执行（会起本地 server + 尝试打开浏览器），以源码与注册证据替代，并在未验证项明确。

## 执行记录

- 隔离根：`C:\Users\12648\AppData\Local\Temp\pi-w1-2026-11-04`；仅复制 `agent\npm`，未复制 `auth.json`/`models.json`/`sessions`；settings 只含 6 条 packages。
- Node：`D:\Programs\nodejs\node.exe` v24.21.0；pi CLI：`F:\Pi\node_modules\@earendil-works\pi-coding-agent\dist\bundle\cli.js` 1.5.0。
- 证据：`evidence/runtime-a-load.json`（加载/注册）、`runtime-b-commands.json`（命令）、`runtime-c-todo.json`、`runtime-d-ask.json`、`runtime-e-lens.json`、`runtime-f-subagents.json`、`runtime-a-probe.json`、`ENVIRONMENT.json`。
