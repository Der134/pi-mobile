# ROOT-CAUSE：large 185.17 秒未完成 / 取消与生命周期 / 本环境 2 个资产测试失败

本文件只写“已证 / 未证 / 下一步取什么证据”。没有复现的一律 UNKNOWN，不写猜测修复。

## 1. 原 C3 手机 large：185.17 秒未见终稿

**FACT（观测）**：原轮 serial6 large/followup=false 请求 470,665 B、响应 641,425 B、504 个 SSE data 帧、含 tool_calls 与 DONE；serial7 large/followup=true 请求 1,261,307 B、响应 263 B、含期望终稿；followup 三个 tool id = c1-r2-6-A/B/C（与白名单一致）。界面采样 index 0/15/29 分别显示三卡“运行中 4.0/96.0/184.0 秒”，均无 final large；观察记录 found=false、seenRunning=true、elapsedSeconds=185.17。来源：`TIMELINE.json`（汇总自 lead 归档的原 `original-summary.json`、`large-observation.json`、`large-followup-tool-evidence.json`）。

**FACT（同材料的分层排除，来自归档而非本 worker 设备）**：
- 服务层：serial6+serial7 均写出并标记 DONE；日志在写响应之前记录，不能证明 App 收到终帧。
- 宿主 Agent 层：真实 pi Agent+provider 假服务 large 在 6.650 s agent_end，三工具终态 4.237/5.433/6.634 s，518 个 message_update。
- 宿主真实 CLI RPC 层：large 在 7.548 s settled，实际 stdout 6,716,458 B、最大帧 791,850 B，三工具终态非错误。
- 宿主真实 EngineService→SessionManager→ChatReducer 层：7.955 s settled，557 帧、6,734,530 B、最大行 797,615 B，三卡 output 与对应 tool_execution_end 的 text 块拼接严格相等、各含自己 FINAL 与 1 图、无 running/error/aborted 残留。

**INFERENCE**：以上四层在同一大输入下都能完成，因此“该链路在此输入上必然丢终态”被排除；问题更可能在 Android 设备侧（原生管道/布局渲染/资源与进度条件）或原轮的观察/夹具条件，而不是 DS3 现在这条宿主链路的通用缺陷。**这只缩小范围，不定位层。**

**UNKNOWN（缺什么才能定因）**：
1. 同一主候选包、同输入的一次设备运行里，**同一 run 的**：请求时间、引擎 stdout 帧时间/数量、EngineService 收帧与代号、SessionManager 消费、Reducer 权威卡、页面下一次 Flutter 帧、像素。现有材料缺这条“逐层同 run”链。
2. 该 run 的进程/内存/CPU 与是否出现“停止生成按钮仍在、无 final”的时序快照（现在只有 3 个界面采样点）。
3. 冷/热缓存、扩展加载、图片处理的同条件对照。
获取方式：DS6 执行 `tools/ds3_case_a.py`（新会话 large）与 `tools/ds3_case_b.py`（取消/正常停启/success/error/6 次上翻/large），用冻结候选 APK；脚本已在每步强制门（上一命令 settled、精确文本、假模型、APK sha、前台包名）并保留 JSON/XML/截图/时间线。若出现 STILL_RUNNING/INCOMPLETE，按脚本 red 条件停止并把证据交本 worker。

## 2. 取消与生命周期

**FACT（本地绿）**：在固定源码上，`c3_abort_wiring_test.dart` 8 个用例用归档的 96 行设备 trace（abort sha d00f00ae…、success sha 983cd844…，与 `trace-verification.json` 一致）复跑通过：取消后三卡保留 partial-X-3 与各 1 图、无 FINAL；unwritten/rejected abort 不改卡；超时未确认不标 aborted；重复 end 不串卡；旧代 settle 不改新 reducer。`settled_barrier_test.dart` 覆盖 late ack/旧代/过期 revision/follow-up 队列/detach 不死锁；`engine_lifecycle_test.dart` 覆盖停止/重启/EOF/writer close 边界。合计 runtime 71/71。
**UNKNOWN（设备侧）**：主包真实 SIGTERM 返回、writer close、忽略 SIGTERM、进程组与全部后代退出、真实旧代晚帧。诊断包（若构建）只归诊断 SKU，不能替代主包。
**下一步**：DS6 按 `PHONE-TABLET-CASES.json` B 序列采集；必要时 DS5 构建新诊断候选，DS6 绑定新 APK 哈希后补诊断侧生命周期证据。

## 3. 本环境完整逻辑套件 61/63：两个资产工具测试

**FACT**：`run-logic-tests.ps1` 在本次工作副本退出 1，`61/63`；失败文件 `asset_bundle_test.dart` 与 `asset_transaction_test.dart`（纯 Dart，直接调用 `EngineAssetTransaction` 对 7,826 成员的 `pi.tgz`/`npm.tgz` 反复解包与回滚）。
**FACT**：单独复跑两文件时，它们会在安装/回滚阶段长时间无输出（150 s 预算内未完成；长预算重跑推进到第一组 PASS 后仍长时间停住，日志 `checks/logs/asset-tests-long.log`、记录 `checks/ASSET-TESTS-LONG.json`）。同时机器上另有 worker（`pi-ds4-*`、`pi15-ds1-*`）在跑同一批资产测试（清理时观察到其进程），全机在反复解包/删除数万小文件。
**INFERENCE**：失败更像“机器级 IO/文件锁竞争 + 资产解包/回滚耗时”而非断言错误；两个测试与本 worker 改动路径（`test/runtime/ds3_frame_latency_test.dart`）无关。
**UNKNOWN**：安静机器、无并发负载时这两文件是否 63/63 —— 本 worker 未取得该对照。归档记录显示 leader 的 diagnostic-fixed 副本为 63/63（`logic.stdout:1841`），因此本 worker 不声明回归；由 DS5 在集成候选上复跑判定。
**下一步**：DS5 在集成构建窗口独占机器复跑完整逻辑套件；若仍失败，按实际错误行（而非本 worker 的耗时观察）定位。

## 4. 未做/无法做的归因

- 未构建/安装 APK，未操作设备，未取得设备帧/像素 → 设备侧一律 UNKNOWN。
- 未读取用户凭证，未跑计费调用，未复制不安全 trace-life 原帧。
- 未改产品代码：无可靠归因前不改截断/超时/图片/高亮开关来“制造通过”（`OPEN-ITEMS.json` OPEN-7）。
