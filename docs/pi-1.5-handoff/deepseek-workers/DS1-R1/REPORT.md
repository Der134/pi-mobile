# DS1-R1 交付报告：共同 settings.json 跨进程锁（复审 R1/R2 返工）

**Worker**：DS1-R1（DeepSeek 执行 worker；不自行批准合并、不发布、不改共享资产）
**时间**：2026-11-05T20:32:53+0800
**范围**：settings.json 的 App / pi 1.5.0 / pi-powerline-footer 三写者共同锁；本轮只关闭 leader 复审的
R1（启动退路裸写）与 R2（helper 抢锁失败悬挂 + 判据错误），不重做无关功能、不改旧交付目录。
**结论**：REVIEW-GATE-MET（待 leader 复审）。两个独立红例在不改原判据下转绿；无新的裸写退路；
真实 holder 持锁期间字节不变；helper 在自身 5s 锁预算内自行退出；harness 入口不再依赖旧 TEMP；
原项目 logic runner 有实际 exit。Android 与最终组合仍由 DS6/DS5 补，不写“已交付/可发布”。

---

## 1. 输入固定与候选复建（FACT）

- FACT 新工作根：C:\Users\12648\AppData\Local\Temp\pi15-ds1r1-20261105-192539（本机系统 TEMP 下唯一目录；验收后删除，交付证据已固化到本目录）。
  未使用 DS1 旧 TEMP，也未依赖其中任何路径。
- FACT C3 基线：C3-R4/final-v2/candidate-source.zip sha256 9cba3213…，600 成员；
  zipfile.testzip()==None、无绝对路径/.. 成员；解出后按 DS1 后像覆盖 8 个 afterImage 并逐一哈希匹配
  （files/ 与旧交付逐字节一致才继续）。
- FACT 引擎资产：W3 pi.tgz sha256 65fb4a06… → pi-apk/dist/cli.js、pi-apk/dist/core/settings-manager.js、
  pi-apk/node_modules/proper-lockfile（4.1.2）。
- FACT powerline 两个运行态：red = fixed-npm.tgz（sha256 44fdbe62…）解出的 pi-powerline-footer
  （index.ts=17a0223e…）；green = 同一包 + DS1 powerline 后像（index.ts=ffb03250…）。
- FACT 固定输入哈希（需求、旧交付、审查输入、工具版本）见 INPUTS.json；旧交付 76 个文件
  （不含其 SHA256.json）的目录清单摘要 = 020647e93a9c2cf8e92aebbc598b2b27d3cc773a4f94a4927a9f218dc889a50a，本轮未修改其任何文件。
- FACT 旧 DS1 交付的 8 个 afterImage 哈希与 DS1/SHA256.json 全部匹配后才开始复跑。

## 2. leader 的两个红例：原判据复跑（红）与修正后（绿）

### 2.1 R1：helper 依赖故障 + 真实 pi 持锁时启动裸写

- FACT（红，原判据）leader 的 DS1-STARTUP-FALLBACK-TEST.dart 原文件（未改一字节）在新副本上运行：
  expect(unlockedWriteObserved, false) 失败；观测：{"realPiStillHoldsLock": true, "millisecondsSinceRealPiLock": 7012, "unlockedWriteObserved": true, "startError": null, "engineStatus": "running", "afterBoth": "{\"sentinel\":42,\"realPiWriter\":1}"}。
  关键：真实 pi 在 7012ms 仍持锁，App 仍把 shellPath/npmCommand 写进 settings；pi 提交后两键丢失，
  startError=null、engineStatus=running。
