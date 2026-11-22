# 第 2 轮补充：R04、R05 与退出末帧受控复现

## 1. 本批覆盖率与实验边界

**FACT**：本报告仅更新三个运行时结论，不重审文档问题。最终执行 9 个用例 × 5 次 = 45 次；逐次 exit=0、stderr 为空、存在有效断言且清理完成，无 SKIP。依据：`results.json`、`verification.json:2`；便于阅读的逐次输出见 `trace.log`。

**FACT**：运行环境为 Windows、本机 Dart 3.13.4。测试源码取自用户提供的 `PiPocket-Review-2-Code.zip`，SHA256 为 `a9d372f02b4bbc28f44d903ce48cf867adbbf889776919aea1789bd5c146d490`。版本/提交 `94c8dcc` 沿用用户给定基线，ZIP 自身不能证明提交身份。

**FACT**：复制至系统临时目录的 `engine_service.dart` 仅重定向 `Process` 导入，启动、停止、RPC、解码、退出回调方法体未改；其余 8 个依赖源码逐字节复制。临时副本中的平台依赖替换为测试替身；生产目录没有写入。复核的 9 个工作区源码文件仍与 ZIP 逐字节相同，ZIP 哈希前后一致。依据：`run.py`、`source-manifest.json`、`verification.json`；工作区 `pipocket` 的 `git status --short --untracked-files=no` 输出为空。

**FACT**：本次实际执行了 EngineService 生命周期、RPC 与 JSONL 链，SessionManager 的 `switchSession`/会话路径同步，WorkspaceManager 的当前路径读写。其他复制的依赖为运行支持，不计作完整审查覆盖。未运行整套 56 个逻辑测试、Flutter 界面测试、安卓 Node/pi 引擎或真机故障注入；未重审配置、安全、async_runs 等范围。

**FACT**：所有测试目录、日志、伪引擎资产及 A/B 会话夹具均在系统临时目录生成；没有调用 ADB、访问平板用户文件或调用模型。真实子进程只执行 `child.dart`，返回固定 JSON，不执行 pi 或工具。最终检查临时目录残留 0、测试 Dart 子进程残留 0，见 `cleanup-verification.json`。

**ASSUMPTION**：生命周期替身允许旧进程在 kill 请求后延迟报告退出；会话替身按请求顺序成功切换，并返回对应 `sessionFile`。这些用于控制允许出现的异步顺序，不代表测量了安卓发生概率。`engineCwd` 是替身状态，不是真实 pi 的 cwd；R05 的决定性断言是原管理器内部的 `currentSessionFile` 与工作区状态不一致。若真实调用方保证跨所有入口串行，用户触发风险需下调，但本次直接调用管理器的结果不变。

**FACT**：R05 最终采用 `IOOverrides` 暂停真实临时会话文件的 `openRead()`，不改会话正文、不暂停 SharedPreferences 写入。SharedPreferences 替身先更新缓存再返回 Future，与锁定的 2.5.5 实现 `_setValue` 顺序一致；依据 `pipocket/app/pubspec.lock:354`、本地依赖 `shared_preferences_legacy.dart:177`。平台落盘及平台通道耗时未模拟为真实安卓行为。

| 用例 | 控制条件与断言 | 最终结果（FACT） | 首次运行证据 |
|---|---|---|---|
| `serial_control` | 顺序启动、停止、重启；旧进程退出，新进程运行 | 5/5 满足对照断言 | `trace.log:1` |
| `stop_during_start` | 暂停启动前的 supportDir；stop 返回后恢复 start；断言仍创建进程 | 5/5 复现 R04-A | `trace.log:111` |
| `old_exit_after_restart` | 延迟旧进程退出；新进程启动并挂起 RPC；交付旧退出回调 | 5/5 复现 R04-B | `trace.log:186` |
| `session_serial` | 依次完整切 A、B；会话与工作区一致 | 5/5 满足对照断言 | `trace.log:311` |
| `session_interleave` | 暂停 A 头行读取；B 完成切换；恢复 A；会话 B、工作区 A | 5/5 复现 R05 | `trace.log:401` |
| `framing_control` | UTF-8 中文逐字节、CRLF、非 JSON、单块多帧、无换行尾行 | 5/5 收到 5 个合法事件，非 JSON 留在日志 | `trace.log:501` |
| `tail_normal` | 完成 start 后请求；真实子进程写无换行响应、flush、退出 | 5/5 RPC 收到 FINAL-RESPONSE | `trace.log:566` |
| `tail_before_listener` | 暂停 startForeground；running 已发布；请求后子进程写末帧并退出；再恢复 start | 5/5 RPC 先失败，后读到响应字节 | `trace.log:641` |
| `tail_newline_before_listener` | 相同顺序，响应末尾增加换行 | 5/5 同样失去 RPC 关联 | `trace.log:716` |

