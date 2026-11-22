# DS1-R2 交付报告：共同 settings 写入退路再修（异常分类 + 共同锁互斥）

**Worker**：DS1-R2（DeepSeek 执行 worker；不自行批准合并、不发布、不改共享资产、不操作设备）
**生成时间**：2026-11-05T23:5x+0800（本机 Asia/Singapore）
**范围**：只修 leader 复审指出的“版本/完整性失败仍无锁写 settings”实际反例；保留 DS1-R1 原两个红例修复；不改无关功能、不重做基线报告、不叠未接受的 DS2-R2 产品。
**结论**：**REVIEW-GATE-MET（待 leader 复审，不自行接受）**——4 个“已有资产但不可用”路径在真实旧 pi 1.5.0 持锁时不再写入（原判据红→绿）；原 R1 两例修复与全部回归保留；未关闭项与 UNKNOWN 见 §8。

---

## 1. 返工要求 → 证据对照

| 返工要求（RETURN-DS1-R2） | 本轮证据 | 状态 |
|---|---|---|
| 版本不匹配不得再作为“无第二写者”证明 | piCli 抛 `EngineAssetsNotInstalledException« 仅当 support 无任何运行资产；版本不匹配→`EngineAssetsUnusableException«。红例观测 oldVersion=13、apkWants=14、真实旧 pi 持锁 | **FACT 已修** |
| 已有资产+坏 manifest / 缺 marker / 不完整 bundle 同样参加共同锁或明确失败不动字节 | 4 个独立 case（每例独立目录+真实 holder+独立时序）：saveFailed=true、持锁期间字节不变、锁未被 App 释放、afterPiCommit 保留 realPiWriter、无 appProbe 丢失 | **FACT 已修** |
| 全新安装前保存继续支持，且跨进程安全条件可证明 | `hasRuntimeAssets« 为 false 才允许；fresh/fresh-bad-manifest 两例仍可保存（无锁、无运行资产） | **FACT 保留** |
| 原红例原判据转绿；失败不假报 running；锁释放后恢复保存保留双方字段 | 同入口/同 holder 用例：unlockedWriteObserved=false、bytesUnchanged=true、startStatus=crashed+lastError 可见；修复缺陷后 recovery save 产出 `{"sentinel":42,"realPiWriter":1,"appProbe":1}« | **FACT 转绿** |
| 原 R1 两红例、helper 预算、三写者、15 场景 harness、原 logic runner、受影响 runtime、dart analyze 继续保留 | 见 §6：全部实际 exit 记录；dart analyze 文本 `No issues found!« | **FACT** |
| 不新建 catch-all、不只重命名异常、不只查本实例 idle、不新增第三方库 | 产品只改 2 文件；无新依赖；无 catch-all；EngineService/SettingsManager 职责不变 | **FACT** |
| Windows 结果不写成 Android 通过 | 全部证据均为 Windows 主机；Android/平板一律 UNKNOWN（§8） | **FACT** |

---

## 2. 输入、基线复建与开工状态（FACT）

- **FACT** 本轮自有工作 TEMP：`C:\Users\12648\AppData\Local\Temp\pi15-ds1r2-20261105-230106«（本机系统 TEMP 下唯一目录；验收归档后删除，见 §10）。
- **FACT** 共同基线 `C3-R4/final-v2/candidate-source.zip« sha256=`9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c«，600 成员；`zipfile.testzip()==None«；成员无绝对路径/..；新 TEMP 解出。
- **FACT** 先核原清单再应用：`git -c core.autocrlf=false apply --check« → apply 两个 DS1-R1 cumulative 补丁均 exit 0；19 个 R1 后像（5 产品 + 14 测试）逐字节等于 `DS1-R1/files/**«（`checks/setup-candidate.json«）。
- **FACT** 前置哈希逐项匹配：DS1-R1 `SHA256.json«=`ea454bf065c291299fccb3fc0560f8dfc14c870f98cc724d7d617112a54914bc«；产品补丁=`0c9b9099…a375fc«；测试补丁=`be180197…fb8379«；powerline 补丁=`14c1e115…«（本轮未改）。
- **FACT** 引擎资产：W3 `pi.tgz« sha256=`65fb4a06…ba8b8c«（pi 1.5.0，含 `dist/core/settings-manager.js« 的 `FileSettingsStorage« 与 `proper-lockfile« 4.1.2）；`C3/fixed-npm.tgz« sha256=`44fdbe62…f5dc5«（powerline red index.ts=`17a0223e…«，green 后像=`ffb03250…«）。
- **FACT** 工具链：Dart 3.13.4、Flutter SDK F:/flutter-sdk、Node v24.21.0、Python 3.14.7、git 2.55.0、pwsh 7；离线依赖 `flutter pub get --offline --enforce-lockfile« exit 0。
- **FACT** 双仓开工=收尾：根仓库 HEAD `69ec4837…«、`git status --porcelain« 2275 行；pipocket HEAD `7182ed94…«、53 行（与开工相同，本 worker 未写这两个仓库）。
- **FACT** 详细输入完整哈希见 `INPUTS.json«（含项目四文档、R1 交付与补丁、leader 复审输入、DS2 合并输入、资产与工具链）。

---

## 3. 红例复现：R1 后像 + 真实旧 pi holder（FACT）

**环境边界（明确假平台）**：path_provider 返回受控 support 目录；`nativeLibraryDir« 指向含 node.exe 副本的目录；APK manifest 由 `flutter/assets« handler 提供受控 JSON。**真实部分**：实际归档 `EngineSetup.piCli«、实际 `EngineService.settingsTransaction«/`start«、真实旧 pi 1.5.0 `FileSettingsStorage.withLock('global')«（W3 pi.tgz 解出）作为外部 holder。不启动设备、不访问用户配置。

**FACT 红例（R1 后像）：exit 1，实测 stopwatch 25.2s（runner 内部 00:20）。** 4 个 case 均复现 leader 的缺陷：

| case | piCli 异常 | saveError | 持锁期间字节 | afterPiCommit | appFieldLost | holder 退出 |
|---|---|---|---|---|---|---|
| version-mismatch（旧 asset13 有效、APK 要 14） | EngineAssetsNotInstalledException | **null** | `{"sentinel":42,"appProbe":1}«（原字节被改） | `{"sentinel":42,"realPiWriter":1}« | **true** | 0 |
| bad-manifest（已有资产+清单不可读） | 同上 | null | 同上 | 同上 | true | 0 |
| missing-marker（已有资产+缺 marker） | 同上 | null | 同上 | 同上 | true | 0 |
| incomplete-bundle（已有资产+缺 required 文件） | 同上 | null | 同上 | 同上 | true | 0 |

- **FACT** 锁在 App 失败期间仍存在（lockPresentDuring=true）、holder 进程存活（holderAliveDuring=true）、旧 pi 退出码 0。
- **FACT** 红例中 `startStatus=crashed« 但 `settingsTransaction« 静默成功（saveFailed=false），与 leader 复审一致。
- **FACT** 2 个“真正全新 support”正例在红例基线也保存成功（fresh / fresh-bad-manifest），说明分类不是“一律拒绝”。
- **FACT** 证据：`checks/red/«（stdout/stderr + 6 个 case JSON + 汇总 `checks/red-green-summary.json«）；产品哈希=`engine_setup 7c866f37…«、`engine_service 1c2fd92f…«（R1 后像，测试前逐字节恢复）。

---

## 4. 最小修复（产品只改 2 文件；FACT）

### 4.1 `app/lib/engine_setup.dart«
- **FACT** `EngineAssetsNotInstalledException« 收窄为“该 support **从未有过任何运行资产**”，文案改为“引擎资产尚未安装…”。
- **FACT** 新增 `EngineAssetsUnusableException(reason)«：已有资产但版本不匹配/文件不完整/marker 或清单不可读时抛出，明确表示“不构成无第二写者证明”。
- **FACT** `piCli()« 顺序：recoverBundle → manifest 读取 → `isBundleInstalled« 为真则返回 cli；否则若 `hasRuntimeAssets(support)==false« → NotInstalled；否则 → Unusable（reason 区分“清单不可读”/“版本不匹配或文件不完整”）。
- **FACT** 新增 `hasRuntimeAssets«：存在性判据（marker、journal、pi-apk、npm、`.engine-assets-*«/`.pi-apk-*«/`.npm-*« 残留；support 不存在=false；目录不可读=保守 true）。判据是“曾经有资产”的存在性，不是可用性；只用于否决“从未安装”分类，不作写权限证明。

### 4.2 `app/lib/engine_service.dart«
- **FACT** `_cliContext« 对 `EngineAssetsUnusableException« 保留类型上抛（与 NotInstalled 并列，不再包装成路径/环境错误）。
- **FACT** `settingsTransaction« 新增 catch：Unusable → 抛 `RpcException(e.toString())«，**不进入** `_preInstallSettingsWrite«，保持原字节。原有 NotInstalled→安装前保存、UTF-8 损坏→拒绝/备份语义不变。
- **FACT** 注释更新为：仅“从未安装”可证无第二写者；已有资产不可用必须可见失败。
- **FACT** 未改 `settings_file_lock.dart«（R1 helper 生命周期/5s 预算不动）、未改 `settings_manager.dart«/`config_store.dart«；未新增依赖；未加 catch-all/重命名式假修；未用“本实例 idle”作论据。
- **FACT** 失败语义：不可用资产下 `start()« 在 piCli 处失败，status=crashed、lastError 含“引擎资产不可用…请重新安装引擎资产”，不会假报 running，也不会先裸写 settings。

### 4.3 为什么选择“明确失败”而不是“用旧资产共同锁”
- **INFERENCE** 旧 pi-apk 虽可提供 proper-lockfile，但版本不匹配/不完整时把旧 cli 继续当“锁能力提供者”会扩大旧运行时的语义面，且对“缺 required 文件/清单不可读”没有可复核的写入安全论据。本轮取返工要求允许的第二条：**明确失败且不动字节**；任何失败路径都不满足“无并发 writer”证明时就不写。
- **ASSUMPTION** 产品上“升级 APK 后旧资产 13”场景的用户路径应为引擎页重装资产；严格失败的错误可见性不在本补丁内改 UI（见 §8 Open O5），需 DS5/DS6 在最终组合确认提示可见。

---

## 5. 绿例：同入口/同 holder，原判据转绿（FACT）

**FACT 绿例：exit 0，6/6 通过，实测 stopwatch 24.4s（runner 内部 00:19）。** 每例独立目录与独立 3s holder 时序：

| case | piCli 分类 | save | 持锁期间 | start | 恢复保存（修复缺陷后） |
|---|---|---|---|---|---|
| version-mismatch | EngineAssetsUnusableException(“版本不匹配或文件不完整”) | 失败可见 | 字节不变、锁仍在、holder 活 | crashed + lastError | `{"sentinel":42,"realPiWriter":1,"appProbe":1}« |
| bad-manifest | Unusable(“清单不可读”) | 同上 | 同上 | crashed + lastError | 同上 |
| missing-marker | Unusable(“版本不匹配或文件不完整”) | 同上 | 同上 | crashed + lastError | 同上 |
| incomplete-bundle | Unusable(“版本不匹配或文件不完整”) | 同上 | 同上 | crashed + lastError | 同上 |
| fresh | NotInstalled | 成功（无锁，无运行资产） | — | — | 写入 appProbe，保留 sentinel |
| fresh-bad-manifest | NotInstalled | 成功（同上） | — | — | 同上 |

