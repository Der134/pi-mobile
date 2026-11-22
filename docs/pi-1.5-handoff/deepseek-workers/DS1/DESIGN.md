# DS1 DESIGN — 共同 settings 文件的跨进程锁协作

> 结论先行：App、pi 1.5.0 自身、固定 pi-powerline-footer 三个写者改为**同一把**
> proper-lockfile mkdir 锁；App 用 EngineService 管理的 Node 辅助进程持有该锁完成
> 「读-改-写」，powerline 用 pi 资产自带的同一库加锁后重读再写。产品补丁不修改引擎本体、
> 不修改 pi.tgz，也不需要新增第三方依赖。

## 1. 事实来源（全部回源，非转引）

| # | 事实 | 来源 |
|---|---|---|
| F1 | pi 1.5.0 的 settings 写者使用 proper-lockfile：`lockfile.lockSync(path, { realpath: false })`，锁路径 = 默认 `<file>.lock` | `W3/candidate/app/assets/engine/pi.tgz` → `pi-apk/dist/core/settings-manager.js:117-179`（`FileSettingsStorage.withLock`，`acquireLockSyncWithRetry` 10×20ms） |
| F2 | pi 的全局 settings = `<agentDir>/settings.json`，项目 settings = `<cwd>/.pi/settings.json`；写回是 `writeFileSync`（非原子 rename），因此读者/写者必须同锁 | 同上 `settings-manager.js:117-125`、`:150-178`、`:449-473` |
| F3 | proper-lockfile 4.1.2 已在 pi 资产内（无需新增依赖），默认 `stale=10000`、`update=stale/2=5000`、mkdir 抢锁、EEXIST 后按 mtime 判陈旧、陈旧则 rmdir 重试 | `pi-apk/node_modules/proper-lockfile/lib/lockfile.js:11-97,205-266`、`package.json:60` |
| F4 | powerline 固定 0.22.0 原实现：读全局+项目（决定写哪个）→ 直接 `writeFileSync`，全程无锁；项目文件里存在 `powerline` 键时写项目文件 | `C4-R1/main-task/powerline-index.ts:618-642`（C4 RPC 修复后像，sha256 `006a9b6d…`） |
| F5 | App 侧三处真实 settings 写者：SettingsManager 全部配置保存（`ConfigStore.update`）、启动期 `_ensureShellPath`、启动期 `_injectNpmCommand`；后两处旧实现 `catch (_) {}` 后以 `{}` 覆写坏 JSON | `candidate-source.zip` → `app/lib/settings_manager.dart:34-41`、`app/lib/engine_service.dart:974-987,999-1027` |
| F6 | 真实红例：App 委托读 `placement=below` → 真实 powerline 落盘 `above` → App 提交旧快照 ⇒ 回到 `below`，`extensionUpdateLost=true`，退出 255 | `lead/direct-fixes/C4-review/race-result.json`、`race-command.json`；本轮复跑见 `checks/s2-red-result.json` |
| F7 | 纯 Dart 无法实现 proper-lockfile 兼容锁：`Directory.create()` 对**已存在目录静默成功**（不抛 EEXIST），且 `Directory` 没有 `setLastModified`（无法刷新/伪造锁目录 mtime） | 本轮实测输出见 `REPORT.md` §证据 E3（spike 探针，2026-11-05） |

## 2. 共同锁域（唯一协议）

- **锁对象**：被写的那个 settings 文件；锁目录 = `<settings.json>.lock`（proper-lockfile 默认命名），`realpath: false`（与 pi 逐字一致）。
- **互斥语义**：mkdir 原子创建锁目录；EEXIST 时读锁目录 mtime，超过 10s 判陈旧（rmdir 后重试），否则按退避重试。
- **读-改-写顺序**：先拿锁 → 锁内重新读原文 → 锁内修改 → 原子落盘（temp `wx` 创建 + rename）→ 释放锁。任何写者不得在锁外读快照后再落盘。
- **项目 vs 全局**：保持 powerline 原语义（项目文件已有 `powerline` 键则写项目，否则写全局）；App 与 pi 的全局写者共用全局文件的锁；powerline 写哪个文件就锁哪个文件。
- **失败行为**：锁获取超时（5s）、锁目录不可回收、目标文件读/写失败时**不落盘**、返回/抛出可见错误，不退回裸写。

## 3. App 侧实现

### 3.1 组件

- 新增纯 Dart 文件 `app/lib/settings_file_lock.dart`（无 Flutter 依赖）：
  - `settingsLockProgram`：在 Node 辅助进程内运行的 CommonJS 程序文本；
  - `runLockedSettingsTransaction(Process, change)`：驱动 stdout/stdin 协议、总超时（默认 30s）看门狗、错误聚合。
