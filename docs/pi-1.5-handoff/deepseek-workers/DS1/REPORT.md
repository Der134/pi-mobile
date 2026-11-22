# DS1 REPORT — 共同 settings 写入丢更新：最小产品补丁与真实跨进程红绿

> 状态标记遵循 AGENTS §5.7：**FACT** 已实测/可回源；**INFERENCE** 推导；**ASSUMPTION** 未验证前提；
> **UNKNOWN** 当前不可判定（写明缺什么证据、谁补）。
> 关闭条件自评：**OPEN（未批准合并）**——三写者共锁的真实交错与失败恢复已有同一最终字节证据、
> 现有配置/启动用例未退化、补丁无整文件换行噪声；仍缺 Android 设备证据与 DS5 最终字节合并后的全量复跑。
> 本 worker 不自行批准、不发布、不改共享资产。

## 0. 一句话结论

**FACT**：App、pi 1.5.0 自身、固定 pi-powerline-footer 三个 settings 写者现在使用同一把
proper-lockfile 锁（锁路径 `<file>.lock`、`realpath:false`、stale=10s）；App 的「读-改-写」在
EngineService 管理的 Node 辅助进程内**持锁完成**，powerline 在锁内**重新读**再原子写。
基线红例（真实引擎 + 真实 powerline）在同一夹具下复现；修后三写者交错、App↔真实 pi 双向、
两 App 并发、5 类 helper 协议失败、坏 JSON/坏 UTF-8/根非 object、锁超时、陈旧锁回收等 14 组受控场景全部通过。

**FACT**：本轮未改 pi.tgz/引擎资产；proper-lockfile 4.1.2 由 pi 资产自带（`pi-apk/package.json:60`）。
因此该补丁不需要引擎换代，**但需要 DS5 把 powerline index 补丁打进 C3/fixed-npm.tgz 并重打包**（见 INTERFACE）。

## 1. 交付物

| 文件 | 内容 |
|---|---|
| `REPORT.md` | 本报告 |
| `DESIGN.md` | 锁协议、失败行为、持锁窗口/预算、为什么不用纯 Dart 锁 |
| `WRITERS.json` | settings.json 全部已识别写者（进程/入口/锁/范围/file:line） |
| `INTERFACE-DS4-DS5.json` | 合入顺序、powerline 打包交接、与 DS2 的 EngineService 交叠、DS6 设备跟进 |
| `CHANGED_FILES.json` | 产品/测试文件逐项：基线哈希、后像哈希、增删行、行尾 |
| `INPUTS.json` | 30 个固定输入完整 SHA256（含本目录派发文件） |
| `OPERATIONS.jsonl` | 本轮命令/工作目录/退出码/耗时/日志指针 |
| `checks/` | analyze、逻辑套件、host 测试、runtime 测试、harness 结果、红例原始结果、patch 校验、耗时样本 |
| `product-app-settings-lock.patch` | 产品补丁（App 3 文件 + 新增锁文件） |
| `product-powerline-common-writer.patch` | 产品补丁（powerline index writer） |
| `tests-settings-lock.patch` | 测试补丁（2 新文件 + npm_degrade_test 断言更新） |
| `files/` | 全部后像文件（与补丁 apply 后的逐文件哈希一致） |
| `SHA256.json` | 交付清单 + 双读复核（不含自身） |
| `PLAN.md` / `LEDGER.tsv` | 计划与决策台账 |

## 2. 任务与边界（FACT）

- 任务来源：`docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS1-settings.md`（10 步 + 关闭条件）。
- 固定基线：`C3-R4/final-v2/candidate-source.zip` sha256 `9cba3213…5da2c`（600 成员，`testzip` 通过，无路径逃逸）。
- 真实引擎：`W3/candidate/app/assets/engine/pi.tgz` sha256 `65fb4a06…baf8b8c`（assetVersion 13 / pi 1.5.0，`zipfile` 校验通过，7826 成员）。
- powerline 后像基线：`C4-R1/main-task/powerline-index.ts` sha256 `006a9b6d…e8f51`（固定 0.22.0 的 C4 RPC 修复后像）。
- 工作根：`C:\Users\12648\AppData\Local\Temp\pi15-ds1-20261105-150822`（仅本 worker 使用；系统 TEMP 唯一目录）。
- **未做**：任何手机/平板操作、任何收费调用、任何用户凭证读取、任何共享源/权威文档写入；
  正式候选 APK/资产包未构建（不属于 DS1 职责）。

## 3. 实现（产品改动逐文件，FACT）