- FACT（绿，原判据）同一测试文件（未改任何断言/env 口径）在 R1 候选上通过：{"realPiStillHoldsLock": true, "millisecondsSinceRealPiLock": 7015, "unlockedWriteObserved": false, "startError": "settings 锁辅助进程在 51ms 后退出（exit 2），stderr：settings-lock-helper failed: Error: Cannot find module 'proper-lockfile'\nRequire stack:\n- C:\\Users\\12648\\AppData\\Local\\Temp\\pi15-ds1r1-20261105-192539\\cases\\final2-R1/invalid-cli.js\n    at Module._resolveFilename (node:internal/modules/cjs/loader:1564:15)\n    at wrapResolveFilename (node:internal/modules/cjs/loader:1118:27)\n    at defaultResolveImplForCJSLoading (node:internal/modules/cjs/loader:1142:10)\n    at resolveForCJSWithHooks (node:internal/modules/cjs/loader:1169:12)\n    at Module._load (node:internal/modules/cjs/loader:1341:5)\n    at wrapModuleLoad (node:internal/modules/cjs/loader:261:19)\n    at Module.require (node:internal/modules/cjs/loader:1674:12)\n    at require (node:internal/modules/helpers:157:16)\n    at [eval]:50:75\n    at [eval]:105:3", "engineStatus": "crashed", "afterBoth": "{\"sentinel\":42,\"realPiWriter\":1}"}；
  随后恢复有效 helper 的新 start 保留 realPiWriter + shellPath + npmCommand
  （checks/host/ds1_r1_contract_host 同时覆盖该恢复）。

### 2.2 R2：真实 pi 持锁 9s + 有效 helper → 抢锁失败悬挂

- FACT（红，原判据）leader 的 DS1-REAL-PI-TIMEOUT-TEST.dart 原文件在旧 DS1 后像上运行：
  Flutter 默认 30s 用例上限 TimeoutException，未写出观测；日志 checks/logs/red-R2-real-pi-timeout.*。
- FACT（红，纯 helper 层）用 leader 提取的 DS1-LOCK-PROGRAM.cjs（sha256 ea0a1b22…，与本轮从旧产品文件
  提取的程序逐字节相同）配真实 proper-lockfile holder 运行：helper 在 5.0/5.5/6.0/7.0s 仍活着、stdout 空、
  stderr 已出现 Lock file is already being held；只有父端显式关 stdin 后才 exit 2：
  {"helperAliveAt7s": true, "helperExitAfterParentClosedStdin": 2, "exitSecondsAfterHolderLock": 7.833, "settingsBytesUnchangedThroughout": null, "holderStillRunningAt7s": true}。stderr 首行：Error: Lock file is already being held。
- FACT（旧判据错误）原 DS1 harness 的 s8-lock-timeout 在复跑中仍报 failed_while_locked:true，
  但真实时间线是 holder 2026-11-05T11:30:15.198Z 已释放、App 在 30.444s 后才失败（约释放后 21s）：
  {"flags": {"holder-locked-h4.flag": "2026-11-05T11:30:06.197Z", "holder-released-h4.flag": "2026-11-05T11:30:15.198Z"}, "appCollectSeconds": 30.444, "legacyChecks": {"holder_locked": true, "failed_while_locked": true, "file_untouched_while_failing": true, "lock_released_after_failure": true, "retry_succeeds": true}}。旧判据只查 exit==1 + SettingsLockException 字符串，不查失败瞬间锁/进程现场。
- FACT（绿，原判据）R1 候选上同一 leader 测试（未改判据）通过：{"realPiStillHoldsLock": true, "millisecondsSinceRealPiLock": 7004, "unlockedWriteObserved": false, "startError": "settings 锁辅助进程在 5125ms 后退出（exit 2），stderr：settings-lock-helper failed: Error: Lock file is already being held\n    at C:\\Users\\12648\\AppData\\Local\\Temp\\pi15-ds1r1-20261105-192539\\pi-asset\\pi-apk\\node_modules\\proper-lockfile\\lib\\lockfile.js:68:47\n    at callback (C:\\Users\\12648\\AppData\\Local\\Temp\\pi15-ds1r1-20261105-192539\\pi-asset\\pi-apk\\node_modules\\graceful-fs\\polyfills.js:306:20)\n    at FSReqCallback.oncomplete (node:fs:199:5)", "engineStatus": "crashed", "afterBoth": "{\"sentinel\":42,\"realPiWriter\":1}"}；
  helper 在发起后 5125ms 以 exit 2 退出（锁预算内），真实 pi 仍持锁时字节不变。
