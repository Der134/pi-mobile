# 资产操作与生命周期：局部保护候选

**FACT｜自审修订**：原 `assetgate-product.patch` 有两个真实红例：安装预约可能干扰已启动的真实设置路径，版本探测未能启动进程后会错误地永久阻塞安装。`assetgate-r2-product.patch` 分别修订预约时序和进程启动失败处理；同一测试字节的红绿记录见 `PRIORITY-RED-GREEN.json`、`SPAWN-RED-GREEN.json`。原补丁保留但不应接收。

**FACT｜最终绑定回归**：R2 在运行前固定源码、测试及夹具、引擎资产和 Node 共 109 项 SHA256，静态分析零问题、两文件 **50/50**；运行后 109 项复核无变化（`GATE-INPUTS-BEFORE.json`、`GATE-INPUTS-AFTER.json`、`GATE-FINAL.json`）。此前 49 项那轮执行期间输入发生过修改，留在 `attempt4-unbound-*`，不作为最终字节的通过证据。R2 补丁与前后像见 `ASSETGATE-R2-PATCHES.json`。

**FACT｜真实入口红例**：隔离 support、真实 pi/npm 资产，`EngineService` 在运行态时调用实际 `EngineViewModel.installAssets()`；原实现完成解包并生成 `pi-apk`，违反“运行中不得替换资产”断言（`GATE-RED.json`、`gate-red.stdout.log`）。受控宿主进程替身用于设置运行态，不代表 Android 实测。

**FACT｜候选范围**：页面安装、重置和首次设置准备由同一 EngineService 预约并进入生命周期队列；执行前要求已停止、无旧代、无待清理进程及无资产读者。预约期间启动、停止和重启拒绝；同时预约的其他安装拒绝，异常后释放预约。一次性 CLI、版本探测、设置锁 helper、页面自检和资产状态检查的资产读取纳入读者门；App 直接启动的进程在真正退出前维持占用，进程状态无法判断时保持拒绝。真实页面同一判据已绿（`GATE-GREEN.json`、`gate-green.stdout.log`）。

**FACT｜测试口径**：`asset_gate_` 测试覆盖运行/启动冲突、两次安装、设置首次准备、异常释放、停止未确认、受控读者与真实 Node 进程版本探测超时后仍存活。先前 R1 两文件宿主回归 **47/47**，日志为 `attempt3-gate-final-*`；上述自审反例表明这一数字不足以接受 R1。两代补丁均基于 R6 六产品补丁、生命周期修复及会话链接修复之后的对应文件；先 check 再 apply，隔离后像逐字节一致。

**FACT｜失败保留**：首次完整回归漏复制真实 Dart 进程夹具，三例失败；第二次将测试支持目录作为独立子目录时混用了 Windows 路径分隔符，一例失败；两次原文分别为 `attempt1-gate-final-*`、`attempt2-gate-final-*`，测试判据未修改。首次首次设置准备测试因沿用测试 override 而绕过真实入口，主动中断并记录于 `GATE-ATTEMPT-ABORT.md`。

**FACT｜未覆盖的后台进程**：固定 pi-subagents 0.84 的 `src/runs/background/async-execution.js:124-127,421-438,510-537,699` 以 `backgroundProcessOptions` 启动并 unref 后台 runner；`src/runs/shared/background-process-options.js:1-5` 在非 Windows 设 detached。`subagent-runner-bootstrap.js:170-172` 在 runner 内动态 import 同目录执行模块；`subagent-runner.js:284-288,4594-4598` 的分享流程还会动态 import piPackageRoot 下的导出模块。

**INFERENCE｜产品风险**：引擎直接进程退出不证明脱离的后台 runner 退出。交换/清理旧 `npm` 和 `pi-apk` 期间，这些动态读取可能找不到文件或读到不同版本；尚无 Android 实际中断样本。候选只跟踪 App 直接进程，不能作为后台任务停止证明，也不覆盖其他隔离实例或其他无法识别的资产读者。按用户要求，本轮不修改后台任务的继续语义，不杀用户进程。

**UNKNOWN｜验收条件**：资产全局互斥、脱离进程的所有权和存活状态、真实 Android 交换/恢复、设备及完整工程逻辑套件仍缺证。另需审查并发调用 `assetsStatus` / `piCli` 时的 `recoverBundle()`：它实际可能恢复或删除目录，而候选允许多个读者并发，不能宣称这些恢复操作已经串行。本候选未进入已构建 APK，不得宣称全部安装安全问题关闭。`D:/PiAndroidTemp/temp/cache` 可能由此前复用旧测试 Fixture 访问或创建，开工前是否存在未知；未删除该共享目录，后续 Fixture 将 support 与 cache 同置于独立临时父目录。