- **FACT** 4 个持锁 case：`unlockedWriteObserved=false«、`bytesUnchangedDuringLock=true«、`lockPresentDuring=true«、`holderAliveDuring=true«、`oldPiExit=0«、`afterPiCommitKeepsRealField=true«、`appFieldLostAfterPiCommit=false«、`lockReleasedAfterHolder=true«。
- **FACT** “恢复”步骤先修复该 case 的资产缺陷（切换 manifest 到 13 / 补 marker / 补 jiti 文件），并用真实 `EngineAssetTransaction.isBundleInstalled« 断言 pred=true；随后 App 通过真实 Node helper + 真实 common lock 保存，三方字段齐全，锁最终释放。
- **FACT** 证据：`checks/green/«（stdout/stderr + 6 个 case JSON）；产品哈希 `engine_setup c983f679…«、`engine_service 6b1ffa03…«、新测试 `0ee0b14b…«。

---

## 6. 回归矩阵（全部 Windows 主机实测；exit/耗时/数量均为实际值）

| 项 | 命令（candidate/app 或 repo 根） | 实际结果 |
|---|---|---|
| dart analyze | `dart analyze« | **FACT** exit 0；文本 `No issues found!«（9s；`checks/analyze-final.*«） |
| 原项目 logic runner | `powershell -File tools/run-logic-tests.ps1«（在候选根） | **FACT** exit 0；**64/64 全部通过**；419.1s（`checks/logic-runner.stdout.txt«；stderr 为 Flutter build hook 进度噪声） |
| 受影响 runtime 8 文件 | engine_lifecycle/engine_temp/data_safety/extension_ui_host/foreground_resume/run_recovery/session_guard_hardening/settled_barrier | **FACT** exit 0；**99/99 All tests passed**；105.5s（`checks/runtime-affected.*«） |
| R1 原 leader repro 1（逐字节保留） | DS1-STARTUP-FALLBACK-TEST.dart（sha=`8f03b621…986ae«） | **FACT** exit 0；1/1；11s；观测 unlockedWriteObserved=false、startError=helper 依赖缺失、engineStatus=crashed、afterBoth 保留 realPiWriter（`checks/repro-*result.json«） |
| R1 原 leader repro 2（逐字节保留） | DS1-REAL-PI-TIMEOUT-TEST.dart（sha=`cc892d5a…ee32b«） | **FACT** exit 0；1/1；9s；观测 realPiStillHoldsLock=true@7007ms、unlockedWriteObserved=false、helper 5149ms exit 2、crashed |
| R1 host contract | ds1_r1_contract_host.dart（env DS1_NODE/DS1_PI_CLI/DS1_PI_SM） | **FACT** exit 0；6/6；40s（含 7-9s holder 检查点） |
| R1 settings lock host | settings_lock_host.dart（同 env） | **FACT** exit 0；8/8；23s |
| R1 settings manager host | settings_manager_host.dart（env C1_R2_SUPPORT/C1_R2_EVIDENCE） | **FACT** exit 0；2/2；1s |
| 15 场景跨进程 harness | `DS1-R1/harness/orchestrate.py«（新 TEMP、显式输入；preflight OK） | **FACT** exit 0；76s；**SUMMARY 15/15 全 true**（含 s8-lock-timeout 新判据、s11-helper-lock-budget 4-9s 自行 exit 2、s7-three-writers-merge、stale 语义）；`checks/harness-results.json« |
| leader 原 exception 测试（未改 assert） | DS1-R1-EXCEPTION-TEST.dart（sha=`106ea862…434c«） | **FACT** exit 1；6.4s；失败点 line 82 `expect(..., isA<EngineAssetsNotInstalledException>())«，实际为 EngineAssetsUnusableException —— 旧异常类型断言按返工要求必然改变，**不是行为失败**；该文件未改、行为判据由 §5 同入口用例覆盖（不把它计作绿） |
| c3_abort_wiring_test | 单文件 | **UNKNOWN**：5 通过/6 失败，失败点 `Platform.environment['C3_ABORT_TRACE']!« 空值（外部设备轨迹文件缺失）；不计 PASS，不属于本补丁回归 |

- **FACT** 测试缝未进入生产默认分支：`settingsTransactionOverride«/`debugSettingsTransactionOverride« 仍仅测试注入，生产路径为 null（R1 已记录，本轮未改）。
- **FACT** 新增 DS1-R2 用例可通过 env 复跑：`DS1R2_ROOT« + `DS1R2_NODE«；fixture 生成脚本与 holder 脚本归档于 `checks/fixtures/«。