| 文件 | 改动 | 关键行为 |
|---|---|---|
| `app/lib/settings_file_lock.dart`（新，191 行） | 纯 Dart 协议层 | 内嵌 Node 事务程序（proper-lockfile 抢锁→读→收 next→校验 JSON object→temp+rename→committed）；Dart 侧 `runLockedSettingsTransaction` 处理帧、30s 看门狗、stderr 聚合、退出码 |
| `app/lib/config_store.dart`（+16/−1） | `ConfigStore.update` 增加可选 `transaction`；`change` 返回类型 String→String?（null=放弃写入）；原文相同跳过落盘；新增 `ConfigStore.rejectCorrupt` | 注入事务时锁内 decode+change；未注入时保持原队列/原子写 |
| `app/lib/settings_manager.dart`（+1/−1） | `_updateSettings` 传 `transaction: _svc.settingsTransaction` | 全部设置页/模型/工具等 settings 保存进入共同锁 |
| `app/lib/engine_service.dart`（+83/−37） | 新增 `settingsTransaction`/`_startupSettingsTransaction`/`_settingsTransaction`/`_settingsIdleNoWriter`；重写 `_ensureShellPath`、`_injectNpmCommand`；`_cliContext` 的 supportDir/piCli 改走 `startupIo`（默认等价） | 辅助进程由 EngineService 启动；严格模式锁失败**仅在无第二写者时**允许进程内写（安装前保存）；引擎存活/停止中绝不裸写；启动期两处写入严格解码、坏 JSON 拒绝、用户自定义 shell/npm 原字节保留 |
| `packages/pi-powerline-footer/index.ts`（+97/−21，基线 006a9b6d…） | 新增 `acquireSettingsLockSync`（createRequire pi CLI 自带 proper-lockfile、手写 20ms 退避 5s 上限）、`writeSettingsAtomic`（temp wx+rename）、重写 `writePowerlineSetting` | 原全局/项目选择语义不变；持锁后重读再写；锁/写失败返回 false 不裸写；缺协作环境时移动端（PIPOCKET_NODE_BIN）拒绝裸写、桌面保留原行为 |
| `app/test/host/settings_lock_host.dart`（新） | 7 个主机用例 | 见 §4.4 |
| `app/test/logic/settings_lock_protocol_test.dart`（新） | 17 项纯 Dart check | 见 §4.5 |
| `app/test/logic/npm_degrade_test.dart`（+12/−5） | 契约断言更新到锁内读-改写 | 保留 ISSUE-096 原意：只清本 App 写过的陈旧 npmCommand、用户自定义不动、严格解码、共同锁事务接线 |

## 4. 证据（按 DS1 提示词 10 步）

### 4.1 步骤1：WRITERS（`WRITERS.json`）

**FACT**：settings.json 共识别 6 个写者 + 1 个锁原语：
App 3 处（SettingsManager 配置保存、启动期 `_ensureShellPath`、启动期 `_injectNpmCommand`）、
App 首启/迁移 1 处（`EngineSetup._ensurePiHome`，未纳入本轮锁，见 OPEN-ITEMS DS1-O2）、
pi 1.5.0 `FileSettingsStorage.withLock`（未改，已是同锁）、powerline `writePowerlineSetting`（本轮改为同锁）。
不存在「只改 App/powerline 就覆盖引擎」的结论——引擎写入用真实 `FileSettingsStorage` 参与本轮交错实测。

### 4.2 步骤2：基线红例复跑（真实引擎 + 真实 powerline）

命令：`dart run harness/app/red_replay.dart <case> <node> harness/powerline-write.mjs <pi-cli> harness`
（基线 `ConfigStore` + `mergeSettingsPatch`；change 回调内启动真实 pi 1.5.0 RPC 会话执行 `/powerline placement above`）。

**FACT** 结果 `checks/s2-red-result.json`：`extensionAfter.powerline.placement="above"` →
App 提交后 `after.powerline.placement="below"`，`extensionUpdateLost=true`，App 自身 `defaultProvider` 存在。
即「相同合法时序真实失败」，不是手写 expected。

### 4.3 步骤3：锁协议与纯 Dart 方案否决（DESIGN §2/§3.3）

**FACT**（回源）：pi 用 `proper-lockfile 4.1.2`（`pi-apk/package.json:60`），
锁路径 `<file>.lock`、`realpath:false`、stale=10s、同步 10×20ms 重试
（`pi-apk/dist/core/settings-manager.js:117-179`；`node_modules/proper-lockfile/lib/lockfile.js:11-97,205-266`）。

**FACT**（实测 E3）：纯 Dart 兼容锁不可行——`Directory.create()` 对已存在目录静默成功（探针输出 `create#2 ok`）；
`Directory` 无 `setLastModified`（编译期报 `The method 'setLastModified' isn't defined for the type 'Directory'`）。
故采用 EngineService 管理的 Node 辅助进程复用 pi 自带库（不新增第三方依赖）。

