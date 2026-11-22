# 引擎资产并发恢复与重启复核

**FACT｜R3 进行中**：为避免 lens 通用安装与短暂恢复重叠被误提示为“应重置资产”，R3 让通用安装等待已预约恢复；真实压缩包截断负例、恢复失败传播、真实两入口和同 isolate 跨实例轻量回归通过（`LITE-R3.json`、`GREEN-R3.json`、`CROSS-GREEN-R3.json`）。这些轻量测试尚未证明真实 lens 归档等待后完整安装。R3 与 npm 入口补丁只完成字节 check/apply（`COMBO-CHECK-R3.json`），大资产反向互斥和原资产完整回归按 leader 要求暂停，**R2 的 4/4 不能当作 R3 通过证据**。R3 跨 isolate 3/3 仍有一方路径异常（`CROSS-ISOLATE-R3.json`）。

**FACT｜恢复红例**：同一固定资产派生的恢复现场，并发调用真实 `EngineSetup.assetsStatus()` 与 `EngineSetup.piCli()`，原实现的一方因并发删除 `pi-apk` 报 `PathNotFoundException`，另一方成功；最终安装判据为 true、journal 不存在（`RED.json`、`red.stdout.log`）。夹具复制真实资产中的必要文件与 marker，不是完整安装树；该次未观察到数据丢失。

**FACT｜局部修订与测试**：`recovery-r2-product.patch` 把同一 Dart isolate 内的恢复、安装和重置状态共享；同一 support 的并发恢复共用一个 Future，其他 support 的并发恢复拒绝。真实两入口同一测试转绿；真实资产测试共 4/4，覆盖恢复失败后修复再试、安装期间拒绝恢复/重置/其他安装、重置期间拒绝恢复/安装并保留 canary（`GREEN.json`、`MUTUAL.json`、`mutual.stdout.log`）。静态分析零问题；补丁对原始 R6 事务文件 check/apply 后像一致（`RECOVERY-R2-PATCH.json`）。

**FACT｜实例与 isolate 边界**：同一 isolate 中两个独立事务实例对同一现场并发恢复，修订前 3/3 各有一方路径异常，修订后 3/3 两方成功（`CROSS-RED.json`、`CROSS-GREEN.json`）。在 Windows 使用两个独立 Dart isolate 的受控测试，修订后 3/3 仍有一方路径异常；每轮最终安装判据为 true（`CROSS-ISOLATE.json`）。本轮未证明跨进程互斥、Android 行为或数据丢失。

**FACT｜与 npm 入口候选的组合**：npm 入口 R2 补丁与恢复补丁依次 check/apply 均成功，组合后像 SHA256 `8296151a31787f73400ff03e5f674d6d7e7aa2b9a6766b25e2ea87dfb199a8c7`（`COMBO-CHECK.json`）。这是字节级兼容，组合运行时尚未验证。

**FACT｜重启优先级**：原 assetgate R2 在重启发布 stopped 时，同步监听器可抢占安装，使先发重启失败。使用真实 EngineService 与真实 Dart 子进程，同一断言红→绿；修订在 restart 全程持有 pending-start 预约，失败后释放（`RESTART-RED.json`、`RESTART-GREEN.json`）。完整两文件宿主回归 52/52，分析零问题，109 项输入哈希前后不变（`RESTART-ALL.json`）；增量补丁与固定后像见 `RESTART-PATCHES.json`。

**UNKNOWN｜仍未关闭**：独立 isolate/进程需要可核验的跨边界互斥，不能把 isolate 静态状态当作全局锁；后台 detached runner 在资产交换时继续使用旧目录的风险仍未解决。`EngineSetup.resetEngineAssets()` 包含引擎隔离、lens 隔离和重装多个步骤，此事务类门只保护各步骤内部，跨步骤互斥依赖尚未验收的 EngineService 局部门。未验证 Android、真实设备/崩溃掉电、完整工程逻辑套件或最终组合。上述候选均未合入任何 APK。