---

## 7. 补丁与逐字节验证（FACT）

| 补丁 | 前置 | sha256 | 验证 |
|---|---|---|---|
| `product-app-settings-lock-R1-R2-cumulative.patch« | C3 基线 `9cba3213…« | `b3cd5979066efa3195e2dde4a8fd6bc55eec8484be982d721a5061b2174c7e34« | 新 TEMP 全新解包：check 0 → apply 0；5 产品后像逐字节匹配 |
| `tests-settings-lock-R1-R2-cumulative.patch« | 同上 | `0d37f2af809e5a291dee3bae61f963ab02f37e5d74dae0dd0254302fd8f7f5dc« | check 0 → apply 0；15 测试后像逐字节匹配 |
| `product-engine-setup-unusable-R2.patch«（R1 增量） | DS1-R1 产品后像（engine_setup 7c866f37…、engine_service 1c2fd92f…） | `9fd5393640e92808c5125ff21b0a0a0e25ffa09ec396385c84482b6a13687a89« | 对 DS1-R1 files 后像 check 0 → apply 0；2 文件后像匹配 |
| `tests-ds1-r2-exception-host.patch«（R1 增量） | DS1-R1 测试后像 | `bcc98260a235d868ca7239aa0ad08f3fbd83a1a12a33c79854ec7b69d3e7f63a« | check 0 → apply 0；新测试逐字节匹配 |

- **FACT** 后像：`files/app/lib/engine_setup.dart«=`c983f6797134694d3da1e540e93d7391be654a30d450b67c495dfe6cddcc83ac«；`files/app/lib/engine_service.dart«=`6b1ffa0394340ab5b088c33e233a9b20001421f547c2a9c31c72ce96608e9db9«；`files/app/test/host/ds1_r2_exception_host.dart«=`0ee0b14b3fd6bd7eef873daf1ff50e08cd398119720c9b28fb4efd46b142cdd3«。
- **FACT** powerline 沿用 R1 固定前后像（006a9b6d… → ffb03250…），本轮未升级；fixed-npm.tgz 未重打包（DS5）。
- **FACT** 行尾：两个产品文件 CRLF（与 R1/候选一致），新测试 CRLF；补丁应用后逐字节验证，无 CRLF→LF 全文件漂移。
- **FACT** `checks/patches-verify.json« 记录上述 check/apply 与逐文件哈希。

