# 进程停止与输出通道复核

**FACT 事实**：R6 的 `EngineService._cleanupProcess` 向单个 `g.process` 发送信号并等待该进程退出；如果 stdout/stderr 超时未关闭，则取消输出订阅并继续。调用方可以因此将状态更新为 `stopped`，源码见 `held-pipe-product.patch` 的前像。引擎服务没有对后代进程执行归属核验、停止或存活检查。

**FACT 事实**：领队提供的独立模拟器停止前快照 `../processes-1793971997119628600.json` 显示，App 5524、引擎 6707、直接子进程 6755 的进程组均为 495，后两者 PPID 分别为 5524 和 6707，starttime 分别为 105103 和 108322。组 495 与 App 共享，不能对它发送组信号。该快照只证明对应采样时刻的进程关系。

**FACT 事实**：WSL 的 [POSIX-OWNED-TREE.json](POSIX-OWNED-TREE.json) 分四次创建自己的真实进程：单独终止父进程后，继承管道和不继承管道的子进程均继续写入心跳；在启动时建立专属进程组并核验成员、PID 与 starttime 后终止该组，组内父子停止；脱组子进程不属于父进程组。仅对本探针自建的父进程/已核验专属组发信号，其他子进程通过自有 release 标记自行结束。WSL 验证进程语义，不是 Android 或 Dart 应用测试。

**FACT 事实**：固定 npm 资产中，pi-subagents 的 `background-process-options.js`、`external-cli-runner.js` 和 `host-command.js` 包含非 Windows 平台的 `detached` 逻辑，详见 [PROCESS-SCAN.json](PROCESS-SCAN.json)。用户后台委派的持久性不能由“杀进程组”自动决定。

**FACT 事实**：作为窄候选，[held-pipe-product.patch](held-pipe-product.patch) 在输出通道未关闭时保留 `stopping` 和监听，报告未确认停止；输出结束后通过已有 forceReset 重新检查。它不向子进程额外发信号，不会关闭或取消后台任务。现有受控 Process 夹具通过真实 `EngineService.stop()` 入口：旧版以 `stopped` 返回、取消监听，候选报告错误并保持 `stopping`，待输出流关闭后 forceReset 和重新启动成功；两次原始日志见 [红例](OWNED-PIPE-held-red.json)和[绿例](OWNED-PIPE-held-green.json)。补丁与测试的 check/apply、前后像完整 SHA256 见 [HELD-PATCH-CHECK.json](HELD-PATCH-CHECK.json)。

**FACT 事实｜不得合入**：完整 `engine_lifecycle_test.dart` 在候选上 31 通过、1 失败：`old_generation_cannot_mutate_new` 故意保持旧输出流未关闭，却要求新进程先启动，和候选要求相冲突。[完整输出](OWNED-PIPE-lifecycle-green.json)。另一个 `session_guard_test.dart` 的 `old_generation_events_cannot_clear_new_guard` 也因同一原因失败。原来针对旧代晚帧的保护断言不能因修复而静默删去，需重新设计等价或更严格的覆盖后才可接收。

**FACT 事实**：Windows 真实 Node 父子探针在主进程退出后，子 PID 随后未查到且心跳未继续；测试等待子进程自行释放标记超时，见 [OWNED-PIPE-red.json](OWNED-PIPE-red.json)。该尝试未形成可用的真实引擎管道红绿，不能用来证明 Android 子进程清理。两个 Windows 自有临时探针目录在确认对应 PID 不存在、无重解析点后已删除并复读不存在。

**UNKNOWN 未知**：候选是否阻止现场模拟器的假停止，需使用最终组合 APK、同一代 PID/starttime、停止前后 fd 和实际 UI 状态验证；现有候选无法检测已经关闭管道的存活子进程，也没有解决脱组进程的所有权及停止策略。实体手机和平板上的行为仍须各自验证。需要可证明专属进程身份的启动监督方案及后台委派语义后，才能安全处理这些进程。

**FACT 事实**：本续查没有操作 Android 设备，也没有重试之前被执行策略拒绝的任务根清理。本文和续查文件不属于此前的 `SHA256.json` 初始清单。
