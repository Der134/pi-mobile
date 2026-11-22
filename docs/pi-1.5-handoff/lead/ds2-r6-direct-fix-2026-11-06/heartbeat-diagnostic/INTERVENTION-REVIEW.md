# 子进程干预证据复核

**INFERENCE 推断**：现有记录支持“在针对 7740 的干预执行窗口附近，同一心跳文件从长时间无新增转为恢复更新”，使“该子进程或其相关资源与停滞有关”成为值得继续验证的解释。它还不足以证明 7740 就是 TypeScript 语言服务、证明信号是恢复的唯一原因，或证明已经修复产品；主机和模拟器时钟偏差、信号实际送达时刻及无干预对照仍缺证。

**FACT 事实｜干预前**：三次成功读取 [第一次](device-1793972762159632200.jsonl)、[第二次](device-1793972773117424900.jsonl)、[第三次](device-1793972821283656000.jsonl)均为 2017 字节、SHA256 `b36945d734e45c65dbfce2ef899a6ffc4bcf846fa653e5213a02d1246e187f96`，最后一条为 PID 7701、seq 7、设备时间 `2026-11-06T13:45:51.859Z`。第三次读取原始命令在主机时间 13:46:59.461–13:47:01.402 UTC 执行；三次使用相同的应用私有 HOME 相对路径，见 [原始执行记录](INTERVENTION-ROLLOUT-RAW.jsonl) 与 [先前记录](DEVICE-ROLLOUT-RAW.jsonl)。

**FACT 事实｜身份与等待状态**：[wchan](wchan-1793972859308808000.json) 的采集起始主机时间为 13:47:38.753 UTC，依次执行的 `stat/status/wchan/cmdline` 返回均为 0：7701 的 PPID 7627、starttime 184927、wchan 为 `pipe_read`；7740 的 PPID 7701、starttime 187702、wchan 为 `futex_wait_queue`；UID 都是 10218。采样是多个顺序命令，不是原子快照。两进程命令行均显示 Android 的 ARM64 翻译运行器与 `libnode.so pi`，没有直接表明 7740 的 TypeScript LSP 身份。

**FACT 事实｜干预**：[脚本](terminate-probe-child.py)当前字节要求在发送前分别读取这两个 PID 的 stat/status/cmdline，校验预期 PPID、starttime、UID 和包路径，然后对 7740 执行 `kill -KILL`；[干预记录](child-intervention.json)报告退出 0、stdout/stderr 空。脚本中的 `atUnix=1793972951.8908122` 是 kill 子命令返回后由主机采集，不是信号送达的精确时间。原始执行事件记录整个脚本在 13:49:11.180–13:49:11.996 UTC 运行；完整输出见 [INTERVENTION-ROLLOUT-RAW.jsonl](INTERVENTION-ROLLOUT-RAW.jsonl)，其 SHA256 为 `c891e05a0e369be6069ca04289023c35e3c68df1f9b8787b13bed0192b8f5d1f`。

**FACT 事实｜干预后**：[后续读取](after-child-1793972958238033700.jsonl)为 4059 字节、SHA256 `ea1fae68d6d3a3d46f39f55eb87b44a83ba9dba4db459fc8670c4efdef3c80f0`，前 2017 字节与干预前文件完全一致，之后有 seq 8–14。seq 8 的设备时间为 13:49:11.811 UTC；seq 9–14 为 13:49:12.812–13:49:17.983 UTC。seq 7 到 seq 8 相隔 199.952 秒。主机记录的 kill 子命令返回后时间比 seq 8 晚约 79.8 毫秒，seq 9 晚于该返回后时间；设备与主机之间的时钟偏差未在本证据中测量。

**UNKNOWN 未知｜反证与边界**：

- 脚本没有保存信号实际发出时刻，也没有逐条保存紧邻发送前的 stat/status/cmdline 读取结果或执行时脚本哈希；本次可从当前脚本和其成功退出推断前置校验通过，仍需当时原始快照或可信执行时身份绑定才能独立核实。普通 PID 校验与发送之间也存在时间窗口。
- 干预后心跳行继续带 PID 7701，但缺少干预后的同一进程 starttime 和 wchan 复查；kill 退出 0 也不是 7740 消失或进入僵尸状态的独立观测。连续文件前缀、实例随机文件名和连续序号支持同一实例继续写入，但不是独立的内核进程代际证明。
- `device-sessionstart.log` 的 TypeScript 启动行没有 PID；7740 的命令行不足以证明其为该 LSP 子进程。`pipe_read` 和 `futex_wait_queue` 是等待通道，不提供 JavaScript 调用栈或因果依赖。心跳恢复可以由信号、管道关闭、并发任务自然完成、超时或调度变化等多种机制解释。
- 当前只有一次有干预样本，没有同条件等待而不干预的对照，也没有复现前后设备/主机时钟偏差记录；不应从相关性跳到“杀死该子进程必然修复”或对实体设备作相同归因。

**UNKNOWN 未知｜关闭条件**：在不触碰用户进程的独立调试环境中，固定同一 APK 和夹具，记录信号前后的 parent/child PID、starttime、UID、PPID、wchan、必要的 fd 与精确采集窗口，验证设备与主机时钟偏差，增加无干预及针对性干预对照，并取得 TypeScript 启动调用与进程的直接绑定。对照需要完整保留失败、超时和自然恢复结果。后续产品修复仍需原工具矩阵、生命周期及不同设备验证。

**FACT 事实**：本复核仅回读已落盘文件和对应 Codex 执行记录，没有向任何设备发送命令、没有发信号，也没有修改产品或原证据。
