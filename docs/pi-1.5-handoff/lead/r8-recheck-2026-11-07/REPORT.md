# R8 复核与隔离修复记录

**FACT 事实**：本记录对应 R8 交付。R8 自排除清单包含 47 个文件，另有清单自身；逐项重算与目录列表一致。清单 SHA256 为 `fd3a9c7bf47537ccd922a1015a8c0ad055e385ad47a10955e2586556ec7d5bb1`。候选 APK SHA256 为 `a262bcbe6f44f26353f655b3f0c560920a924abd2b4d83ea804944100b3291f5`，ZIP 完整。模拟器拉回的实装 APK 哈希一致。

**FACT 事实**：R8 交付中 `tablet/events-attempt1..3.jsonl` 与三轮原始事件逐字节一致；三张 `attempt*-final.png` 与对应原截图逐字节一致。三轮各有 21 条工具结果，均为 `isError=false`；`lsp_navigation` 三轮均标记 `fallback_success`，不能据此称主 definition 路径成功。见 `checks/r8-independent-events.json`。

**FACT 事实**：三轮各有 4 条 `lens_diagnostics` 的夹具派生计数把 `typescript:6133` 列为 advisory；同一工具结果的 `details.totalBlocking` 与 `details.totalAdvisories` 将其计为 blocking。12 条更正见 `diagnostic-count-correction.json`，原始事件未改。

**FACT 事实**：R8 的 `TABLET-DEVICE-R8.json` 列出的 3 个包是 Android 应用包名，不是六个 pi 扩展。六包主功能仍需逐包设备证据，不能由这份列表推断为 3/6。

**FACT 事实**：R8 报告所列平板复跑脚本和样本文件未随 R8 清单交付，原件位于 D 盘任务目录。本轮已把样本、配置和四个脚本原字节补存到 `tests/`。脚本副本以 `.txt` 保存：其原文硬编码了当时的平板和工作路径，复跑前必须改为当前隔离设备与目录并重新核验。

**FACT 事实**：独立 API 36 x86_64 模拟器以 ARM64 转译运行同一 R8 APK；`MemTotal=2531832 kB`，测试设置含 `npm:pi-lens@4.4.8`。一次运行日志出现约 607 MB 老生代堆耗尽，见 `checks/engine-oom-2g.log`、`checks/emulator-meminfo.txt`、`checks/test-settings.json`。另一轮仅在测试配置中指定 `NODE_OPTIONS=--max-old-space-size=1024`，运行中读取到该值及引擎 VmHWM 884948 kB；约 100 秒内仅出现 `fixture_start`，测试脚本随后停止引擎，未取得矩阵终态。该对照不能证明提高上限足以解决问题。

**INFERENCE 推断**：缺少包登记能解释对应样本中的工具未找到；上述已登记包的模拟器 OOM 说明它不能解释所有失败。模拟器结果不能直接外推到 ARM 实体设备。

**FACT 事实**：在 R8 隔离副本通过 `EngineService.stop/forceReset` 复现五项清理缺口：停止后观察失败被复位忽略、停止前快照不可得被复位忽略、根进程缺失、根进程换代仍报告成功，以及后代选中后进程号换代仍发送终止信号。受控测试不向系统进程发送信号。最终补丁 SHA256 为 `d494f5d381d2766021f8d11937ab6d06cbed81dd9f3e1a1583b208a0b22ad314`，在 R8 后像上 check/apply 通过且后像逐字节一致；5 项新测试与 67 项原有相关测试共 72 项通过，产品 `dart analyze lib` 无问题。见 `R8-cleanup-fix-final.patch` 和 `checks/`。

**FACT 事实**：全项目 `dart analyze` 在 R8 工作副本已有的 `test/runtime/readiness_r6_write_red_test.dart` 报两条导入提示；该文件未在本轮修改。首次完整逻辑测试因本轮隔离副本遗漏 Android 工程而中止，失败日志保留；补齐同一候选工程后，项目原始 `tools/run-logic-tests.ps1` 以退出码 0 完成 64/64，见 `checks/logic-final-full.log`。

**FACT 事实**：包含本次清理修复的独立调试 APK 已构建，包名 `com.pipocket.pipoc.leadrecheck.debug`，SHA256 `d9c529d1f8b6f5abc2b5e0e1b45cae78a293e779d8ab55c4003997a2832dc866`；包内五份引擎资产与 R8 一致，ZIP 和调试签名校验通过。该包使用本任务生成的调试证书，见 `artifacts/` 与 `checks/build-BUILD-RESULT.json`、`checks/apk-signature.txt`。

**UNKNOWN 未知**：本次清理补丁尚未在模拟器、平板运行；终止前再次检查只能缩短身份检查与系统信号之间的竞争窗口。模拟器矩阵、六包逐包设备主功能、聊天页工具结果可见性、手机、正式同签名覆盖升级和恢复仍需各自的真实证据。
