# DS2 接手：直接完成剩余修复与设备验证

本文件是可直接派发给 DS2 的任务。先读工作区当前 `AGENTS.md`、`PROJECT.md`、`MEMORY.md`、`TODO.md` 及本文件；实际状态与本文冲突时，保留证据并按当前状态处理。用户授权直接修复全部剩余问题，并完成模拟器与平板验证；不要再将修复工作退回用户。

## 已知现场

**FACT 事实**：原 DS2-R6 是未关闭的交接，见 `docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/REPORT.md`。后续现场记录及输入、补丁、诊断与原始证据在 `docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/WORK-IN-PROGRESS.md`，先完整阅读，不要覆盖已封存材料。

**FACT 事实**：2026-11-06 本次交接时 ADB 列出实体平板 `02888C1205441540` 和专用模拟器 `emulator-5610`；状态可能变化，接手时重新核对。模拟器归属见 `D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1/OWNERSHIP.json`。实体平板前台曾为 launcher；用户已明确允许切换到需要的应用。

**FACT 事实**：受控模拟器一轮原矩阵涉及 13 个工具，其中 12 个至少一次非错误结果；`lsp_navigation` 返回 `no_server`。该轮经核验后终止一个自有子进程才继续并恢复样本，故不是无干预通过。参见 `matrix/P9-FINAL-ANALYSIS.json`、`lens-v6-raw/DEVICE-SAMPLE-VERIFY.json`。

**FACT 事实**：独立诊断 APK `spawn-diagnostic-build/pipocket-spawn-diagnostic-debug.apk` SHA256 `f423b9f1b0640a165f71bcac6a3660dcf3e359696b09d07121cd00574911ad6a`；此前跟踪记录显示一次 `spawn` 进入后未记录返回，父进程等待管道、子进程处于等待，具体二进制和真机原因未知。包内两份 lens 字节不同，见 `matrix/ASSET-LENS-IDENTITY.json`。v2 脱敏跟踪已部署到模拟器，但中断前 UI 树未提供可点击节点；现场必须先只读复核，不得盲点。参见 `lens-v6-raw/SPAWN-V2-PREPARE.json`、`heartbeat-diagnostic/spawn-preload-v2/REPORT.md`。

**FACT 事实**：连接状态候选 `matrix/readiness/request-driven-r6/readiness-candidate-v6.patch` SHA256 `07460f07e0a4988ffa1a4e66b824599a51f879e34ba16415e6c1af33b4fa7cec`，宿主 53 项通过，但后续真实服务测试复现写入失败后状态停在 checking；见 `heartbeat-diagnostic/READINESS-R6-WRITE-RED.stdout.log`。不能按 r6 已通过接收；中断前存在修订中副本，必须核对当前字节与测试日志，不能仅据会话消息认定通过。

**FACT 事实**：资产并发恢复有真实异常；既有跨 isolate 锁候选在单独终止持锁 isolate 后未及时释放，不能合入。证据与范围见 `recovery-review/CROSS-ISOLATE-LOCK-REVIEW.md`。`integration/held-pipe-product.patch` 与既有旧代测试冲突且不覆盖所有子进程，也不能直接合入。前台服务等待与会话目录链接候选见 `lifecycle/`、`integration/`，需在最终组合重新验证。

**FACT 事实**：一次宿主 pi 命令没有隔离 HOME，可能触及用户环境，事实和未知项见 `heartbeat-diagnostic/INCIDENT.md`。清理脚本曾被 PowerShell 执行策略拒绝，相关目录保留；见 `integration/CLEANUP.json` 与 `matrix/spawn-preload/HOST-CLEANUP.json`。不得更换方式绕过该拒绝。

## 执行要求和验收

1. **输入与现场**：记录两仓 HEAD/status、当前 AGENTS、候选与资产完整 SHA256、设备列表与自有进程；确认无其他执行者仍在写。隔离工作目录使用 `Use-ProjectTemp.cmd` 和 `D:/PiAndroidTemp/workspaces`，每个新进程验证临时目录。不得修改共享 `pipocket`、旧封存材料、`pi-agent-feature-book.md` 或其他任务目录；每个补丁先 check 再 apply。
2. **连接状态**：以现有真实服务写失败红例及原断言为准，修复 checking 滞留，同时保持原异常类型、旧代响应保护和后台/前台语义。核实独立测试原文件哈希；重跑相关测试和 `dart analyze`，保留红绿原始日志与前后像。
3. **lens 与启动停滞**：在独立模拟器、受控工作区和 faux provider 下确认实际加载的 lens 路径和哈希；用已有 v2 脱敏跟踪定位未返回调用，并以红绿验证最小修复。区分 x86_64 ARM 转译环境和平板原生 ARM，不能将一方现象直接外推另一方。保持原 P9 夹具及原判据，逐工具记录输入、输出、错误、实际诊断身份、defer/suppress、恢复和最终哈希；每次运行使用独立事件文件，成功立即归档。任何手动终止须绑定 PID、创建时间、UID、父子关系和设备，单列为干预结果。
4. **恢复和停止**：回源真实 App 入口解决已复现的并发恢复、安装/重置与运行资产冲突，以及停止后状态误报。保留旧代晚帧与后台委派既有语义；不得用超时或删除断言掩盖故障。异常退出、实际读写及恢复用可重复的真实入口验证；对缺证据的极端场景保持 UNKNOWN，不为假设性情况引入不必要架构。
5. **最终组合**：回源核对 DS1/DS3/DS4 已接收增量及 DS2 必要修复，检查冲突与 assetVersion；只集成通过验证的修改，构建独立候选，核对源码、资产、签名、APK 三者哈希和 ZIP 完整性。执行 `dart analyze`、项目逻辑测试及受影响 runtime 测试；失败保留原始日志并修复，不能继承不同字节的设备结果。
6. **设备**：先用最终同字节候选在自有模拟器验证真实 App 入口、13 工具、前后台/取消/恢复、六包与资源；再在已授权平板验证。正式覆盖安装和恢复按此前用户授权及项目签名、数据保全要求执行；在恢复包、同签名、版本与数据保全证据未准备好时先完成隔离 debug 验证，不宣称正式升级或恢复通过。每次点击先核当前窗口、截图尺寸、最新 UI 树；无法定位即停止该动作，不用系统返回键或盲点。勿读取或输出用户凭据，不进行未授权付费请求。
7. **交付**：在新目录记录每个修改、补丁前后 SHA256、实际命令和退出码、模拟器与平板 APK 身份、逐项证据、失败和未验证项；原覆盖编号与 owner 保留，不以注册或模拟器结果代替真机功能。校验交付文件，清理仅属本任务且未遇拒绝的临时材料，按精确路径复读。用户要求直接修复，遇到可自主解决的问题继续处理；确实缺设备、外部凭据或无法安全验证时准确说明缺什么。

**UNKNOWN 未知**：一期最终组合及平板验收尚未完成；第二期文档预览与明确发送模型也尚未交付。不要将本交接或现有诊断包表述为项目整体完成。