### 4.4 步骤4/5：App 写入口（`checks/flutter-host-settings-lock.stdout.txt`）

**FACT** 7/7 通过：①启动期写入经共同锁（外部 real lock 持 700ms 时 start 等待 ≥300ms 且合并 holder 字段）；
②用户自定义 shell/npm 原字节不改写；③启动期坏 JSON 拒绝、字节保留、备份存在、修复后可启动；
④安装前保存（无引擎资产）走 idle 进程内退路；⑤引擎运行时 helper 不可用**绝不**裸写（抛 SettingsLockException、文件不变）；
⑥引擎运行时写入等待真实跨进程锁（外部持锁 700ms，耗时 ≥300ms，holder 字段与 App 字段都在）；
⑦helper 协议成功/截断/超时经真实 `runLockedSettingsTransaction` 验证。

### 4.5 步骤8：协议失败与损坏输入

**FACT** 纯逻辑 `settings_lock_protocol_test.dart` 17/17（`checks/logic-settings-lock-protocol.stdout.txt`）：
事务接线、null 放弃写入、原文相同跳过、坏 JSON 拒绝+备份+字节保留、同文件事务串行（start-one,end-one,start-two,end-two）、
helper 截断/畸形帧/超时/change 抛错透传/EOF 释放。

**FACT** harness 失败矩阵（`checks/harness-results.json`）：
`s7-protocol-failures`（5 类）、`s8-lock-timeout-and-recovery`（9s 占用 → 失败且文件不变、释放后重试成功）、
`s8-stale-lock-recovery`（SIGKILL 留锁 → 立即拒绝、10s 陈旧回收）、`s8-write-failure`（目标为目录 → 拒绝、锁释放、无 temp）、
`s8-corrupt-inputs`（坏 JSON/坏 UTF-8/根非 object：拒绝、字节保留、备份、修复后可写）、
`s9-project-settings`（项目含 powerline → 只改项目且全局不动、坏项目 JSON 两边都不动）。

### 4.6 步骤6/7：真实跨进程受控交错（`checks/harness-results.json`）

**FACT** 14/14 通过（最终一次干净运行，generatedAt 2026-11-05T16:01:24+08:00）：

| 场景 | 结果 |
|---|---|
| `s2-baseline-lost-update` | 基线丢更新重现（红） |
| `s7-three-writers-merge` | 真实 powerline 引擎 + 真实 pi FileSettingsStorage + App 事务：holder 持锁期间无任何写入泄漏/无 temp；释放后 placement=above、piProbe、defaultProvider、sentinel、userCustom 全保留 |
| `s7-app-vs-real-pi` | 两种先后：pi 先持锁 1.5s→App 等待后合并；App 先持 60ms→真实 pi 在自身 10×20ms 预算内等待后合并 |
| `s7-two-app-writers` | 两个 App 并发写各自键都保留 |
| `s7-app-read-under-lock` | 外部持锁 writer 先落盘，App 只能在拿到锁后读到它（后者出现在 App `before` 中），不覆写 |
| `s7-blocked-while-held` | holder 期间文件不变、App 阻塞、释放后提交 |
| `s7-seq-merges` | 4 组顺序（powerline→App、App→powerline、pi→App、App→pi）均合并 |
| `s7-helper-cold-start` | 5 次设置保存全部成功；helper 端到端样本 179/334/262/179/256 ms（Windows；含 Node 冷启动） |

受控顺序标记（holder-locked/released、powerline-write-start/written、pi-holding、App holding 时间戳）随用例保存在
`checks/harness-flags/`。

### 4.7 步骤9：补丁、静态检查、完整逻辑与相关 runtime

- **FACT** 补丁对**原始字节**（从 candidate-source.zip 解出；powerline 用 C4-R1 后像）先 `git -c core.autocrlf=false apply --check` 再 apply，
  7 个后像文件与 `files/` 逐字节一致、`VERIFY_OK True`（`checks/patches-verify.json`）；补丁无整文件换行噪声（App Dart 保持 CRLF，powerline 保持 LF）。
- **FACT** `dart analyze` → `No issues found!`（`checks/analyze.stdout.txt`；文本判据，非只看 exit0）。
- **FACT** 完整逻辑套件 `candidate/tools/run-logic-tests.ps1` → **64/64 全部通过**（与 @@tools/run-logic-tests.ps1@@ 相同的 64 个文件集合；parallel 4-worker 复跑，wall 498.1s，其中 asset_bundle_test 308s/asset_transaction_test 165s 为磁盘竞争下的慢文件）（`checks/logic-suite-final.*`）。
  其中新增 `settings_lock_protocol_test.dart` 17/17、更新后的 `npm_degrade_test.dart` 全部通过。
