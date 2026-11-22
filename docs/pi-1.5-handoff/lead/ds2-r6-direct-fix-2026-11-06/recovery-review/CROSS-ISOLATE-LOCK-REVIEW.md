# 资产恢复跨执行单元锁：候选暂不可接收

**FACT**：真实 `EngineSetup.assetsStatus()` 与 `EngineSetup.piCli()` 并发恢复测试出现 `PathNotFoundException`；同一次观测中最终旧资产及 marker 保留。见 `RED.json`；不能据此推断实际丢失用户数据。

**FACT**：R3 仅用 Dart 静态变量协调；真实不同 isolate 的三轮中每轮一侧报错，见 `CROSS-ISOLATE-R3.json`。R3 因此不能声称跨 isolate 安全。

**FACT**：新锁候选在 Windows 实测三轮真实跨进程恢复双方均成功；锁住时另一进程在约五秒超时、journal 字节未变；正常异常退出后可重获锁，杀死持锁进程后可重获锁。输入执行前后哈希一致；原始输出及复跑见 `LOCK-PROOF-WINDOWS.json`、`run-lock-proof.py`。

**FACT**：同一新候选下，持锁 isolate 被单独杀死且主进程存活，第二次取锁等待 5020 毫秒仍超时；持锁测试进程退出后清理了本次专有目录。记录见 `LOCK-PROOF-WINDOWS.json` 的 `isolate_kill`。这种情况下候选不能满足异常释放要求，禁止合入。Windows 测试中整个进程结束才可清理该文件并不证明 Android 行为相同。

**FACT**：额外尝试将锁持有者置于子进程并由 isolate 持有 stdin；Windows 上单独杀 isolate 后 5048 毫秒未收到 EOF，主进程退出后才观察到 EOF；实验脚本为 `isolate-pipe-test.dart`。此试验不支持以简单管道断连作为 isolate 死亡检测。该次专有临时目录已按精确路径删除。

**FACT**：随 SDK 的 `dart:io` 源码 `file.dart:927-941` 说明 Linux 和 macOS 上 `RandomAccessFile.lock` 是进程级锁，同一进程的 isolate 之间不足以互斥。候选在 Linux/Android 分支改用 libc `flock`，Windows 分支使用 `RandomAccessFile.lock`；`LOCK-PRIMITIVES.json` 只有 Windows 与 WSL 宿主证据，不是 Android 验证。

**INFERENCE**：原生描述符归进程所有，杀掉单个 Dart isolate 不必然关闭它；因此 Linux/Android 分支也存在疑似相同的泄漏风险。需要真实 Android isolate 终止实验和可证的持有者生命周期管理才能推翻或确认。

**UNKNOWN**：Android 的 native library 装载、真实跨 isolate 排他、isolate 终止后锁释放、应用进程重启恢复；需要在可控 Android 进程完成带独立持锁与终止的重放。锁只覆盖明确接入的事务入口，旧版本或其他写者、后台 detached 读取者、锁文件同 UID 替换，以及跨进程运行中资产目录交换均未关闭。

**INFERENCE**：可考虑应用进程集中资产事务服务，或受控原生锁代理，前提是设计能证明调用方死亡或服务结束时完成/安全终止事务，且所有参与者使用同一机制；当前没有充分证据选择实现，也不得以 5 秒超时或自动重启掩盖锁泄漏。

**FACT**：未修改共享仓库、设备或已冻结交付；新锁候选留在任务隔离树，仅供复现。用户数据、密钥与外部网络未参与本轮试验。

## isolate 退出后释放：后续实验

**FACT**：本机 Dart SDK `lib/ffi/native_finalizer.dart:239-253` 仅保证仍附着的原生终结回调在 isolate group 正常关闭前执行，不保证单独 isolate 退出时的时限。使用 ABI 正确的 C 标记函数，在 Windows 单独强杀持有对象的 isolate 且主进程存活时，10/10 次观察到终结器回调，耗时 1–2 ms；这不能推出有界保证。回放脚本和记录为 `native-finalizer-probe.dart`、`native-finalizer-probe.c`、`run-owner-proof.py`、`OWNER-PROOF-WINDOWS.json`；探针 DLL `native-finalizer-probe.dll` SHA256 `1f5a8be93895448a726c77e82bce410271476f4a01a9a11615f58cdf6e984856`，仅供宿主实验。该 DLL 使用 Android NDK clang 的 Windows target 编译 C、`ld.lld.exe -flavor link /dll /noentry` 链接，不是产品库。

**FACT**：持锁的协调 isolate 使用 `Isolate.current.addOnExitListener` 监听请求者退出，Windows 10/10 次在请求者被强杀后释放锁、重新获取成功；这是锁原语实验，不是实际资产事务，未证明协调者自身被终止时安全。

**FACT**：另一个真实文件 I/O 负例中，写文件的 isolate 被单独强杀后，同进程内 250 ms 文件大小均未变，但 5/5 次重命名失败，Windows 返回 errno 32；测试进程退出后才可清理各自目录。原始输出、执行前后测试哈希和清理记录见 `PENDING-IO-WINDOWS.json`，入口 `run-io-proof.py`。这个实验没有直接调用资产事务，不证明实际事务必然残留句柄。

**INFERENCE**：只因请求者退出就释放锁的协调者不能直接接受：它尚未证明请求者发起的异步文件操作和句柄已安全结束。可进一步评估由长期存活的单一服务实际执行并持有整个事务、为请求者提供结果通知，并确保服务异常终止时安全恢复；这涉及当前架构变化，不应在缺少实际事务红绿及 Android 验证时实施。

**UNKNOWN**：当前 App 的真实资产事务中隔离单元被杀时的文件句柄状态；Android 的退出通知、native finalizer、系统文件行为和进程生命周期；协调服务自身崩溃，以及多 App 进程、旧版本、后台 detached 读者。需针对各入口构造真实生命周期测试，不能从以上宿主实验提升结论。
