# DS1-after-lead16：首次安装时限与共同锁续做

**FACT 事实｜结论**：原 host 的 4 个红例**不是** 4 个锁缺陷。17 与 46 是两条真实解包 21,951 文件 / 356 MB 的用例撞上**用例自己声明的** 120 秒门；18 与 47 是它们超时后同一 isolate 里仍在跑的真实安装造成的后续受害者。本轮没有改任何 timeout、没有删断言、没有缩资产，原始 120 秒红例按原样留在证据里。

**FACT 事实｜边界**：本轮只做 Windows 宿主实验，**不是** Android/真机通过。Android 首次保存与资源预算归 DS6，Windows 慢不得当作 Android 结论。没有模型请求、没有 OAuth/计费、没有读用户 auth.json、没有设备命令、没有写共享仓库。

## 1. 共同输入核验（FACT）

| 项 | 期望 | 实际 | 判定 |
|---|---|---|---|
| candidate-source.zip SHA256 | 7deca59b…9659 | 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659 | 一致 |
| 字节数 | 427,334,154 | 427,334,154 | 一致 |
| 成员数 / 解出文件 | 622 | 622 / 622 | 一致 |
| ZIP 完整性 testzip() | None | None | 通过 |
| 绝对/越界/链接成员 | 0 | 0 | 通过 |
| 解出字节 | — | 546,271,380 | 记录 |

**FACT**：源码内 pi.tgz `0b38ddf1…b3c505`（15,063,211 B）、npm.tgz `cb7359b4…052866`（51,181,628 B）、engine_manifest.json `31dfc95e…9752a2`，内容 `{"assetVersion": 16, "piVersion": "1.5.0"}`，三项逐项一致。

上游印证：[DS1-R2 报告](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS1/REPORT.md)、[FINAL16 报告](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/REPORT.md)。

**FACT 事实｜自有夹具**：从冻结资产在自己的 TEMP 重建，pristine pi 文件数 6,422，与 leader FINAL16 的 DS1-PREP 输出同值。

## 2. 原 34 项逐项复原（FACT）

按 leader 的 `host.stdout.jsonl` 一台一项重算，不汇总：**30 / 2 / 2**（共 34 个可见用例），runner exit 1，墙钟 467.545 秒。逐项表见 `checks/HOST-34-CASES.json`（success / failure / error 顺序）。

四个红例（**原测试名原样**）：

| 测试号 | 文件 | 用例 | 该用例自己声明的门 | 结果 | 实测耗时 | 错误 |
|---|---|---|---|---|---|---|
| 17 | ds1_r2_exception_host.dart | fresh case fresh keeps the common settings lock contract | 120s (loop-declared for all 6 cases) | error | 120,018 ms | TimeoutException after 0:02:00.000000: Test timed out after 2 minutes. |
| 18 | ds1_r2_exception_host.dart | fresh case fresh-bad-manifest keeps the common settings lock contract | 120s (loop-declared for all 6 cases) | failure | 272 ms | Expected: 'EngineAssetsNotInstalledException' |
| 46 | leader_settings_closeout_test.dart | first save prepares bundled runtime then takes the common lock | 120s | error | 120,008 ms | TimeoutException after 0:02:00.000000: Test timed out after 2 minutes. |
| 47 | leader_settings_closeout_test.dart | first save fails closed if bundled runtime cannot be prepared | default(30s) | failure | 292 ms | Expected: throws <Instance of 'StateError'> |

**FACT｜时序读法**（单进程、--concurrency=1、逐用例串行）：

| 相对时刻 | 事件 |
|---|---|
| +66,267 ms | 17 开始（同文件前 4 个 held 用例已过） |
| +120,018 ms | 17 触到 120 秒门 → error TimeoutException |
| +120,019 ms | 18 **紧接着在同一个 isolate 里开始** |
| +120,291 ms | 18 断言 EngineAssetsNotInstalledException，实际 StateError → failure |
| +324,515 ms | 46 开始（同文件前 3 个用例已过） |
| +444,523 ms | 46 触到 120 秒门 → error |
| +444,525 ms | 47 **紧接着在同一个 isolate 里开始** |
| +444,817 ms | 47 得到 RpcException「引擎资产安装正在进行」→ failure |

**INFERENCE 推断**：18 的 StateError 与 47 的「安装正在进行」都是 17/46 那次仍在跑的真实安装留下的 in-process guard，不是独立锁缺陷。推翻条件：在**新进程**里单独跑 18/47 若同样失败，则存在独立缺陷；本轮实测两者均通过（§3、§7）。

## 3. 单独复现：新进程 + 新目录（FACT）

