# PiPocket 1B 实施与验证记录（2026-11-03）

FACT：基于已有未提交的 1A/1A.1 工作树实施；git HEAD 保持 `94c8dcc296474fb5c9ebc3cc97cb47bfff4693ba`。本轮不操作平板、不调用模型、不修改 TODO.md / CHANGELOG.md、不提交 git。保护文件实施前哈希见 before.json，收尾比较见 verification.json。

## 最终结果

FACT：运行时 46/46（1A/1A.1 原有 29 项 + 1B 新增 17 项），逻辑测试 56/56，dart analyze 输出 `No issues found!`，三项退出码均为 0。

|实际命令|执行目录|最终输出|原始证据|
|---|---|---|---|
|`python tools/run-runtime-tests.py`|`F:/workspace/pi-mobile/pipocket`|`00:35 +46: All tests passed!` / `TEMP_CLEANED`|runtime-final-2.log|
|`powershell -NoProfile -ExecutionPolicy Bypass -File tools/run-logic-tests.ps1`|`F:/workspace/pi-mobile/pipocket`|`逻辑测试：56/56 全部通过`|logic-final.log|
|`F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe analyze`|`F:/workspace/pi-mobile/pipocket/app`|`Analyzing app...` / `No issues found!`|analyze-final-2.log|

FACT：运行时脚本把生产 lib 与 runtime 测试复制到系统临时目录，以已有 Flutter 依赖缓存执行；不改写测试副本中的生产源码。实际内部命令记录在日志第一行。真实固定响应子进程仍保留：`REAL_FIXED_PROCESS pid=30524 exit=0 tail=received`（runtime-final-2.log:39）。临时目录剩余 0，相关测试子进程剩余 0，分别见 verification.json / process-cleanup.json。

## RED → GREEN

FACT：以下失败均为实际行为断言失败；最初 red.log 是夹具编译错误，不计入 RED 证据。

|问题|RED 证据|最终断言|
|---|---|---|
|连续 A/B 会话操作交错|red-2.log：第一条回复释放前实际发出 2 次 switch，而期望 1 次|同一 S 队列完整串行；最终 sessionFile / desired / cwdOverride 属于 B|
|rename 的内部恢复被下一次切换插入|red-2.log：实际 B/B/A，期望 B/A/B|内部 switch 不入队，完整 rename 占一次 S 操作|
|启动中切工作区提前保存|red-2.log：启动准备尚未释放，desired 已变 B|准备中保持 A；启动 A 完成后切运行时到 B|
|外部 stop 误触发兜底重启|red-2.log：取消后返回成功并重启|取消不走兜底；进程数保持 1，最终停止|
|旧 get_state 覆盖新会话|red-2.log：最终 sessionFile 错回 A|旧 revision 不能提交，保留 B|
|保存失败发生在运行时切换之前|red-2.log：根本没有 switch_session|切换成功但保存失败时 effective=B、desired=A，不擅自重启|
|工作区自己的重启误取消已排队操作|red-handoff.log：下一操作得到 SessionOperationCancelled|外部取消序号与本操作的代际交接分开，排队操作在新代继续|
|SharedPreferences 返回 false 被当成功|red-persistence.log：预期错误，实际 null|检查写入结果，失败后 reload，desired 保持 A|
|外部 restart 与在途保存交错|red-restart-save.log：期望 spawnCwd=B，实际 A|green-restart-save.log：1/1；完整回归再次通过，desired / spawnCwd / effective 均为 B|

FACT：其余新增回归覆盖：兜底重启期间外部 stop、rename 期间外部 restart 后不恢复旧会话、失败不阻塞队列、跨代旧读取被拒绝、离线保存与启动交错、验证路径期间启动、保存挂起时禁止新进程但 stop 可返回、兜底 spawn 失败保留已保存路径且 effective=null。完整测试名称见 `app/test/runtime/session_runtime_test.dart`。

## 文件与最小改动边界

FACT：本轮生产改动：

- `app/lib/engine_service.dart`：sessionToken / 外部取消序号、等待 L 稳定、RPC expected 校验、独立保存屏障、带 expected 的兜底 restart。外部 restart 在入口捕获在途保存，停止旧代后最多观察保存 1 秒，再以提交后的 cwdOverride 启动；显式 spawnCwd 不被替换。自动重启仍使用旧代不可变 LaunchSpec 的 spawnCwd。
- `app/lib/session_manager.dart`：独立实例入口；S 队列；public 入队/internal 不入队；rename / import / enterWorkspace 的嵌套调用；统一 revision 读取凭据；currentSessionFile 的代际归属；desired / effective / pending 状态；取消与重启失败的处理。
- `app/lib/workspace_manager.dart`：可构造独立实例；当前路径最后提交；检查原生保存结果，失败后刷新插件缓存。
- `app/lib/chat_page.dart`：状态、历史、统计、模型缓存的 revision 与刷新序号校验；模型/思考修改经过 S；`/pwd` 区分运行和已保存路径，相对路径以运行目录为准。
- `app/lib/ui/engine_page.dart`：路径显示区分运行/已保存/等待进入；丢弃过期工作区读取，统计用统一读取凭据。
- `app/lib/ui/sessions_page.dart`：过滤使用运行目录（离线用已保存目录），过期列表读取不提交，订阅/退订生命周期状态。

FACT：测试/工具改动为 `app/test/runtime/session_runtime_test.dart`、原 `engine_lifecycle_test.dart` 的固定响应可控入口、`tools/run-runtime-tests.py` 扫整个 runtime 目录，以及四个等价调用契约测试：rpc_result_guard / session_file_sync / session_workspace_sync / vision_fallback。成功位、同步先后、UI 接线断言均保留或加强，未删断言换绿。工作树内 mcp_manager 等既有 1A 改动不属于本轮新增。

INFERENCE：本实现的等待方向不会形成 L 等 S、S 又等 L 的环。依据：S 可以等待 L；L 只等待独立的保存 Future，不调用或等待 S；保存 Future 只做持久化并提交 cwdOverride。若后续把保存回调改成等待 S，此结论失效。

## 剩余 UNKNOWN 与验证边界

- UNKNOWN：Android 真机上的 UI 点击、帧渲染、前台服务与实际 pi 进程时序是否完全符合受控结果。本轮没有安装或操作设备；需要隔离包配固定响应进程的真机验证，不能将本报告写成真机通过。
- UNKNOWN：真实 Android 持久化在系统杀进程、存储故障下的最终落盘结果。当前验证覆盖 MethodChannel 返回 false 与受控延迟/挂起，未模拟物理存储断电或 ROM 行为。
- FACT：保存 Future 永不结束时，新启动会有界失败，stop 不等待保存；底层持久化没有可取消契约，保存屏障不会被无条件丢弃。需要原操作结束或重启 App 才能重新判断持久化状态；受控测试释放 gate 后可恢复。
- FACT：统一提交校验由管理器运行时测试与 ChatPage 源码契约验证；没有执行完整 ChatPage 挂载后的像素/交互测试。

## 本轮复盘

FACT：两个额外 RED 揭示了仅靠串行队列仍不足的边界：自己的 restart 与外部取消不能共用排队失效判据；异步保存期间捕获的目录不是提交后的目录。SharedPreferences 还会先改内存缓存再等待原生结果（已回源本机依赖实现）。

INFERENCE：后续同类修改应继续保留“操作归属 + 提交时校验”的测试，以及真实插件失败回执测试；仅检查 Future 正常返回不能证明保存成功。此复盘仅记录在本证据区，未修改 AGENTS/TODO/CHANGELOG。