## 2. 更新后的问题清单

严重级别均为 **INFERENCE**，复现结果为 **FACT**；5/5 表示人为控制触发条件后的可重复性，不能当作用户发生率。下表“新”仅指在提供的 TODO/FAILURES/LESSONS 中未检出同根因记载，不表示全项目历史首次。

| ID | 级别 | 位置（原始源码行号） | 问题与证据/调用链 | 触发条件与影响 | 修复方向 | 已知/新 |
|---|---|---|---|---|---|---|
| R04-A | P1 建议，与 R04-B 合并治理 | `app/lib/engine_service.dart:279`、`:344`、`:762`、`:763` | **FACT**：启动在 await 中，stop 看到 `_proc == null` 返回，恢复后 start 仍创建进程并发布 running。`trace.log:111`，5/5 | **FACT**：stop 返回时 starting/进程数 0；随后 running/进程数 1。**INFERENCE**：停止意图失效；安卓出现频率未知 | 让 stop 使尚未完成的启动失效；启动在异步边界后验证操作是否仍有效；完成过期启动时释放其进程 | 新；本轮复现既有审查编号 R04 |
| R04-B | P1 建议 | `app/lib/engine_service.dart:392`、`:402`、`:413`、`:775`、`:777` | **FACT**：stop 不等待退出；旧退出回调无进程身份检查，修改全局状态、清空全局 pending、停前台服务。`trace.log:186`，5/5 | **FACT**：新进程 1001 仍 alive；旧进程 1000 退出后 status=crashed，新进程的 hold RPC 报“引擎已退出”，测试前台服务状态=false。**INFERENCE**：正常重启可能被旧退出回调破坏；不能据此声称真实服务已被杀 | 每代进程持有自己的回调、待响应集合及清理责任；退出回调先校验身份；停止流程绑定局部进程引用并处理退出完成 | 新；ISSUE-030/031 涉及保活和重启，不等于已记录此跨代竞态 |
| R05 | P2；不据受控复现率升 P1 | `app/lib/session_manager.dart:180`、`:184`、`:199`、`:205`、`:207`、`:208`；`workspace_manager.dart:207` | **FACT**：两次切换可交错；A 的头行读取完成后不验证自身是否过期，继续提交 A 工作区。`trace.log:401`，5/5；串行对照一致 | **FACT**：B 的切换已完成，A 随后结束；`currentSessionFile=B`，`currentPath()/cwdOverride/enteredPath=A`。**INFERENCE**：后续重启可能使用错误目录；未证明模型工具已写错文件或用户数据丢失 | 串行化完整会话/工作区切换，或给操作序号并阻止过期结果提交；策略需覆盖所有切换入口 | 新竞态；**已知邻近问题** ISSUE-092 曾修会话切换后的工作区同步（提供的 `TODO.md:455`、`:462`），不能将旧修复视为本竞态已修 |
| 退出末帧（补充） | P2，限本次证明的启动窗口 | `app/lib/engine_service.dart:363`、`:372`、`:380`、`:392`、`:402`、`:625` | **FACT**：running 先于监听安装；子进程先退出时，退出回调清 pending，之后 stdout 仍读到 FINAL-RESPONSE，关联已不存在。无换行/有换行均 5/5；`trace.log:641`、`:716` | **FACT**：真实桌面子进程 exit=0、写出并 flush 响应；调用者却收到“引擎已退出”。**INFERENCE**：启动中的快速响应/退出会被误报失败；不能泛化成所有退出都丢尾行 | 先安装流监听再对外发布可请求状态；退出清理与 stdout 消费完成协调，保留已收到的响应完成机会，并考虑流未关闭时的有界清理 | 新；本轮将原末帧疑点收窄到清理顺序 |

### 关键事件顺序