每个 case 独立进程、独立目录，**原 120 秒门不动**；外部观察者每 250 ms 采进程 CPU、每 2 s 采文件数/字节，并记录 staging 与锁阶段。

- **FACT｜46 单例**：`first save prepares bundled runtime then takes the common lock`，耗时 120,182 ms，结果 error，错误「TimeoutException after 0:02:00.000000: Test timed out after 2 minutes.」。
- **FACT｜17 单例**：`fresh case fresh keeps the common settings lock contract`，耗时 118,249 ms，结果 **success**——同一台机器、同一个门，这次通过了。这就是判据：120 秒门落在缓存冷热噪声带里，不是稳定产品信号。

### 3.1 不开门的真实耗时（测量探针，非产品改动）

| 指标 | 实测 |
|---|---|
| 整次真实首次保存（含 helper 取锁 + 提交） | 90,087 ms |
| 提交后 settings | `{"sentinel":42,"appProbe":1}` |
| assetsStatus().installed | True |
| 遗留锁目录 | False |
| 递归初始化 home（写出 models-store） | False |
| support 文件数 / 字节 | 21,975 / 356,383,869 |

**FACT｜阶段时间线（ms，从 transaction 开始）**：node_libs 211、staging 建目录 571、pi 解包完成 28231、npm 解包完成 89020、dest 换名+marker 提交 89674、调用返回 90082。

**FACT｜成本归因**（同一份解码/写盘代码，只改 flush 与文件数）：

| 项 | 实测 |
|---|---|
| 解码 pi（6,422 文件） | 129 ms |
| 解码 npm（15,529 文件） | 404 ms |
| pi 全量写盘 flush=true（6,422 文件） | 25,237 ms |
| npm 前 1,500 文件 flush=true | 5383 ms（3.589 ms/文件） |
| npm 前 1,500 文件 flush=false | 1440 ms（0.960 ms/文件） |
| 外推 npm 全树 flush=true | ≈55,728 ms |
| 外推 npm 全树 flush=false | ≈14,908 ms |

**INFERENCE 推断**：解码只占 0.5% 左右，**staged 期间逐文件 fsync 才是主成本**（约 2.6 ms/文件，约等于整次解包的一半）。推翻条件：关掉 fsync 后墙钟若基本不变，则本归因错误。

## 4. 回源产品路径（FACT）

| 结论 | 依据 |
|---|---|
| 首保存没有裸写退路 | 全树 grep `_preInstallSettingsWrite` 0 命中；settings_manager.dart 无直接 writeAsString |
| 仅「从未安装」才走「准备运行时再重试」 | engine_service.dart:1587-1590 |
| 准备运行时只解包，不建 home、不启引擎 | engine_setup.dart:275 prepareSettingsRuntime → _extractRuntimeAssets |
| 准备失败即失败、原字节不动 | _extractRuntimeAssets 先 recoverBundle 再读 manifest，坏 manifest 直接 StateError |
| marker/journal 提交点各自保留 flush | engine_asset_transaction.dart（本轮未改） |
| 安装期间拒绝并发 | _installing 布尔，installBundle / recoverBundle / forceResetEntries 三处守卫 |

**FACT｜真实持锁证据**：held 四例在真实旧 pi 持锁时 bytesUnchangedDuringLock=true、unlockedWriteObserved=false、lockReleasedAfterHolder=true；本轮整套复跑仍绿（§7）。

## 5. 安装 guard 生命周期与中断残留（FACT）

| 场景 | 结果 |
|---|---|
| A：真实首次保存在跑（故意不 await） | 3000 ms 时 observer 已看到 staging；A 最终 PathAccessException |
| B：A 还在装时，同 isolate 再开一个 fresh 保存 | RpcException（199 ms），settings 仍 `{"sentinel":42}`，遗留锁 False |
| C：**等 A 的真实 Future 结束后**再开第三个 fresh 保存 | 错误 None（92957 ms），settings `{"sentinel":42,"appProbe_C":1}` |

**FACT**：guard 按真实 Future 结束释放；只有「上一次安装还没结束」才会被拒。**INFERENCE**：这就是 18/47 的成因，不需要新产品修复。

**FACT｜A 的自我披露**：A 以 `PathAccessException` 结束，是我的观察者在安装期递归遍历 staging 持有目录句柄，导致 Windows 的 staging→dest 换名报 ACCESS_DENIED；产品按设计回滚，settings 原字节未动。已作**测量噪声**记录，且后续观察者不再在安装期递归遍历。

**FACT｜真实被杀进程留下的中断现场**（Kill 掉正在解包的进程后，用**新进程**重试）：

