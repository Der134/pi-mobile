# DS1 独立回源审查

**FACT 事实：本审查发现两项可复现的产品缺口，不能据现有 DS1 交付认定共同锁合同已经满足。** 审查未修改 DS1 原交付、共享 App、设备或真实配置；仅在自己的新系统 TEMP 解包固定源并运行有界宿主反例。合并决定仍由 root leader 作出。

## 1. R1：启动退路会在另一个真实写者持锁时裸写（阻止合并）

**FACT**：DS1 的 `EngineService._startupSettingsTransaction` 传入 `allowIdleFallback:true`（[engine_service.dart:1560](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/engine_service.dart:1560)）；`_settingsTransaction` 捕获失败后，只要本地 `_settingsIdleNoWriter` 为 true，就允许读取并 `ConfigStore.atomicWrite`（[1582](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/engine_service.dart:1582)、[1590](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/engine_service.dart:1590)）。该谓词只检查本 EngineService 的 `_current/_stopping/_orphans/_spawns/restartTimer/cliRunning`（[1597](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/engine_service.dart:1597)），不是对外部同文件写者或锁不存在的证明。

**FACT**：实际宿主反例使用原产品 `EngineService.start()`，已有的受控 launcher/native/startup 测试边界，以及解包的真实 pi 1.5.0 `FileSettingsStorage.withLock`。设置一个存在但无法解析 `proper-lockfile` 的 CLI 路径，使 App helper 依赖失败；另一个真实 pi writer 持同一 `settings.json.lock` 9 秒后提交 `realPiWriter=1`。这与真正“尚未安装任何引擎资产”的保存用例不同：本例已有真实同锁写者。

**FACT**：第 **7004ms** 仍有真实 pi 持锁，App 已不经该锁写入 `shellPath` 和 `npmCommand`；真实 pi writer 随后提交其先前快照，最终文件只剩 `sentinel/realPiWriter`，App 两项启动写入丢失。受控 launcher 下 App `startError=null` 且状态为 `running`。这里的 App 启动/注入代码是真实产品，**新引擎进程是原宿主测试的受控替身**；不把它写成完整真实 pi 引擎启动或 Android 成功。真实 pi 的文件存储类与共同锁、Node helper 均为实际实现。

| FACT：记录 | 结果 |
|---|---|
| [DS1-STARTUP-FALLBACK.json](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/DS1-STARTUP-FALLBACK.json) | `realPiStillHoldsLock=true`；`unlockedWriteObserved=true`；真实 pi exit=0；最终 App 两项注入字段消失 |
| [DS1-STARTUP-FALLBACK.log](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/DS1-STARTUP-FALLBACK.log) | 9 秒用例实际失败，Flutter 命令退出 1；断言为“其他写者持锁期间不能裸写” |
| [DS1-STARTUP-FALLBACK-TEST.dart](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/DS1-STARTUP-FALLBACK-TEST.dart) | 可放入同一固定源码+DS1补丁副本 `app/test/host/` 重跑的完整测试源码 |

**INFERENCE**：现有“本地 idle ⇒ 没有第二个写者”的退路推理不成立，本例重新引入本任务要消除的丢更新。该结论由持锁中的真实文件变化和最终字节共同支持；若修订版本在同一反例中拒绝/等待且保留字段，则本反例可转为绿例。不能只把异常改名或把测试范围排除。

返工关闭条件：

1. 把确实尚未安装资产的既有保存路径与“现有 helper/模块/锁失效”区分；后者不得以泛型 catch 或本地 idle 判定落回裸写。
2. 保留安装前合法设置保存的独立绿例，不能以一概禁用安装前保存规避产品要求。
3. 用本反例验证模块不可用、锁忙/超时、启动与普通设置保存两入口；在另一写者持锁期间原文件不变，后续处理符合合同，所有独立字段保留。
4. DS5 最终组合重跑，DS6 最终设备另取证；本宿主反例不代表真实用户发生率。

## 2. R2：拿锁失败后 helper 不退出，5 秒失败变成约 30 秒等待

**FACT**：Node 程序在拿锁前创建并打开 `readline`（[settings_file_lock.dart:40](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/settings_file_lock.dart:40)），但 `await lockfile.lock` 位于释放资源的 `try/finally` 外（[43](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/settings_file_lock.dart:43)、[49](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/settings_file_lock.dart:49)）。若 mkdir/抢锁失败，程序到外层 catch 仅设置 `exitCode=2`，没有关闭该 input（[87](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/settings_file_lock.dart:87)）；正常路径的 `input.close` 在未进入的 finally 内。

**FACT**：直接执行从最终产品 Dart 文件提取的原始 `settingsLockProgram`，由另一个真正 `proper-lockfile` writer 持锁；第 **7.068s** helper 仍活着，stdout 为空，stderr 已有实际 `Lock file is already being held`；此时锁仍被 holder 持有、文件未改。父端显式关闭 stdin 后，该 helper 才退出 2。见 [DS1-LOCK-FAILURE-HANG.json](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/DS1-LOCK-FAILURE-HANG.json)。该提取程序 SHA256 为 `ea0a1b22bc0b5ed3d573e13a7ed42367434cd2f90c7605c3648300f4ea561edf`。