---

## 8. 未关闭 / UNKNOWN（不得据本交付宣布 DS1 关闭）

1. **UNKNOWN（DS5/DS6）** Android 真机/平板：Node helper 冷启动、5s 锁预算 wall time、Android 上“旧资产 13 + APK 要 14”的实际 UI 提示与恢复流程。缺：DS6 在最终候选上的设备证据。
2. **UNKNOWN（leader）** leader 原 `DS1-R1-EXCEPTION-TEST.dart« 仍硬编码旧异常类型断言（§6）；文件按纪律未改。缺：leader 决定是否更新该复审输入的断言；行为判据已由 DS1-R2 host 用例覆盖。
3. **UNKNOWN（DS5/DS6）** 严格失败的用户可见性：本补丁未改 UI；start 失败为 status=crashed + lastError，需最终组合走真实页面确认错误展示。
4. **OPEN（leader/DS5）** `EngineSetup._ensurePiHome« 首启/迁移写者仍不在共同锁内（继承 DS1-R1-O2）；本轮未用 idle 假设关闭。
5. **OPEN（后续 worker）** auth.json/models.json/engine_args.json/mcp.json 多写者未处理（继承 DS1-R1-O3）。
6. **OPEN（DS5）** fixed-npm.tgz 重打包（powerline 后像 ffb03250 入包）、DS2-R1 lens/asset14 逐块合并；禁止整文件互相覆盖（见 `DS5-MERGE-NOTES.md« / `INTERFACE-DS5.json«）。
7. **UNKNOWN（DS5/CI）** c3_abort 6 例需外部 `C3_ABORT_TRACE« 设备轨迹；本轮 5/11 通过、6 例环境缺失，按 UNKNOWN，不计通过。
8. **UNKNOWN（DS6）** 被杀进程遗留锁目录在 Android 的回收语义（stale=10000ms 为后继竞争者阈值，不是自动消失）；Windows harness 已按此断言。
9. **未做/未声明**：无 Android/平板/模拟器操作；未改共享 pipocket、旧 handoff 输出、根十文档、`pi-agent-feature-book.md«；未重打包共享资产；未批准合并；未证明真实用户并发发生率。