- `ConfigStore.update` 增加可选 `transaction` 钩子：注入时把「读-改-写」整体交给事务；`change` 返回 `null` 表示放弃写入，返回与原文相同则跳过落盘。
- `EngineService.settingsTransaction`（严格）与 `_startupSettingsTransaction`（启动期）：
  - 由 EngineService（唯一受控辅助进程入口）用 `_cliContext()` 解析 node/cli/env 后 `Process.start` 辅助进程；
  - 严格模式：辅助进程/锁失败时，**仅当此刻不可能存在第二个写者**（无引擎代、无 stopping、无 orphans/spawns、无重启计时器、无一次性 CLI）才允许进程内写（安装前保存）；否则抛错；
  - 启动期模式：`_ensureShellPath`/`_injectNpmCommand` 在 start() 前置阶段运行，start() 已保证旧代清理完成、新代未 spawn ⇒ 允许同样条件下的进程内退路（兼容测试桩/资产损坏场景），但取消/停止进行中一律不裸写。
- `SettingsManager._updateSettings` 传入 `_svc.settingsTransaction`：全部设置页/模型/工具/凭证路由等 settings 写入自动进入共同锁。
- `_cliContext` 两处 `EngineSetup.supportDir()/piCli()` 改为 `startupIo.*`（默认实现等价），使辅助进程路径可注入测试，不新增生产行为。

### 3.2 辅助进程协议（stdout/stdin 逐行 JSON）

| 阶段 | 方向 | 帧 | 语义 |
|---|---|---|---|
| 1 | helper→App | `{"text": 原文 或 null}` | 已持锁，已读文件；`null` = 文件不存在 |
| 2 | helper→App | `{"invalidUtf8": true}` | 原文不是合法 UTF-8；helper 退出 3，App 走 `ConfigStore.rejectCorrupt`（备份+拒绝） |
| 3 | App→helper | `{"next": 新全文 或 null}` | `null` = 放弃写入；字符串必须是 JSON object |
| 4 | helper→App | `{"committed": true}` | 已原子落盘（或按 `next===原文`/null 跳过落盘） |

退出码：0 = 已提交/放弃；2 = 锁/读/写/校验失败；3 = 协议截断或畸形、坏 UTF-8。
锁释放：helper 的 `finally` 在任何路径 `release()`；App 崩溃时 stdin EOF 同样释放；总超时看门狗会 kill helper
（POSIX SIGTERM 触发 proper-lockfile 退出清理；Windows kill 不跑 JS 清理 ⇒ 锁目录最多滞留 10s 后被陈旧回收，见 §6）。

### 3.3 为什么不是纯 Dart 锁（F7）

按提示词要求实测了「纯 Dart 实现 proper-lockfile 兼容锁」的最小方案，两个硬前提都不成立：
1. `Directory.create()` 在目录已存在时**不抛 EEXIST**（实测 `create#2 ok`），拿不到 mkdir 的原子判定；
2. Dart 的 `Directory` 无 `setLastModified`（编译期即报 `The method 'setLastModified' isn't defined for the type 'Directory'`），
   无法像 proper-lockfile 那样刷新锁目录 mtime 或探针精度。
因此若硬做纯 Dart 锁，只能静默失效或发明与 pi 不互通的假锁 —— 均违反「不另造互不识别的锁」。
Node 辅助进程直接复用 pi 资产自带的 proper-lockfile 4.1.2，互斥语义按构造与 pi 相同，并已用真实
proper-lockfile 做双向竞争实测（§7）。

## 4. powerline 侧实现（固定 index.ts 的 writer 函数）

- 依赖解析：`createRequire(process.argv[1])("proper-lockfile")` —— 引擎以 `node <pi-cli> …` 启动，
  `process.argv[1]` 即 pi 入口脚本，向上可解析到 `pi-apk/node_modules/proper-lockfile`（真实引擎/桌面 TUI 同一布局）。
- 原有「全局/既有项目选择」语义保留：先只读探测两份文件（坏 JSON 拒绝时点不变），确定写哪个文件；
- 然后 `lockSync(path, { realpath: false, stale: 10000 })`，EEXIST 时按 pi 的做法手写 20ms 退避重试（上限 5s；
  **proper-lockfile 的同步 API 不接受 retries，会抛 ESYNC，已由真实引擎日志证实**）；
- 持锁后**重新读**目标文件再 `powerline = update(...)`，temp `wx` + rename 原子落盘，finally 释放。
- 缺协作环境（require 失败）：PiPocket 移动端（引擎 env 带 `PIPOCKET_NODE_BIN`）**拒绝裸写**并返回 false；
  桌面端保持原有无锁直写（不扩大桌面行为变更）。
- 锁失败/写失败：`console.debug` + 返回 false，命令处理向用户暴露失败，不静默成功。

## 5. pi 1.5.0 侧