- FACT（绿，纯 helper 层）本轮交付的 helper 程序在真实 holder 持锁时、父端不关 stdin：5.482s 自行 exit 2，
  stderr 指出锁冲突，文件逐字节不变，holder 的 .lock 仍在、holder 进程仍活：{"helperExit": 2, "helperExitSecondsSinceHolderLock": 5.482, "settingsUnchanged": true, "lockDirStillExists": true, "holderStillRunning": true, "parentClosedStdin": false, "stderrHead": "settings-lock-helper failed: Error: Lock file is already being held"}。

## 3. 修正实现（摘要，细节见 DESIGN-R1.md）

1. R1（EngineService 退路）：删除 allowIdleFallback / _startupSettingsTransaction / _settingsIdleNoWriter。
   启动期 _ensureShellPath / _injectNpmCommand 与普通设置保存一样走严格共同锁；helper/锁/协议/写入失败
   ⇒ 原字节不变、错误上抛、start() 失败（状态非 running）。
   唯一进程内写例外：EngineSetup.piCli() 明确抛 EngineAssetsNotInstalledException（安装前，可证 pi/powerline
   无法从该 support 启动）；此时仍拒绝任何本实例引擎代/CLI 存在时的写入。已安装但 helper 依赖损坏不属于此列。
2. R2（helper 生命周期）：readline/stdin、锁、temp 全部进入同一 try/finally；显式墙钟锁预算
   LOCK_BUDGET_MS=5000（retries:0 + 20ms 退避，避免 proper-lockfile 250×20ms 实际被定时器抖动放大到约 7.8s）、
   收尾预算 CLEANUP_BUDGET_MS=1000；任何失败路径自行 exit 2/3，不依赖父端 30s 看门狗；只释放自己拿到的锁；
   父端改为“先关 stdin → 等 helper 退出 → 再取消 stdout 订阅”，并对 EPIPE 容错，避免成功提交被误报 exit 1。
3. 测试缝（仅测试）：假资产 Fixture 注入 settingsTransactionOverride: skipSettingsTransaction；
   SettingsManager.instance 用例用 EngineService.debugSettingsTransactionOverride=passthroughSettingsTransaction
   （生产路径永不为非 null）。这些缝不改变生产语义，只为让既有假资产用例继续验证它们原本的语义。

## 4. 严格负例与保留矩阵

FACT 新增/更新 host 用例（真实 EngineService 入口 + 真实 pi FileSettingsStorage / proper-lockfile holder + 真实 Node helper）：

- test/host/ds1_r1_contract_host.dart 6/6：
  R1（真实 pi 持锁 9s + helper 依赖故障：7s 检查点字节不变、start 失败、恢复后两方字段都在）；
  R2（helper 5s 预算内失败、失败早于 holder 释放、字节不变、释放后恢复）；
  纯 helper 4-9s 自行退出（父端不关 stdin）；设置入口锁预算失败早于释放 + 恢复；安装前保存；idle 依赖故障不裸写。
- test/host/settings_lock_host.dart 8/8（含启动加锁合并、用户自定义 shell/npm 保留、坏 JSON 启动拒绝、
  安装前保存、idle helper 依赖故障不裸写、运行中锁失败在 holder 释放前报错、真实锁等待、协议成功/截断/超时）。
- test/host/settings_manager_host.dart 2/2（既有单例写入/拒绝语义，经进程内替身保持原验证目标）。

