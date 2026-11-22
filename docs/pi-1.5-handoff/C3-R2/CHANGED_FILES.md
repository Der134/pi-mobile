# 变更范围

**FACT**：未修改共享 `pipocket` 跟踪文件；实际设备没有执行安装或点按。本目录交付阶段性结果，不是 C3 完成声明。`root-status.stdout`、`app-status.stdout` 为本轮起点。

**FACT**：`status-tests.patch` 为 C3 原补丁的逐字节副本，相对共享 App HEAD → W3 → W4 v2 → stable 的基线。它改变 `app/lib/async_runs.dart` 和 `app/test/logic/async_runs_084_test.dart`；本轮没有新增产品代码修改。`files/` 保存此基线下的相关源码和测试，`candidate-files-before.json` 保存完整候选文件清单。`startup-candidate.patch` 在单独副本 check/apply 后静态分析退出 0；对应两文件保存于 `startup-experiment/`，没有应用到主测试候选或声称已验收。

**FACT**：`probe-faux.ts`、`faux-case.mjs` 和 `rerun-faux.ps1` 是独立测试夹具，不是产品补丁。前台及完成用例实际使用的早期夹具存为 `*-complete-foreground.*`；后续版本增加受控慢速子任务和 stop 用例。`canary_probe.dart` 是补充测试，不能替代完整套件。`prepare.py`、`inventory.py`、`rerun-checks.ps1`、`run-runtime.ps1`、`copy-flutter.py`、`build-debug.ps1` 是隔离重建及复跑工具。

**UNKNOWN**：没有本轮 APK、设备安装 APK 哈希、设备截图或最终状态补丁的 Android 运行证据。要关闭需成功构建新 debug 包，记录源码/锁/资产/扩展及 APK 哈希，并在每台设备分别运行用例。