不改。它已经在 `FileSettingsStorage.withLock` 里用同一把锁（F1/F2）。我们的工作是让 App 与 powerline
加入这个既有互斥域，而不是新造协议。因此 **DS1 不改 pi.tgz / 不改引擎资产版本**。

## 6. 失败行为矩阵（全部有可复跑用例）

| 场景 | 期望行为 | 证据 |
|---|---|---|
| 锁被占 9s（超过 helper 5s 重试预算） | App 写入失败、文件不变、锁仍在、后续重试成功 | harness `s8-lock-timeout-and-recovery` |
| 持锁进程被 SIGKILL 留下陈旧锁 | 立即尝试（5s 内）被拒绝；10s 陈旧阈值后回收并成功 | harness `s8-stale-lock-recovery` |
| helper 启动即退出 / 输出非 JSON / 只发 text 帧 / 崩溃 / 挂起 | 抛 `SettingsLockException`，文件不变、锁目录不残留（挂起由看门狗 kill） | logic `settings_lock_protocol_test` + harness `s7-protocol-failures` |
| 目标路径写入失败（settings.json 是目录） | 拒绝、不落盘、锁释放、无 temp 残留 | harness `s8-write-failure` |
| 坏 JSON / 坏 UTF-8 / 根非 object | 拒绝（ConfigCorruptException）、原字节不变、备份生成；修好后可写 | harness `s8-corrupt-inputs`、host test |
| 引擎运行时 helper 不可用 | **绝不**落回裸写，抛错且文件不变 | host test `running engine never silently bare-writes…` |
| 引擎安装前保存（无引擎资产） | 允许进程内写（此时不可能存在第二写者），入口保持可用 | host test `pre-install config save…`、既有 `settings_manager_host` |
| 引擎启动期两处写入 | 走同一把锁（外部持锁 700ms 时启动等待并合并）；资产损坏时按 idle 退路 | host test `startup writes use the common lock…` |
| 启动期坏 JSON | 启动失败、原字节保留、备份存在；修复后可启动 | host test `bad settings JSON is rejected during startup…` |
| 用户自定义 shell/npmCommand | 原字节不改写 | host test `custom shell/npm values are preserved byte-for-byte` |

## 7. 真实跨进程证据（不是进程内单测）

- 红例复跑（基线 App + 真实 pi 1.5.0 + 真实固定 powerline RPC 后像）：`s2-baseline-lost-update` → 丢更新重现。
- 三写者同锁（真实 powerline 引擎 + 真实 pi `FileSettingsStorage` + App 事务）：holder 持锁期间
  三方都写不进（文件不变、无 temp），释放后依次落盘，`powerline.placement=above`、`piProbe`、`defaultProvider`
  与用户键全部保留 —— `s7-three-writers-merge`。
- App↔真实 pi 两种先后（pi 先持锁 1.5s；App 先持锁 60ms）：均合并保留 —— `s7-app-vs-real-pi`。
- 两个 App 写入并发（holder 持锁期间排队）：两个独立键都保留 —— `s7-two-app-writers`。
- App 在外部持锁 + 真实 powerline 写之后才读到内容（读在锁内）：`s7-app-read-under-lock`。
- 受控顺序标记（holder-locked/released、powerline-write-start/written、pi-holding、App holding 的时间戳）
  随用例保存在 `checks/harness-flags/`。

## 8. 持锁窗口与预算（风险量化）

- helper 持锁窗口 = 锁内「读文件 → 回调修改 → 临时文件+rename」。本轮 Windows 实测单次 App 保存的
  helper 端到端耗时 179–334ms（含 Node 进程冷启动，5 次样本：179/334/262/179/256ms），真正持锁窗口远小于此。
- pi 的 `acquireLockSyncWithRetry` 只有 10×20ms=200ms 预算（F1）。因此 App 单次持锁时间必须显著小于 200ms；
  本轮用例中 pi 与 App 并发（`s7-app-vs-real-pi`）均能成功合并，说明常见窗口在预算内。
- **UNKNOWN**：Android 真机上的 Node 冷启动与持锁窗口未实测（设备归 DS6）。建议 DS6 在最终候选上补
  「设置页连续保存 + 同时触发 pi 侧设置写入」的冒烟与日志，确认无 ELOCKED 报错。若发现偏长，可把 App 的
  20ms 退避重试预算调大（只影响等待其它写者，不影响 pi 侧自己的 200ms 预算）。

## 9. 明确边界

- 只覆盖 `settings.json` 的跨进程协调。`auth.json`（pi 也加锁写）、`models.json`、`mcp.json`、`engine_args.json`
  本轮不改，维持既有进程内队列行为；列为 OPEN-ITEMS 建议后续单独任务。
- 不新增第三方运行库；proper-lockfile 来自 pi 资产（版本与 pi 自身一致）。
- 不改项目级 `.pi/settings.json` 的只读语义（App 不写项目级；powerline 原有项目选择逻辑保留）。
