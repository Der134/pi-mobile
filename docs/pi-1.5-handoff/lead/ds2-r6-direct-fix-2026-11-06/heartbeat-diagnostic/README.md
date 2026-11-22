# 诊断心跳扩展

**FACT 事实**：[heartbeat.ts](heartbeat.ts) 的 SHA256 为 `9eca04df1b03ea1358ab4118a96723401f65b068f3288c8fe733942e7cd5e2e2`。每个加载实例在其进程的绝对 `$HOME` 下生成独立的 `probe-pi-heartbeat-<pid>-<time>-<random>.jsonl`；写入失败使用同名 `.errors.jsonl`，两者均为追加写入。实例运行时不读取凭证、不发网络请求、不更改原有矩阵夹具。

**FACT 事实**：每行包含事件类型、进程 PID、单调递增序号、UTC 时间、cwd、信任值和信任值来源。模块初始化时没有事件上下文，信任值为 null；会话开始后通过 pi 1.5.0 的 `ctx.isProjectTrusted()` 和 `ctx.cwd` 获取真实上下文。一个 1 秒计时器调用 `unref()`；写入按顺序排队，上一轮尚未完成时跳过并累计 `skippedTicks`。上下文或写入错误单独记录。

**FACT 事实**：固定 pi 1.5.0 实际 RPC 进程和隔离 HOME 验证得到 `module_init`、`session_start`、两条 heartbeat、`session_shutdown`，同 PID、序号连续、正常退出；另一个实际进程验证目标路径被占用时错误写入独立文件。证据见 [HOST-TEST.json](HOST-TEST.json) 与 [HOST-ERROR-TEST.json](HOST-ERROR-TEST.json)。

**UNKNOWN 未知**：Android 的实际加载、后台调度、进程冻结、进程树以及信号处理未在本任务验证。心跳计时受事件循环和系统调度影响；进程强杀、硬崩溃或磁盘不可写时最后记录可能丢失，不能单凭缺少心跳证明进程已退出。调用方应结合同代 PID/starttime、状态和输出文件时间独立判断。

**FACT 事实**：本工作曾发生一次未隔离的 `pi --help` 调用，影响边界与原始记录见 [INCIDENT.md](INCIDENT.md)；不能用后续隔离测试覆盖该事件。