- **FACT** 相关 runtime：`engine_lifecycle_test` + `engine_temp_test` + `data_safety_test` + `extension_ui_host_test`
  → 54/54 通过（`checks/flutter-runtime-related.stdout.txt`）；既有 `settings_manager_host` 2/2 通过。
- **资源开销（实测，Windows）**：每次 settings 保存多 1 个短命 Node 进程；helper 端到端 179–334ms；
  真正持锁窗口 = 锁内读+修改+temp/rename（远小于上面的进程启动耗时）。**UNKNOWN**：Android 真机冷启动与持锁窗口（DS6）。

### 4.8 步骤10：接口交接

见 `INTERFACE-DS4-DS5.json`：App 涉及块、powerline 前后哈希、不改引擎资产、
与 DS2 的 `engine_service.dart` 交叠区域与合并顺序、DS5 必须执行的 fixed-npm.tgz 重打包四步、DS6 设备跟进项。

## 5. 未完成 / UNKNOWN（详见 OPEN-ITEMS.json）

1. **DS1-O1（device）**：Android 真机/平板证据缺，冷启动与持锁窗口未知 → DS6。
2. **DS1-O2（scope）**：`EngineSetup._ensurePiHome` 写者未纳入共同锁（仅首启/一次性迁移、spawn 前 idle）。
3. **DS1-O3/O4（scope）**：auth.json 跨进程锁、models/engine_args/mcp 的多写者假设未处理（范围外，建议后续任务）。
4. **DS1-O5/O6（integration）**：fixed-npm.tgz 重打包与 DS4 最终 powerline 后像合并由 DS5 执行；合并后必须在最终字节重跑全部检查。
5. **DS1-O7（platform）**：Windows/Android 被 SIGKILL 时锁目录最多滞留 10s（由 stale 兜底，已有回收证据）。
6. **DS1-O8（test-env）**：新增 host 测试需 `DS1_NODE`/`DS1_PI_CLI` 环境变量（未设置时自动 skip，不阻塞默认逻辑套件）。
7. **DS1-O9（env）**：`asset_bundle_test` 首次在本轮 TEMP 环境失败（同一 pristine 源码也复现），清理空间后重跑；
   若仍不稳定应在干净环境复跑，不计入 DS1 改动回归。

## 6. 复跑指引

`@powershell
# 1) 静态 + 完整逻辑（在 candidate/app）
F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe analyze
powershell -NoProfile -File tools\run-logic-tests.ps1

# 2) host / runtime（需真实 node + 已解包 pi 资产）
$env:DS1_NODE='D:\Programs\nodejs\node.exe'
$env:DS1_PI_CLI='<support>\pi-apk\dist\bundle\cli.js'
F:\flutter-sdk\bin\flutter.bat --no-version-check test --no-pub --reporter expanded --concurrency=1 test/host/settings_lock_host.dart

# 3) 跨进程受控交错（本 worker harness，Windows 主机）
python -X utf8 harness/orchestrate.py red three-pl-app-pi app-vs-pi app-read-under-lock seq two-app lock-timeout stale corrupt write-failure blocked protocol project timing
`@

## 7. 交付复核

**FACT** `SHA256.json` 覆盖 53 个交付文件（不含自身），按相对路径排序、64 位哈希；写入后双读一致（`double-read identical: True`）。
**FACT** 三个补丁的 apply 后像与 `files/` 逐字节一致（`checks/patches-verify.json`）。
**FACT** 工作 TEMP 已在交付验收后删除（自有唯一目录，删除后复读不存在；交付物/证据已固化在本目录，COMMON §18）。
**FACT** 共享仓状态：本 worker 未写 `F:\workspace\pi-mobile\pipocket`、未写旧 handoff 资产、未改根十文档；
本目录派发文件只读。仅新增 `docs/pi-1.5-handoff/deepseek-workers/DS1/`。

## 8. 复盘建议（交 leader，不自行改长期记忆）

1. **可复用教训**：多写者文件的「共同锁」必须先证明锁原语在目标语言/平台上可用（本轮纯 Dart 两个前提都不成立），
   否则会把「进程内队列」误当跨进程修复。建议把「先 SPIKE 锁原语再设计」写进同类任务提示词。
2. **测试契约与实现绑定**：`npm_degrade_test` 是按源码文本断言的契约测试；行为重构（写入方式改变）会误报。
   本轮按原意更新断言，但建议后续把此类契约改成可执行行为测试，减少实现细节耦合。
3. **证据字节绑定**：补丁与测试都必须在「最终候选字节」上重跑；DS5 合入后不要复用本 worker 的旧计数（已在 INTERFACE 写明）。