FACT harness（harness/，真实 pi/powerline/App/锁）15/15 场景全 OK：红色基线丢更新、三写者合并、
App 与真实 pi 双向、App 持锁读取、4 组顺序合并、两 App、锁超时（新判据：失败时 holder 进程仍活、
release flag 尚不存在、.lock 仍在、失败 ≤12s、字节不变、释放后恢复）、陈旧锁（失败后锁目录仍在，
10.6s 后下一竞争者回收）、坏 JSON/UTF-8/root、写失败、阻塞可见、协议失败 5 例、项目级语义、冷启动、
helper 锁预算（父端不关 stdin，4-9s 自行 exit 2）。结果 checks/harness/harness-results.json
（sha256 2646d173bcac98af6335da3f4674e4a86cb9be89510944b76b40e9b362c29342，47 条 operations）。

FACT 保留的失败断言都检查真实状态而非只匹配异常字符串：锁目录存在性、holder 进程存活、
release flag 时间、settings 字节、helper exit code/stderr、单调耗时。

## 5. 静态检查与测试

- FACT dart analyze（candidate/app）：No issues found!，exit 0（checks/logs/analyze-r1-7.*）。
  注：leader 两个 repro 输入文件不放入候选时才会零告警；放入时只会出现它们自身的 unused_import
  （本轮未改这两个文件）。
- FACT 原项目 tools/run-logic-tests.ps1（未改脚本，直接对候选运行）：exit=0，耗时 366.262 s，逻辑测试：64/64 全部通过（PASS）。
- FACT 相关 runtime 8 文件 99/99 通过（checks/logs/runtime-r1-affected-final2.*）：
  engine_lifecycle / engine_temp / data_safety / extension_ui_host / foreground_resume / run_recovery /
  session_guard_hardening / settled_barrier。
- UNKNOWN/环境阻塞：c3_abort_wiring_test.dart 6 例需要外部 C3_ABORT_TRACE 设备轨迹文件；
  本轮失败点就是 Platform.environment['C3_ABORT_TRACE']! 空值（checks/logs/runtime-r1-modified.*），
  不计 PASS，也不属于本补丁回归。
- 冷启动样本（分列，不混称）：checks/harness/harness-results.json 中
  samples_seconds = [0.547, 0.498, 0.487, 0.431, 0.426]（Dart 进程端到端），helper_ms = [106, 93, 100, 83, 93]（helper 端到端）。
  旧报告写的 179/334/262/179/256ms 来自另一个较早的合并记录，不是本轮最终 5 样本，本轮已更正。

## 6. 对 DS1 复审第 3 节“交付文档/复跑”的更正

- FACT 旧交付 SHA256.json 是 76 成员、树内 77 文件（含清单自身）；旧报告 REPORT.md:175 的“53 个文件”
  是旧值，已在本轮报告/CHANGED_FILES.json/最终 SHA256.json 用实际计数替代。
- FACT 旧 checks/patches-verify.json.afterImages 是 8 项，不是 7 项；本轮 CHANGED_FILES.json 记录
  19 个最终后像文件（5 产品 + 14 测试）并逐字节绑定补丁。
- FACT 原 runner 与自制 parallel runner 分列：本轮只把原 tools/run-logic-tests.ps1 的 exit/耗时作为判据；
  DS1 旧交付的 parallel 64 文件结果为历史记录，不进入本轮结论。
- FACT 陈旧锁语义更正：stale=10000ms 不是“锁目录 10s 自动消失”，而是“后继竞争者在该阈值后检测并回收”；
  本轮 harness 明确断言失败尝试后锁目录仍在、下一竞争者 10.6s 后回收。
- FACT Windows/Android 分列：以上全部为 Windows 主机证据；Android 时延、冷启动、被杀锁回收均为
  UNKNOWN（DS6）。

## 7. 补丁与后像