**FACT**：首个实际 EngineService 长锁用例也因此在 Flutter 默认 30 秒用例上限失败，保留为 [DS1-REAL-PI-TIMEOUT.log](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/DS1-REAL-PI-TIMEOUT.log)；它是探针的第一轮失败，**不把该超时用例本身算作 R1 数据丢失证据**。Dart 侧默认 watchdog 为 30 秒，等待首帧时没有更早的 helper 退出（[settings_file_lock.dart:122](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/settings_file_lock.dart:122)、[129](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/files/app/lib/settings_file_lock.dart:129)）。

**FACT**：DS1 自己的历史 `checks/harness-results.json` 也已包含该现象：`app` tag=`to` 的 `collect.seconds=30.485`，内部 `started=15:59:57.771223`、`finished=16:00:27.831136`；holder h4 实际 `released=08:00:06.363Z`（16:00:06.363+08）。因此失败发生在 holder 释放约21秒以后，不是报告/判据所称的“持锁期间失败”。

**INFERENCE**：没有泄露锁写入的纯协议失败也会把设置保存/启动阻塞至外层 watchdog，且测试把过晚失败算作及时失败，导致该缺陷未被现有14组检查拦住。该结论不推断 Android 的实际时延。

返工关闭条件：

1. 所有已打开的 input/输出/锁资源在拿锁失败、mkdir失败、无首帧/EOF 等路径也必须有界收尾；不能靠强制 `process.exit` 隐藏未刷新数据。
2. 实际 helper 在自身5秒锁等待预算结束后及时退出，不等30秒 watchdog；保留 stderr 原因，文件不变，释放后可恢复。
3. 修正 `harness/orchestrate.py:331–336` 的 `failed_while_locked` 判据：目前只查 exit1/异常字符串，不查失败时 holder 是否仍持锁；必须用真实释放事件/时钟/现场状态断言时序。
4. 在真实 EngineService 和纯 helper 两层各保留这项回归，不能只用 fake helper 的协议返回替代抢真实锁失败路径。

## 3. 交付文档与复跑问题（不改原交付）

**FACT**：本轮逐项检查 DS1 `SHA256.json` 的 **76** 个成员，无缺失、无摘要不匹配、无额外成员；树内总计 **77** 文件（含清单自身）。`REPORT.md:175` 的“53个文件”是旧值，用户摘要“共76文件”也需明确是否排除清单。

**FACT**：`checks/patches-verify.json.afterImages` 是 **8** 项，不是报告/摘要的7项。既有 record 证明它所列 patch check/apply及后像；本审查没有把该记录冒称为自己独立重跑全部补丁。

**FACT**：`harness/README.md` 声称路径通过命令参数/环境传入，但 `harness/orchestrate.py:4–12` 硬编码已删除的 worker TEMP，并从中推导 CLI/SM/红绿 powerline/输出。原封运行会依赖旧路径，不能作为耐久复跑入口。未运行该脚本，也未访问/重建该旧 TEMP。

**FACT**：报告把“完整 `tools/run-logic-tests.ps1`”与“同一64文件的自制parallel runner”混写。可核历史 `checks/logic-suite-parallel.json.runner` 明示后者，64/64为其记录。DS5应按最终源正常项目runner另跑，不以文件集相同抹掉运行方式差异。

**FACT**：`checks/harness-results.json` 的 cold-start `samples_seconds` 是 `[0.466,0.474,0.434,0.450,0.413]`、median=0.45秒。报告另写的 `179/334/262/179/256ms` 必须明确是哪个独立原始记录、测量的是helper内部还是Dart进程端到端；不能把两者混称同一次最终5样本。两类数都不是 Android 数据。

**FACT**：proper-lockfile 的 stale=10s 是锁可被后续竞争者回收的阈值；进程被杀后没有清理者时，目录不会自行在10秒内消失。“锁目录最多滞留10s”需改为“至少陈旧阈值后，由下一竞争者检测并回收”，附平台/时钟/重试边界。

**UNKNOWN**：`EngineSetup._ensurePiHome` 未纳入锁、auth及其他配置多写者属于DS1已登记边界；本审查没有凭静态说明接受它们全部安全，也没有新增其产品反例。需要DS5按最终真实调用路径证明启动/迁移与设置写入时序。设备/Android helper性能、完整合并测试仍缺，DS6/DS5补证。

## 4. 审查材料与保留目录

**FACT**：新审查 TEMP 为 `C:/Users/12648/AppData/Local/Temp/pipocket-ds1-lead-review-jp2ohedg`，记录于 [DS1-REVIEW-WORK.json](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/DS1-REVIEW-WORK.json)。按 root 最新要求保留待复核，不删除、不触碰旧拒删根。

**FACT**：固定 C3 ZIP SHA256=`9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`；复制产品后像后通过 `flutter pub get --offline --enforce-lockfile`。实际反例测试未改任何产品文件、没有运行重资产全套。新生成的测试源码已保存在本审查目录；长锁直接Node探针的原始提取程序留在自有TEMP的 `case-lock-rejection/program.cjs`。

**FACT**：一轮超时实验后只按精确新TEMP命令行筛查了自己的 Node/libnode/Dart 进程；未终止共享ADB/Java/Gradle。后续两个有界反例均已自然结束或finally终止其自有holder/helper，测试异常未写共享配置。没有手机/平板操作，没有真实模型、授权或计费。

**INFERENCE｜建议返工范围**：先由DS1解决R1/R2及其错误通过判据，收窄文档为实际证明范围，生成新的窄补丁/后像/完整清单；当前补丁不作为“共同锁已完成”的DS5接受输入。其余原有健康路径和跨进程成功证据可以保留为历史，不需要为消除红例而从头重写方案。
