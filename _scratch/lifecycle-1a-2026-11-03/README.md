# EngineService 1A 实施记录

## 范围与结果

**FACT**：仅实施生命周期 1A。SessionManager、TODO.md、CHANGELOG.md 与实施前哈希一致（protected-before.json / protected-after.json）；未提交 git，HEAD 仍为 94c8dcc296474fb5c9ebc3cc97cb47bfff4693ba。未执行 ADB、未装 APK、未调用模型。

**FACT**：新增不可变 LaunchSpec、每代 EngineGeneration/pending、默认可注入运行时依赖。EngineService 的 start/stop/restart/forceReset 使用生命周期 lane；启动取消、迟到 Process 回收、先监听再 running、退出末帧收尾、FGS/marker 顺序和独立警告已实现。只在发布 current 时提交路径缓存。cwdOverride 在 start 入口快照一次，未实施 desired/effective。

**FACT**：stop 预算从取消意图起为 3 秒，abort 宽限 300ms，SIGTERM 后 700ms 未退出则升级 SIGKILL；输出收尾最多 1 秒并受剩余预算约束；FGS/marker 单次观察最多 1 秒。超时保留 stopping/错误；显式 forceReset 重试仍有归属的资源清理，不通过遗忘句柄放行新进程。

**FACT**：rpcNoWait 保留交互扩展可等待用户对话框的原有语义，不引入普通 RPC 的 30 秒超时；response、写入失败、退出、代际替换、清理超时都会让已登记请求完成或失败，并通过 onDone 返回确定性结果。仍在等待用户交互的活跃进程请求不是已完成状态。

## 文件与方法

- **FACT** `app/lib/engine_runtime_deps.dart`：LaunchSpec、EngineGeneration、EnginePending；EngineProcessLauncher、EngineStartupIo、EnginePlatform、EngineActiveMarker、EngineScheduler 默认实现。
- **FACT** `app/lib/engine_service.dart`：实例依赖注入；start/_startInternal、stop/_stopInternal、restart、forceReset、_bind/_cleanupProcess、rpc/_rpc/rpcNoWait/_onLine、refreshCommands、自动恢复/自动重启和代际日志提交。
- **FACT** `app/lib/ui/engine_page.dart`：共享可用性订阅、三个 stopping switch、启停/重启/复位按钮、保活及 marker 警告；EngineViewModel 可注入 EngineService。
- **FACT** `app/lib/mcp_manager.dart`：独立 stop/start 改为一次 restart。
- **FACT** `app/test/logic/{compact_diag_frame,diag_failure_frames,diag_switch,npm_degrade}_test.dart`：诊断字段归代、私有 helper 参数和注入调用的等价契约断言；未删断言换绿。
- **FACT** `app/test/runtime/engine_lifecycle_test.dart`、`fixed_engine.dart`：23 个受控行为测试，包含真实固定响应 Dart 子进程。
- **FACT** `tools/run-runtime-tests.py`：在系统临时目录复制未改写的生产 lib 和测试，使用本机 Flutter 缓存；不下载依赖，结束删除临时目录。

## 实际命令与证据

在 `F:/workspace/pi-mobile/pipocket` 执行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/run-logic-tests.ps1
python tools/run-runtime-tests.py
```

在 `F:/workspace/pi-mobile/pipocket/app` 执行：

```powershell
F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe analyze
```

**FACT**：运行脚本内部命令是 `F:/flutter-sdk/bin/flutter.bat --no-version-check test --no-pub --reporter expanded --timeout=30s test/runtime/engine_lifecycle_test.dart`，工作目录为本轮临时测试包，记录在各 runtime 日志首行。

| 阶段 | FACT 实际输出 | 日志 |
|---|---|---|
| 默认 seam 后现有逻辑测试 | 56/56 全部通过 | seam-logic.log |
| seam 静态检查 | No issues found! | seam-analyze-2.log |
| 首批 11 用例 RED | 10 failed / 1 passed；failed_operation_does_not_poison_lane 原本就通过，保留为对照 | red-2.log |
| 首轮实现 | 11/11 All tests passed! | green-attempt-1.log |
| 增加标记删除断言后的 RED | stop_revokes_auto_resume_already_waiting_for_support：期望 marker 不存在，实际仍存在 | auto-resume-marker-red.log |
| 最终生命周期回归 | 23/23 All tests passed!；TEMP_CLEANED | green-final-4.log |
| 真实固定响应进程 | pid=592，exit=0，tail=received | green-final-4.log |
| 最终现有逻辑测试 | 56/56 全部通过 | logic-final-2.log |
| 最终静态检查 | No issues found! | analyze-final-4.log |

**FACT**：最初有受限环境无法创建临时目录的失败（red.log），随后使用允许本地临时测试的执行权限。实现过程中保留契约不匹配、静态检查及测试夹具失败日志；不计入通过结果。green-final-2.log 的 late_process_is_reclaimed 在固定 80ms 等待后尚未创建进程，读取空列表失败；现已用明确的 entered/abort/FGS 事件控制交错，未修改生产代码来迎合此时钟假设。

**FACT**：补测发现自动恢复正在解析 support 路径时，stop 原先只撤销启动却遗漏旧 marker；修复为在总预算内观察已经发起的路径查询并删除 marker，stop 不再发起 supportDir 查询。最后一批已覆盖该行为。

## 边界

**UNKNOWN**：Android Node/pi 的真实退出、信号升级、前台服务副作用及实际 UI 布局效果，需要独立安卓安装验证；本轮仅桌面受控测试，不是真机验证。

**FACT**：无法取消的资产操作、进程创建或平台调用仍未返回时，保持其归属和阻挡条件；forceReset 也不会无条件宣称回收成功。**UNKNOWN**：底层永久无回执时能否无需 App 重启恢复，当前无原生确认机制可证明。

**FACT**：未实现 session lane、sessionRevision、desired/effective 或 rename 恢复逻辑；R05 和 R05-start 的 1B 工作仍未完成。原 rpc_result_guard_test、session_file_sync_test、session_workspace_sync_test 未修改且已通过。

**INFERENCE / 复盘**：本轮需要保留的验证纪律是按事件控制时序、断言副作用也被清理，而非只断言不再启动；已有项目规则覆盖这一要求。本轮未改规则、长期记忆或进度文档。
