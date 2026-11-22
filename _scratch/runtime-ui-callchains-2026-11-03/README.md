# 第 2 轮补充：真实 UI 调用链与防重入审查

## 1. 本批覆盖率与结论口径

**FACT**：检索全部 65 个生产 Dart 文件的启停、会话切换、工作区切换及相关入口；工作区 65 个文件均与用户 ZIP 逐字节一致。细读并归档 18 个文件的相关调用链片段，不表示完整审查了这 18 个文件的全部职责。证据：`collect.py`、`audit.json`、保留原文件行号的 `source-excerpts.txt`。

**FACT**：入口范围包含引擎整页/聊天侧栏、会话整页/聊天侧栏、聊天 `/cd` 与 `/import`、目录选择器、MCP 保存后的重启、Shell 自动恢复与导航。服务端链路复核 EngineService、SessionManager、WorkspaceManager。没有阅读或操作凭证内容、没有使用 ADB、没有调用模型、没有修改生产源码。

**FACT**：此前两轮 45 次、25 次受控测试结果已回读核验，本轮未重跑，也未新增 Flutter 界面测试。以下区分：代码及绑定关系为 FACT；满足时序条件时的 UI 触发路径、风险和级别为 INFERENCE；实际手势耗时、安卓故障频率及真机效果为 UNKNOWN。

**INFERENCE / 当前结论**：已审调用链不存在覆盖启停、会话及工作区入口的统一防重入保护。存在局部按钮置灰、批量操作状态和模态路由，但都不足以排除已复现交错。R04 从前轮 **P1 建议调整为 P2**；R05 及 R05-start **保持 P2**。依据用户的 P1=高频故障口径：当前已证明受控故障和代码可达性，尚未证明高频；同一引擎视图的普通连点还受到局部保护。不能因 5/5 人为交错复现就推定日常高频。

## 2. 防重入保护与真实入口

下表绑定、检查条件和作用范围均为 **FACT**，行号相对于 `app/lib/`。

| 入口/层 | 实际保护 | 保护范围与缺口 | 源码证据 |
|---|---|---|---|
| 引擎整页启停/强制重启 | `vm.busy ? null : 回调`；方法同步设 busy=true，结束恢复 false | 重建后的同一视图按钮被禁用；方法本身没有 `if (busy) return`。不能写“所有引擎按钮无保护”，也不依赖同帧双击假设来证明竞态 | `ui/engine_page.dart:233–259,636,642`；重建 `:454–455`；按钮透传回调 `ui/primitives.dart:374,387` |
| 引擎页与宽屏聊天侧栏 | 各自一份 busy | 两处分别 `EngineViewModel()`，状态监听仅 notify，不同步 busy。页面共享服务实例，不共享操作锁 | `ui/engine_page.dart:61–63,93,102,137,382,1125,1337` |
| Shell 导航 | 直接切 `_index` | 不检查引擎 busy；引擎页和宽屏聊天页位于 IndexedStack。宽度 ≥1101 时聊天含独立 EnginePane | `main.dart:117–119,150–158,186–192`；`ui/nav.dart:166,222`；`ui/panes.dart:26–32`；`layout_breakpoints.dart:17` |
| 工作区卡片/按钮 | 直接 openPicker | 不检查引擎 busy、starting 或会话切换中状态；changeWorkspace 也没有设置或检查 busy | `ui/engine_page.dart:360–365,979–988,1041,1265–1271` |
| 目录选择器 | 整页路由；确认只检查本地 `_loading` | 覆盖下层界面时不能继续点下层按钮，但已开始的启动 Future 不被暂停。返回路径不检查引擎状态 | `dir_picker.dart:24–28,348–350` |
| 普通会话卡片 | `_busyLabel` 非空时禁用；同一个 currentSessionFile 点击 no-op | 普通 `_continue` 不设置 `_busyLabel`；等待 switchSession 时第二张卡片没有切换锁。`_loading` 是列表加载状态，切换方法直到 await 完成后才 reload | `ui/sessions_page.dart:69–70,103–105,257,721–727,847–865` |
| 批量操作 | `_busyLabel` 禁用当前浏览器的卡片/操作条，循环内逐次 await | 是真实的局部保护；整页和侧栏创建两个 SessionBrowser 状态，聊天 `/cd`、工作区卡片、另一浏览器不共享该标志。新建按钮也只检查 isRunning | `ui/sessions_page.dart:27,37,49,340,358,366–402,516,525,576,578,602,605,663–667` |
| 聊天 `/cd` | `_streaming` 时拒绝 | 没有 starting、会话切换 busy 或引擎页 busy 检查；本地命令在 `!isRunning` 检查之前执行。输入框清空不阻止随后输入下一条命令 | `chat_page.dart:1002–1028,1039,1062–1074`；发送绑定 `:1807,1814`；`ui/chat.dart:918,947,984,1011` |
| MCP 保存后重启 | MCP 页自己的 `_busy` | 与 EngineViewModel 无关；restartEngine 只按 isRunning 判断是否先 stop，然后 start。MCP 是 push 的整页路由，不能把此路径误写成“保存弹层未关闭时仍能直接点底层引擎页” | `settings_page.dart:1128–1130`；`ui/mcp_page.dart:31,68,91,107,127–130,218,223`；`mcp_manager.dart:102–107` |
| 核心管理器 | start 拒绝 running/starting；RPC 拒绝非 running；切换校验成功回执 | 这些是状态/结果校验，不是跨操作队列。stop 先发布 stopped 后等待；switchSession、enterWorkspace 均无共同串行入口或过期提交检查 | `engine_service.dart:270,696,764–777`；`session_manager.dart:180–186,195–209,445–478` |
| 根宿主 | ExtensionUiHost 转交 child，按扩展事件开交互框 | 没有额外包裹全局忙碌遮罩来补足上述保护 | `main.dart:77`；`extension_ui_host.dart:42–61` |