| 项 | 实测 |
|---|---|
| 现场 | staging 目录在、marker 无、journal 无 |
| 重试结果 | `RpcException`（11 ms） |
| 错误尾部 | 「…ate: 资产标记缺失或旧资产归属不明，状态 UNKNOWN；可回退旧资产或重置引擎资产」 |
| settings 字节不变 | True |
| 仍被判为有运行资产（故不可能退化成裸写） | True |
| 遗留锁 | False |

| 走引擎页「重置引擎资产」后的恢复 | 实测 |
|---|---|
| reset 耗时 | 93,349 ms，错误 无 |
| 保留的隔离目录数 | 0（staging 被移入 asset-quarantine-*） |
| 重置后首次保存 | 无错误 / 76 ms |
| 重置后 settings | `{"sentinel":42,"appProbe_afterReset":1}` |

**FACT**：中断残留是**可见失败 + 可恢复**，不是静默丢字节。**UNKNOWN**：Android 上该 reset 的墙钟是否同样接近 93 秒——缺 DS6 设备证据。

## 6. 产品候选补丁（RFC，未应用）

**FACT**：`patches/product-rfc-staged-extract-flush.patch`（`7b151df2fab8` → `bd5f5bb36d1f`，补丁 `c5cf266dfaa8`），已 `git -c core.autocrlf=false apply --check` 通过，但**没有应用到候选源码**，因此候选字节未变。

**INFERENCE**：它关掉 staged 期间的逐文件 fsync（提交点仍 flush），按 §3.1 归因可省约一半墙钟；代价是崩溃时 staged 内容可能不落盘——而 staged 目录提交前本不可见、失败即丢弃，所以影响面限于「重做一次解包」。**这个取舍必须由 leader 决定，worker 不自批。**

**INFERENCE｜更根本的浪费**：为拿到 proper-lockfile 而解包 21,951 个文件 / 356 MB。若 helper 的依赖闭包单独发一份（或独立小 helper），首次保存可降到秒级——属 DS5/leader 范围。

## 7. 最终字节复跑（FACT）

**FACT｜34 项逐项归并**（leader 原判 + 我的一体化整套 + 我的一文件一进程 + 单用例独跑）：

| 归类 | 数量 | 用例 |
|---|---|---|
| 真实超出预算 | 2 | fresh case fresh keeps the common settings lock contract；first save prepares bundled runtime then takes the common lock |
| 被上一未完成安装污染 | 2 | fresh case fresh-bad-manifest keeps the common settings lock contract；first save fails closed if bundled runtime cannot be prepared |
| 复跑仍绿 | 30 | R1: startup never bare-writes while a real pi writer holds the lock；R2: startup lock wait is bounded and never bare-writes；R2: helper exits within its own lock budget without parent closing stdin；settings entry: lock budget fails before holder release and recovers；pre-install save prepares runtime boundary then uses the actual helper；idle helper dependency failure must not fall back to bare write；held case version-mismatch keeps the common settings lock contract；held case bad-manifest keeps the common settings lock contract；held case missing-marker keeps the common settings lock contract；held case incomplete-bundle keeps the common settings lock contract；auth sync creates missing file only after acquiring its own lock；auth async creates missing file only after acquiring its own lock；auth save shares the actual FileAuthStorageBackend lock；auth delete shares the actual FileAuthStorageBackend lock；auth async-stale shares the actual FileAuthStorageBackend lock；actual pi first creation locks before reading and applying change；version-mismatched existing bundle cannot justify unlocked settings write；reset quarantine is existing runtime, never first installation；legacy factory migration joins the actual pi settings lock；initial settings and preservation use the same actual helper；startup writes use the common lock and preserve unrelated keys；custom shell/npm values are preserved byte-for-byte；bad settings JSON is rejected during startup and bytes kept；pre-install config save works when the installed bundle is absent；idle helper dependency failure must not fall back to bare write；running engine lock failure keeps bytes and reports before holder release；running engine write waits for the real cross-process lock；helper protocol success/truncation/timeout through runLockedSettingsTransaction；actual SettingsManager plain write and refusal paths；actual SettingsManager BOM write and refusal paths |

**FACT｜决定性对照**：把两个受害用例各自**单独**放进新进程（同文件、只选这一条）：

- `ds1_r2_exception_host.dart / fresh case fresh-bad-manifest keeps the common settings lock contract` → **success**（211 ms）
- `leader_settings_closeout_test.dart / first save fails closed if bundled runtime cannot be prepared` → **success**（31 ms）

**FACT｜一文件一进程复跑**（新进程、逐文件）仍然是 46 撞门、47 紧随其后失败；说明污染发生在**同一文件内的相邻用例**，不是跨文件。