**FACT / R04-B**：`start(1000) → stop → kill(1000)请求 → start(1001) → hold(r3) → exit(1000) → crashed → r3失败`；此时 1001 仍存活。原始日志 `trace.log:186`。

**FACT / R05**：`switch(A) → get_state(A) → 暂停读A头行 → switch(B) → get_state(B) → 同步B工作区 → 恢复A头行 → 覆写A工作区`。原始日志 `trace.log:401`。

**FACT / 退出末帧**：`running → 子进程写响应/flush/exit → 恢复startForeground → 安装监听和退出回调 → crashed → stdout出现FINAL-RESPONSE → RPC结果为引擎已退出`。原始日志 `trace.log:641`。**FACT**：正常启动对照可以处理无换行尾帧；因此不再使用“LineSplitter 必然吞退出残留 buffer”的结论。

## 3. 测试缺口与后续断言

以下均为 **UNKNOWN**；所列用例和断言即补齐证据的方法，不代表本次已经执行。

| 优先级 | 用例名 | 所需断言/证据 |
|---|---|---|
| P1 | `stop_overlaps_restart_kills_only_its_process` | stop 的 300ms 等待中调用 start，记录实际 kill 目标；不得杀新进程或丢失旧进程句柄。本轮未注入这一额外交错 |
| P1 | `android_delayed_exit_preserves_new_generation` | 安卓隔离测试安装中，旧进程延迟退出；新进程 pending、状态和真实前台服务均保持正常 |
| P2 | `session_ui_rapid_select_commits_latest` | 所有真实 UI 切换入口快速 A→B，断言会话路径、页面内容、持久化目录及真实引擎 cwd 一致；查证 UI 是否有跨入口统一防重入 |
| P2 | `enter_workspace_while_engine_starting` | 在 cwd 捕获后暂停启动，进入新工作区，再恢复；断言启动 cwd 和持久化目录一致。本轮未执行，不计覆盖 |
| P2 | `tail_after_exit_when_already_listening` | 已安装监听后的退出/尾帧交错、大量输出或平台调度变化；本轮只有正常时序对照，不足以保证任意调度安全 |
| P2 | `session_failure_during_overlap` | 第二次 switch_session 失败、超时或文件损坏时，当前会话和工作区不得被过期操作反写；本轮仅测试成功响应路径 |

## 4. 需要真机验证的点与重跑方法

**UNKNOWN**：ARM64 Node 26.4.0/pi 1.3.0 的真实退出时序、安卓管道事件顺序、前台服务通道延迟及 UI 触发率。需要独立包名/测试安装与临时工作区上的同类故障注入，不能以当前 Windows 实验宣称真机已复现。当前用户要求保护平板用户数据，本轮没有执行这些动作。

在工作区运行：

```powershell
python F:\workspace\pi-mobile\_scratch\runtime-races-2026-11-03\run.py
python F:\workspace\pi-mobile\_scratch\runtime-races-2026-11-03\summarize.py
```

**FACT**：脚本只依赖现有 Python、指定路径的 Dart、原 ZIP 与同目录夹具；不安装依赖、不运行 `pub get`。`run.py` 每次生成临时测试环境并删除，`summarize.py` 校验 45 条有效结果、源码与 ZIP 一致，并生成 `trace.log`/`verification.json`。重跑会覆盖本目录 `results.json` 和派生证据；如需保留每次记录，先复制这些小文本到新的证据目录。

### 证据质量复盘

**FACT**：首版 `results-initial.json` 含 5 条未实现的 SKIP，且 R05 曾把暂停点放在不匹配实际 SharedPreferences 缓存语义的写入前。该文件仅留作排错历史，全部不计入最终 45 次。之后的 `results-harness-compile-error.json`（IOOverrides 类型声明）和 `results-file-adapter-error.json`（File.open 转发缺失）也不计入结论；问题只在测试夹具，已修正并完整重跑。

**FACT**：最终 launcher 会对缺失重复次数或非零退出返回失败；汇总器另外拒绝 SKIP、缺断言和未清理记录。替身只控制依赖边界，生产方法体没有为复现而改写。

**INFERENCE**：本轮可复用教训是先校验替身的异步语义，并将“程序退出码为零”和“有效断言成立”分别核验。既有 AGENTS §5.3/§5.7 已覆盖证据与归因纪律，无需因本轮审查再扩写生产规则；本轮不修改 AGENTS 或长期记忆。