### R04-A：启动中停止

**FACT / 调用链**：`main.dart:106 autoResumeIfNeeded()` → `engine_service.dart:162–166`（恢复标记存在且未运行时）→ `start(userInitiated:false)`。此链不经过 `EngineViewModel.toggleEngine()`，因此不设置任何视图模型的 busy。引擎页回调 `ui/engine_page.dart:636` → `toggleEngine():237–239` 在 starting 时调用 stop。

**INFERENCE / 触发条件**：冷启动自动恢复尚在 `_proc` 赋值前的 await 中，用户进入引擎页点停止，即可进入此前 R04-A 时序；宽屏由侧栏启动、再到引擎整页停止也是另一条入口。前提是资产就绪、按钮可见、启动窗口足够长。**UNKNOWN**：真实设备启动窗口能否覆盖这些手势，需要独立 UI 测试；不能声称本轮实点复现。

### R04-B：旧退出污染新进程

**FACT / 调用链**：引擎整页“强制重启” `ui/engine_page.dart:642` → `forceRestart():249–255` → `await stop()` → 等待额外 400ms → `start()`。stop 内仅等待 300ms 后 kill，并未等待 exitCode（`engine_service.dart:774–777`）；退出回调使用全局状态和 pending（`:392–418`）。另有 MCP 保存后重启 `ui/mcp_page.dart:91/130` → `mcp_manager.dart:105–106`，以及工作区切换失败后的兜底 `session_manager.dart:473–474`，均无额外 400ms 等待。

**INFERENCE / 触发条件**：单次强制重启即可调用完整链，但发生 R04-B 还要求旧退出回调晚于新进程启动；额外 400ms 缩小窗口，不是退出完成屏障。该问题不依赖用户突破同一视图的 busy。**UNKNOWN**：真实 pi 退出及回调延迟分布尚未测量。

### R04-C：stop 的 300ms 等待中启动新进程

**FACT / 调用链**：宽屏引擎整页“停止” `ui/engine_page.dart:636` → `toggleEngine():239` → `stop():764` 发布 stopped → `:774` 等待。Shell 导航 `main.dart:190 → :117–119` 仍可切聊天；聊天侧栏是不同 vm（`ui/engine_page.dart:1125`），其按钮 `:1337` 的 busy 仍为 false；点击 → `toggleEngine():241` → `start()`，其状态检查 `engine_service.dart:270` 不拦 stopped。

