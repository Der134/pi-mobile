# DS2 只读事件采集入口

**FACT 事实**：`tools/collect_events.py` 仅作只读设备采集。本次检查使用受控宿主传输，没有调用 ADB；13 项结果见 `checks/COLLECT-HOST-v2.json`。设备适配、应用页面与运行结果均需现场实测。

## 执行前提

1. 已由 `device_prepare_v2.py` 建立本轮专用工作区和单个固定扩展，分别获得完整 workspace receipt 与 extension receipt。执行者应独占对应模拟器和测试包。
2. 在真实 App 中进入本轮工作区，启动引擎并确定目标进程 PID、实际使用的会话相对路径。会话路径格式为 `files/pihome/sessions/<项目目录>/<时间戳>_<会话ID>.jsonl`。采集器不枚举其他会话。
3. 在 `D:/PiAndroidTemp/workspaces/` 下本任务拥有的目录里指定**尚不存在**的输出子目录；准备回执、扩展回执均保持原样，失败后以新目录重试。

## 入口

将尖括号内容替换为已经核实的本轮值：

```powershell
& 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd' python 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-r6-direct-fix-2026-11-06\matrix\tools\collect_events.py' --adb '<adb.exe绝对路径>' --serial '<emulator-端口>' --workspace-receipt '<本轮workspace回执>' --extension-receipt '<本轮extension回执>' --pid '<本轮引擎PID>' --session '<本轮App会话相对路径>' --out '<本轮D盘新输出目录>' --polls 30 --interval 3
```

每次 poll 会分别保存事件、会话和受控 `sample.ts` 的原始字节，采用独立文件名、不拼接、不覆盖。若后一次事件不是前一次的完整字节前缀，脚本保留两份并停止。每次读取均检查 ADB 退出码；读取前后核对 pid、uid、starttime 和命令行摘要。事件已保存但会话读取失败时，已保存的事件和先行元数据保留。

**FACT 事实**：脚本核对安装包 SHA256、workspace 的 owner 标记与 run ID、nonce、series，扩展真实哈希、进程代及会话头部 cwd/ID。会话头通过只证明其属于该目录，不能证明它就是 App 当前展示的会话；需要额外的 UI/帧关联证据。

**FACT 事实**：原始 matrix 事件调用 `DS2-R2/ds6/ds6_events.py` 的原检查器；即使该检查器满足也只标 `REVIEW_REQUIRED`，仍需会话绑定、真实页面和设备判据。mark-late 只输出部分前置条件，始终保留 UNKNOWN。`blocked`、错误、缺行、进程代变化均不得宣称通过。

**UNKNOWN 未知**：现场 Android 的 `run-as`、`exec-out`、进程可读取性和外置工作区可读性，均需该模拟器的实际运行证明。若脚本报告拒绝或失败，停止并保留已有文件，不修改原始事件凑结果。