- FACT 三个补丁（都在 patches/）：
  - product-app-settings-lock-R1.patch sha256 0c9b90990428dfe1f03be17964a37b9f5c8d8a1c47d4ec4820260c29c0a375fc：对 C3 基线 git apply --check 通过；
    apply 后 5 个产品文件逐字节等于候选后像（含 engine_service.dart R1 修正、settings_file_lock.dart R1 生命周期、
    engine_setup.dart 类型化异常）。
  - tests-settings-lock-R1.patch sha256 be1801972d96b1454c3b535fd77dddd9a6af5a6c48d7636b61e19a3671fb8379：同样基于 C3 基线；14 个测试文件
    （含新增 host/contract/runtime override）。
  - product-powerline-common-writer.patch sha256 14c1e11579ce4f7e8dc56cb07d9324358622cdc045ec246ac40c8f490273ea5d：字节不变（R1 未改 powerline）；
    前置 006a9b6d… 到后像 ffb03250… 均实测匹配。
- FACT checks/patches-verify.json 记录：两个补丁对 C3 基线的 apply --check、apply 后后像逐字节匹配、
  powerline 前置/后像匹配；checks/delta-vs-DS1-R0.patch 只作信息，说明 R1 相对旧后像改了什么。
- FACT 后像文件行尾保持：App Dart 为 CRLF、powerline 为 LF（CHANGED_FILES.json 逐文件记录）。

## 8. 范围、边界与未完成（详见 OPEN-ITEMS.json）

- OPEN（DS6）：Android/平板未测；helper 冷启动/5s 预算/被杀锁回收只有 Windows 证据。
- OPEN（DS5）：powerline 后像进入最终 fixed-npm.tgz 的 4 步重打包、DS4 最终后像合并、最终字节全量复跑。
- OPEN（leader/DS5 决策）：EngineSetup._ensurePiHome 首启/迁移写者仍不在共同锁内。R1 不再用
  “spawn 前 idle”把它当作已关闭；安装前保存的可证论据只适用于“bundle 未安装”，与该写者无关。
- OPEN（范围）：auth.json/models.json/engine_args.json/mcp.json 多写者未处理。
- OPEN（UX）：启动严格失败的错误展示未改 UI，需最终组合走一次真实 UI 路径确认可见。
- 未做：无 Android/设备操作；未改共享 pipocket 仓库、旧 handoff 输出、根十文档；未重打包共享 npm 资产。

## 9. 复跑指引（耐久入口）

- 跨进程矩阵（15 场景）：python -X utf8 <DS1-R1>/harness/orchestrate.py --work <新 TEMP> --node <node>
  --dart <dart> --pi-cli <pi dist/cli.js> --pi-sm <pi dist/core/settings-manager.js>
  --runtime-red <fixed-npm 解出的 powerline 包> --runtime-green <同包+powerline 补丁>
  --lock-dart <DS1-R1>/files/app/lib/settings_file_lock.dart --out <新 TEMP>/checks
  预检失败会 PREFLIGHT-FAIL 并 exit 2；详细输入说明与判据见 harness/README.md。
- host/contract/runtime/analyze/logic runner 的命令与 env 见 INTERFACE-DS4-DS5-R1.json 的 tests.commands。
- 两个 leader repro 原文件在 checks/repro-inputs/（逐字节保留；可直接复制进候选 test/host/ 重跑）。

## 10. 交付复核（自检）

- FACT 交付清单 SHA256.json 覆盖本目录除自身外的全部文件（按相对路径排序、64 位哈希）；
  写入后重新遍历磁盘双读比对一致；清单不含自身，文件总数以清单 members.length 为准。
- FACT files/ 后像与 CHANGED_FILES.json 的 afterSha256 一致；补丁后像与 checks/patches-verify.json 一致。
- FACT 共享仓状态：根仓库 HEAD 69ec483749f2139a548b6e2de4df968ca04e81b9、git status --porcelain 条目 2275；
  pipocket HEAD 7182ed947b97aba909dd39858d0ac0455b53262f、条目 53（与本轮开始时相同；本 worker 未写这两个仓库）。
- FACT 工作 TEMP 在本报告落盘后删除并复读不存在；原始日志已复制到 checks/logs/ 后固化，
  其 SHA 由 SHA256.json 覆盖。
- UNKNOWN 最终合并字节上的组合结果（DS5）；Android 设备行为（DS6）；真实用户并发发生率。