---

## 9. 复跑指引

1. 从 C3 基线解包（sha256 9cba3213…），或从 DS1-R1 后像开始（sha256 见 INPUTS.json）。
2. `git -c core.autocrlf=false apply --check <patch>« → `apply«：
   - C3 起：两个 cumulative 补丁；
   - R1 后像起：两个增量补丁（产品/测试分开）。
3. 离线依赖：`flutter pub get --offline --enforce-lockfile«（exit 0）。
4. DS1-R2 反例复跑：
   `$env:DS1R2_ROOT = "<自建TEMP>"; $env:DS1R2_NODE = "D:/Programs/nodejs/node.exe"«
   `python -X utf8 checks/fixtures/prep_cases.py«（把脚本内 ROOT 改成本轮 TEMP）
   `flutter test --no-pub --reporter expanded --concurrency=1 test/host/ds1_r2_exception_host.dart«
5. R1 回归：env `DS1_NODE/DS1_PI_CLI/DS1_PI_SM« 跑 host 三套 + 两个 repro；`C1_R2_SUPPORT/C1_R2_EVIDENCE« 跑 settings_manager_host。
6. harness：`DS1-R1/harness/orchestrate.py« 按 `harness/README.md« 传 `--work/--out/--node/--dart/--pi-cli/--pi-sm/--runtime-red/--runtime-green/--lock-dart«。
7. 外部输入与历史 TEMP 路径：`checks/**« 中的 TEMP 路径为历史记录；所有输入均有持久来源与哈希（INPUTS.json），fixture 可由 `checks/fixtures/prep_cases.py« 重建。

---

## 10. 交付自检（写完即复核）

- **FACT** `SHA256.json«：覆盖交付目录除自身外全部文件（相对路径排序、64 位哈希、不含自身）；写入后重新遍历磁盘双读比对（`checks/delivery-verify.json«）。
- **FACT** 产品/测试后像与补丁验证见 §7；`checks/patches-verify.json« 记录 check/apply 与逐字节匹配。
- **FACT** 共享仓状态：根仓库/pipocket HEAD 与 porcelain 计数与本轮开工相同（§2）；本 worker 未写共享仓、未操作设备。
- **FACT** 本轮 TEMP 在归档验收后删除并复读不存在；只清本轮自有 TEMP，旧拒删根不碰。
- **FACT** 交付目录：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-R2/«（产品/测试补丁分开、R1 增量与 C3 cumulative 同列、前置 SHA 精确标注）。

---

## 11. 结论口径

- **FACT**：版本/完整性/manifest 失败路径在真实外部 pi 持锁时不再写入；原 R1 两红例与全部既有回归保留；产品仅 2 文件最小修复。
- **INFERENCE**：业务上“升级 APK 但未重装资产”将表现为启动失败/设置保存失败并提示重装，而非静默丢字段——更安全，但最终 UI 可见性需 DS5/DS6 确认。
- **UNKNOWN**：§8 所列；缺证据与 owner 已逐项写明。
- **不自行接受**：本交付等待 leader 复审；DS5/DS6 继续独立验证，最终设备与合并字节不由本报告批准。