**INFERENCE / 触发条件**：需在原 stop 的剩余 300ms 内完成切页并使新 start 进入受影响时序，才能得到此前“旧 stop kill 新进程”的结果；不能把同一按钮普通连点当作证据。另一个条件入口是工作区切换失败兜底（`session_manager.dart:473`）正在 stop，而 `changeWorkspace` 没有设 vm.busy（`ui/engine_page.dart:360–365`），此时同页启停也不被该操作置灰。**UNKNOWN**：真实手势耗时、失败兜底触发率及操作是否赶上窗口，仍需实测。

### R05：普通会话 A→B 及会话/工作区交错

**FACT / 调用链**：会话卡片 `ui/sessions_page.dart:721–723` → `_continue():847–857` → `session_manager.dart:180–185` → `get_state` 同步会话路径 → 异步读取目标头行 `:199–203` → 写工作区 `:207–209` → 最后才 `sessionChanged++`（`:186`）。普通 _continue 不设置 _busyLabel，也不先启动 _reload；同会话 no-op 只挡相同路径，不挡不同会话 A/B。

**INFERENCE / 可达性**：列表已加载、非多选、引擎运行时，A 尚在等待中点击不同的 B，可进入此前两次 switchSession 的受控交错，无需跨页或突破禁用按钮。B 完成后触发的列表 loading 不能撤销仍在进行的 A。宽屏下普通会话列表与聊天 `/cd` 同时可用（`ui/panes.dart:26–28`），也没有共享互斥；这证明存在跨入口并发路径，具体每一种交错的终态本轮未动态执行。

**FACT / setState 与刷新**：`sessionChanged` 触发聊天 `_refreshState`（`chat_page.dart:287–290`）以及引擎卡 `refreshWorkspace`（`ui/engine_page.dart:110,130,173`），它们都是读取/重绘，不会取消前一切换。聊天刷新直接提交 state 和历史（`chat_page.dart:428–448,460–471`），此路径也没有操作序号检查；此处只用于说明不能靠刷新补足互斥，不另报未经复现的聊天乱序问题。

### R05-start：启动时进入工作区

**FACT / GUI 链**：同页启动按钮设 vm.busy → 工作区卡/“更换工作区”仍有回调（`ui/engine_page.dart:988,1041`）→ `changeWorkspace():361` 打开目录页 → `dir_picker.dart:350` 返回路径 → `ui/engine_page.dart:363` 调用 `enterWorkspace`。该方法在 starting 时仍会写 currentPath/override，随后走非 running 分支（`session_manager.dart:449–455`）。

**FACT / 不经选择器的聊天链**：宽屏聊天侧栏点击启动 → 聊天输入已准备好的 `/cd <已存在目录>` → `ui/chat.dart:1011` / 键盘 `:984` → `chat_page.dart:1053,1067` → `:911–912` → `_cmdCd():1002–1028` → `enterWorkspace()`。本地命令处理先于 `chat_page.dart:1072` 的运行检查，_cmdCd 只拒绝 _streaming。

**INFERENCE / 可达性**：非流式状态、路径合法，且输入/选择完成于启动捕获 cwd 后、状态变为 running 前，即可进入此前 R05-start；目录选择器覆盖界面只能挡新点击，不能停止早已开始的启动 Future。预先输入 `/cd` 可避免在短窗口内完整输入路径，但真实命中概率仍未知。

**FACT / 显示口径**：`refreshWorkspace` 读取配置目录（`ui/engine_page.dart:173`），整页 `:1010`、侧栏 `:1277` 显示该值；`/pwd` 读取同一 currentPath 并称工具相对路径以它为准（`chat_page.dart:894–898`），没有查询运行进程 cwd。**INFERENCE**：在已复现的 A/B 分歧下，存在将配置 B 显示为当前工作区的实际呈现路径；不再仅仅是“需要查 UI 是否读取该值”的未知项。返回“下次启动生效”仍是真实文案，不改写为虚假“已进入”。未证明模型工具真的写错用户文件。

## 3. 严重级别与问题结论更新