**FACT｜一体化整套复跑（attempt 1，9 文件同进程）**：可见 34 个用例，success 29 / failure 2 / error 3。其中 23/24/35 的失败是**我的环境缺口**（我的 suite 根少建了 engine-module/pi-apk，两个测试文件从该路径 import 模块），补上该目录后一文件一进程复跑全部转绿——不是候选回归。

- `leader_auth_first_create_test.dart` / `auth sync creates missing file only after acquiring its own lock`：error（19,136 ms）PathNotFoundException: Cannot open file, path = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-2
- `leader_auth_first_create_test.dart` / `auth async creates missing file only after acquiring its own lock`：error（15,173 ms）PathNotFoundException: Cannot open file, path = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-2
- `leader_engine_first_create_test.dart` / `actual pi first creation locks before reading and applying change`：failure（9,072 ms）Expected: <true>
- `leader_settings_closeout_test.dart` / `first save prepares bundled runtime then takes the common lock`：error（120,007 ms）TimeoutException after 0:02:00.000000: Test timed out after 2 minutes.
- `leader_settings_closeout_test.dart` / `first save fails closed if bundled runtime cannot be prepared`：failure（317 ms）Expected: throws <Instance of 'StateError'>

**FACT｜静态分析（最终候选字节，未打我的任何补丁）**：`dart analyze` exit 0，29.1 秒，最后一行输出「No issues found!」。

**FACT｜诚实披露**：第二次一体化整套（suite2）跑到第 30 条时机器流停住、并留下未被回收的 flutter_tester，我主动中止该轮（见 `checks/ABORTED-RUN-attempt2.json`）。该轮已产出：17 再次 120 秒 error、18 紧随 failure、23/24 补齐目录后 success、28/29 success。中止后改用一文件一进程与单用例独跑补齐，结论不变。

**FACT｜MCP 交错（最终 helper 字节）**：2/2 通过，allPass=True；helper 程序 SHA256 `429bdceb5f399aaa`，MCP 模块 SHA256 `bf6ad2622adb451c`。leader 的 MCP-LOCK-exact-green.json 用的是 DS1-R2 期 helper（3fddfdc3…），本轮改用**最终候选** helper（含 auth 30 秒 stale），哈希不同是预期的。

**FACT｜四个实际 CLI 合同（冻结 bundle，CLI SHA256 `e79626f2dd6f94aa`）**：allPass=True。
- actual CLI install route chooses wrapped command after final separator → 通过
- actual CLI first settings creation overlaps actual App helper before pi lock acquisition → 通过
- actual CLI MCP writer respects actual App held lock and succeeds after release → 通过
- actual CLI RPC auth first creation respects actual App held absent-file lock; get_state/get_commands remain JSONL → 通过

**FACT｜auth 30 秒与 settings/MCP 10 秒的区别保留**：settings_file_lock.dart:47 LOCK_STALE_MS = basename === 'auth.json' ? 30000 : 10000，本轮未改；leader_auth_lock_test.dart 的 async-stale（14 秒持有、11.2 秒后再进）本轮仍绿。

## 8. 结论与未关闭项

**FACT**：
1. 17/46 是**真实成本超预算**，不是挂死、不是错误等待：真实解包 21,951 文件 / 356 MB，实测 81.8–118.2 秒（热缓存，可过门）与 >120 秒（冷）两档。
2. **异步在门后继续**成立：观察者在 120 秒时看到 staging 仍在写；probe2 的 B/C 证明 guard 活到真实 Future 结束。
3. **18/47 是被污染的后续 case**，不是独立缺陷。
4. 共同锁与首保存语义全部保持绿；中断残留可见失败且可经引擎页重置恢复；原始异常分类未被改写。

**UNKNOWN（缺证据 / 需他人补证）**：

- Android 上首次保存与 reset 的墙钟和包体（DS6）：缺设备实测，Windows 的 90 秒不能外推。
- 冷缓存最坏墙钟的稳定上界：只采到热/冷两点，缺多轮统计。
- leader 是否接受 RFC 1（产品 flush 取舍）与 RFC 2/3（仅两条解包用例的预算）：本轮不自行批准。

## 9. 复跑指引

每个操作的完整 argv / cwd / 开始时间 / 退出码 / 原始日志路径见 OPERATIONS.jsonl。

整套 34 例：pwsh -File run-host-suite.py <TEMP> <suiteName> <evidenceDir>

单例（原 120 秒门不动）：设置 DS1R2_ROOT / DS1R2_NODE 后运行
flutter test --no-pub --machine --concurrency=1 test/host/ds1_r2_exception_host.dart --plain-name "fresh case fresh keeps the common settings lock contract"

---

生成时间（Asia/Singapore）：2026-11-06T03:40:02.976356+08:00
