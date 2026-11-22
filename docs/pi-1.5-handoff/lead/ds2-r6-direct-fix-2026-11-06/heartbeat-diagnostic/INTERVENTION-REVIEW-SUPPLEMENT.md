# 干预后进程身份补证

**FACT 事实**：[processes-1793973098542960800.json](../processes-1793973098542960800.json) 记录同一模拟器同 UID 的 `ps` 快照及每个列出进程的 stat。PID 7701 的 starttime 为 184927，与干预前 `wchan-1793972859308808000.json` 和干预脚本使用的预期值一致；该 UID 10218 的清单中没有 PID 7740。捕获脚本先执行 `ps` 和逐进程 stat，再以 `time.time_ns()` 命名文件，因此文件名约对应 13:51:38.543 UTC 的写入时刻，不能作为所有 stat 的精确采样时刻。它距离干预命令返回后记录约 146.65 秒，并非信号发送后的即时取样。

**FACT 事实**：[recovered-state.json](../recovered-state.json) 含 `ok=true`、enginePid=7701、generationId=1、stopIntent=0 和 completedAtMs=1793972997121（2026-11-06 13:49:57.121 UTC）；文件本身是 get_state 结果，不包含 get_tree 回执。

**INFERENCE 推断**：此前心跳连续性与本次前后 starttime 一致，以及 get_state 成功，进一步支持 PID 7701 对应的引擎进程在干预后恢复响应；后续同 UID 进程清单不再出现 7740 与该子进程已退出相符。pid/starttime 匹配及同 UID 清单仍不能替代紧邻发送时的完整信号记录、事后直接复查目标 PID、设备与主机时钟校准或无干预对照。

**UNKNOWN 未知**：目前尚未在落盘文件中找到 get_tree 的原始回执；需要回源固定其命令、响应和引擎身份后才能将其列为已核验。TypeScript 启动与 7740 的直接关系、恢复原因和实体设备表现，仍按 [INTERVENTION-REVIEW.md](INTERVENTION-REVIEW.md) 的关闭条件处理。

**FACT 事实**：本补证为只读复核，没有操作设备或修改原始资料。
