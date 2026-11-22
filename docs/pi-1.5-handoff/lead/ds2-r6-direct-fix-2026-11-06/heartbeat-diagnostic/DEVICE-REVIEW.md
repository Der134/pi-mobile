# 模拟器心跳证据复核

**FACT 事实**：独立调试包的两次同一路径读取均成功，输出各为 2017 字节、SHA256 均为 `b36945d734e45c65dbfce2ef899a6ffc4bcf846fa653e5213a02d1246e187f96`。第一次命令在 2026-11-06 13:45:59.719–13:46:02.269 UTC 执行，第二次在 13:46:10.990–13:46:13.232 UTC 执行；原始命令和完整聚合输出保存于 [DEVICE-ROLLOUT-RAW.jsonl](DEVICE-ROLLOUT-RAW.jsonl)。因此可确认两次成功读取的内容一致；这不是对期间每一时刻文件状态的连续观测。

**FACT 事实**：记录共七行，序号 1–7、PID 均为 7701：初始化、一次 heartbeat、session_start、四次 heartbeat。最后一条 heartbeat 的事件时间为 13:45:51.859 UTC，信任值为 true，来源为 `ctx.isProjectTrusted`。初始化到首条 heartbeat 相隔约 3.128 秒，说明这个探针的 1 秒计时本身会受调度延迟影响。

**FACT 事实**：[device-sessionstart.log](device-sessionstart.log) 的最后一条记录在 13:45:52.103 UTC，内容为 `lsp spawn typescript: start`，其工作区与心跳中的 cwd 相同，与最后心跳事件时间相差约 244 ms。该日志行本身没有包含 PID，因此仅靠这行不能独立证明由 PID 7701 写入。

**FACT 事实**：一次独立进程快照 `../processes-1793972776111358400.json` 显示 PID 7701 的 starttime 为 184927、PPID 为 7627；PID 7740 的 starttime 为 187702、PPID 为 7701。PID 7739 状态为 Z，不应算作运行中的子进程。另一条在 13:46:27.645–13:46:28.353 UTC 执行的采样记录显示 `/proc/7701/wchan` 为 `pipe_read`、`/proc/7740/wchan` 为 `futex_wait_queue`；完整原命令和输出同样保存在 [DEVICE-ROLLOUT-RAW.jsonl](DEVICE-ROLLOUT-RAW.jsonl)。两次身份与 wchan 采样并非原子操作，且 wchan 记录没有同时读取 starttime。

**INFERENCE 推断**：这些证据支持“心跳停止更新与 TypeScript LSP 启动记录在时间上接近”，也支持采样时相应 PID 处于上述内核等待状态。它们不能单独确定 LSP 启动是根因或断言 JavaScript 事件循环必然被同步调用卡住：异步追加未完成、事件循环忙、操作系统调度或冻结、采集路径错误、同 PID 复用、日志来自另一个实例等均需逐项排除。

**UNKNOWN 未知**：需要在同一调试包、同一进程 PID/starttime 绑定下补充同时期线程状态、实际 I/O/调用栈或可控 spawn 对照，并分别确认 heartbeat 的目标文件、错误文件、设备时间和采集命令。跨不同 Android 设备或未开启翻译的真机不能直接继承该模拟器观察结果。