| ID | 当前级别（INFERENCE） | 位置 | 结论与证据/调用链 | 触发条件与影响 | 修复方向 | 已知/新 |
|---|---|---|---|---|---|---|
| R04-A/B/C | P2；原 P1 建议下调 | `ui/engine_page.dart:233,249,382,636,1125,1337`；`engine_service.dart:270,392,764–777` | **FACT**：局部 busy 存在，跨 vm、自动恢复及非按钮重启不共享；三条链见上文，底层故障见既有受控日志 | **INFERENCE**：存在可从 UI 到达的必要调用顺序；仍需特定启动/退出/300ms 窗口。**UNKNOWN**：日常发生率、真实进程遗留 | 核心层统一管理启停操作与进程身份；UI 共享可观察忙碌状态。同入口置灰作为交互反馈，不代替核心层保护 | 既有缺陷；本轮补 UI 可达性与保护范围证据 |
| R05 会话切换 | P2，维持 | `ui/sessions_page.dart:721,847–857`；`session_manager.dart:180–209` | **FACT**：普通点击不设切换忙碌标志，await 期间其他卡片可继续调用；跨目录同步无过期提交检查 | **INFERENCE**：普通 A/B 操作可进入竞态；会话/工作区错配的底层复现仍成立。未据此推定数据丢失或高频 | 管理器层串行化会话与工作区的完整操作，或拒绝过期提交；UI 监听共享状态 | 既有缺陷；“UI 是否统一互斥”从 UNKNOWN 收敛为无统一保护 |
| R05-start | P2，维持 | `ui/engine_page.dart:988,1041`；`chat_page.dart:1062–1072,1028`；`session_manager.dart:449–455` | **FACT**：启动 busy 不禁用工作区入口；/cd 可在 starting 时处理；显示读 currentPath | **INFERENCE**：启动目录 A、显示/配置 B 的路径可达；仍需动作命中 cwd 捕获后的启动窗口 | 明确 starting 时的切换策略；若允许预设，下次目录与运行目录必须分别表达 | 既有缺陷；补充 GUI、聊天及显示链证据 |

**UNKNOWN**：没有真实用户触发频次或隔离 UI 压测数据，因此没有把这些问题归为“已验证高频”。若后续数据证明频繁阻断日常操作，可再升 P1；若证明确有不可越过的统一入口限制，也应按证据收窄可达性结论。本轮没有发现这样的限制。

## 4. 剩余验证与复核

以下均为 **UNKNOWN**；建议使用独立测试包/临时数据与本地固定响应进程，不在用户现有平板安装上试验：

| 优先级 | 用例名 | 需要断言的证据 |
|---|---|---|
| P2 | `same_vm_buttons_disable_during_lifecycle` | 操作开始后重建，两个引擎按钮确实禁用；保留局部保护的对照 |
| P2 | `wide_tabs_do_not_share_engine_busy` | 从整页停止切到聊天侧栏，记录两个按钮状态、事件时刻与实际 kill pid；测量能否命中 300ms |
| P2 | `session_cards_rapid_select_without_batch_lock` | 点击不同 A/B 时第二个回调确实进入；挂起 A 头行后断言最终会话、工作区和 UI 文案 |
| P2 | `workspace_picker_or_cd_during_starting` | 捕获 cwd 后挂起启动；工作区按钮或 /cd 可进入；检查实际进程 cwd 与显示/配置目录 |
| P2 | `restart_waits_for_old_exit_in_real_runtime` | 真实 Android 子进程旧退出晚于新启动时，状态、待响应请求、服务是否被污染 |

**FACT**：本次只新增本目录审查证据并更新根 TODO/CHANGELOG，未修改生产源码、原测试脚本或既有测试结果。`collect.py` 是来源与行号收集工具，不是 UI 行为测试；重新运行仅校验 ZIP/工作区一致性、归档源码片段和回读旧结果。

```powershell
python F:\workspace\pi-mobile\_scratch\runtime-ui-callchains-2026-11-03\collect.py
```

**INFERENCE / 复盘**：本轮关键是区分“某个按钮被禁用”“不同页面共享锁”“异步操作真正串行化”，并把模态路由的覆盖效果算进触发条件。既有证据与分类纪律足以覆盖，无需新增 AGENTS 规则或长期记忆。
