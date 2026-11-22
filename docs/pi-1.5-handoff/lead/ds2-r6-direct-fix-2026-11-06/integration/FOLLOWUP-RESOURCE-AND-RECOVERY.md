# DS2-R6 资源与恢复只读复核

**FACT 事实**：`engine_runtime_deps.dart` 的 `deviceTotalMemoryMb()` 读取 `/proc/meminfo` 的 `MemTotal`；`engine_service.dart` 使用其四分之一并限制为 512–1536 MiB。既有 `ds2r4_engine_heap_test.dart` 覆盖了 2048 MiB → 512 MiB 和 16384 MiB → 1536 MiB；显式 RPC 环境配置优先。代码和原测试取自隔离的 R6 后像，不是设备动态结果。

**FACT 事实**：真实引擎退出时，`engine_service.dart` 将 stderr 写入引擎日志，处理退出码并进入崩溃状态；非用户停止时最多自动重试三次。退出码本身不能判定内存不足或系统杀进程。

**INFERENCE 推断**：DS2 以前记录的约 606 MiB V8 堆下的 OOM 与当前 2 GiB 设备获得 512 MiB 限额，提示低内存设备可能仍失败；既有 OOM 的环境与待测设备不同，不能推断其必然失败。总内存不是当前可用内存，本轮没有足够证据指定安全阈值、扩大堆或自动禁用工具。

**UNKNOWN 未知**：最终包的低内存实测须在目标设备采集 MemTotal、MemAvailable、实际 NODE_OPTIONS、负载、时间序列 RSS/HWM、stderr、PID 和退出/恢复状态；区分 V8 OOM、系统终止、正常停止及等待超时。

**FACT 事实**：`EngineSetup.resetEngineAssets()` 先隔离 pi/npm，再隔离 lens，并在重装完成后仅保留最近一组隔离目录；既有 `lens_public_reset_test.dart:19-22,172-180` 明确记录并断言保留 lens 组而裁掉旧 pi/npm 组。该现有策略没有在本轮改动。

**UNKNOWN 未知**：上述公开重置的现有测试不能证明旧引擎资产可回滚；仍须独立验证同签名恢复包、失败交换及会话和配置保全。

**FACT 事实**：本续查没有操作设备、修改产品或重试被 PowerShell 执行策略拒绝的清理。本文是上一轮 `SHA256.json` 封存后的新增续查记录，不属于该原清单。
