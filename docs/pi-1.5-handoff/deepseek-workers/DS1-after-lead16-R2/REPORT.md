# DS1-after-lead16-R2：隔离入口的真实出口门与硬超时收尾

**一句话**：R1 的隔离入口未获接收（无失败退出、允许空/多用例、未证真实硬超时与自身后代收尾）。本轮只做这件事：把入口做成**真实出口门**——一个精确名称用例一个进程，按**自己启动的根进程身份 + 轮询到的后代**限制操作，taskkill 结果与等待结果逐条检查，缺终态/失败/超时/清理失败各自非零，并用真进程把 8 种出口全部走一遍。同时按 leader 指出的封存缺陷重封：核验记录绑定**最终清单哈希**。

**FACT 事实｜本轮没有做**：没有改产品 `app/lib/**`；没有改任何测试断言或 120 秒门；没有应用两个候选预算补丁；没有跑 9 文件整套；没有设备命令；没有读凭证；没有改 R1 交付或共享文件；没有自批。

---

## 0. 结论摘要

| # | 结论 | 证据 |
|---|---|---|
| 1 | 入口 8 种真实出口全部实测且与预期一致：**0 / 1 / 2 / 3 / 4 / 6 / 124**（含一次 exit 1 的「用例内自杀」） | `checks/ENTRY-GATE-MATRIX.json`、`checks/ENTRY-SPEC.json` |
| 2 | 硬超时真跑：**HardTimeoutHit=true、exit 124**；根进程与自身名称后代全部终止，kill 列表逐条记录 taskkill 退出码；**+8 秒零写入**；无关哨兵进程存活且启动时间不变 | 同上 + `checks/PROCESS-EVIDENCE.json` |
| 3 | 「缺终态」有两条真实路径：Flutter 自身在用例内 `exit()` 时会**合成 error 终态**（→ exit 1）；只有**外部杀掉 runner** 才会截断 machine 流（→ exit 6，真实 Flutter 运行 + 真实外部 kill） | `checks/ops/gate-matrix.stdout.txt`、`checks/entry-runs/gate-external-kill.*` |
| 4 | 真实资产：安装触发用例**单独运行成功 81,573 ms**（原 120 秒门未动）；其后**新进程**受害者 173 ms 成功 | `checks/REAL-CASE-RUNS.json` |
| 5 | 入口窄补丁可 `git apply`（check 0），后像与应用结果**逐字节一致**（`4ec83623…`）；候选测试文件与冻结 ZIP **哈希一致**，两个预算补丁**未应用** | `checks/PATCH-ENTRY-VERIFY.json`、`checks/ORIGINAL-ASSERTIONS.json` |
| 6 | R1 `SEAL-FINAL` 记录的是**中间态**（422,606 B / `faa51a23…`），而 R1 实际清单是 423,679 B / `545c2ee8…` ⇒ 确实不能当最终凭证；R2 改为**核验记录绑定最终 `SHA256.json` 的 sha256** | `checks/R1-SEAL-ISSUE.json`、`checks/SEAL-VERIFY-FINAL.json` |
| 7 | 清理首次失败**抓到原始 stderr 与异常类型**（`PSInvalidOperationException` /「正在使用中」），第二次从根外删除成功；释放 1,713,942,528 B | `checks/cleanup-attempt1.json`、`checks/cleanup-attempt1.stderr.txt`、`checks/CLEANUP.json` |

---

## 1. 环境与身份（FACT）

| 项 | 值 |
|---|---|
| 入口 | `D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Run-DS1.cmd`（内部 Use-ProjectTemp.cmd） |
| TEMP 落点 | `D:\PiAndroidTemp\temp`，当前进程与 python/node/pwsh 子进程一致（`checks/ENV-VERIFY.json` PASS） |
| 任务根 | `D:\PiAndroidTemp\workspaces\DS1-after-lead16-R2-20261106-104754`（唯一，已清理） |
| 固定输入 | candidate-source.zip `7deca59b…9659` / 427,334,154 B / 622 成员；pi.tgz `0b38ddf1…b505`；npm.tgz `cb7359b4…2866`；engine_manifest `31dfc95e…52a2`（解析 16 / 1.5.0）；三者逐项匹配（`checks/INPUT-HASHES.json`） |
| 工具链 | Flutter 3.47.5 / Dart 3.13.4；Node `D:/Programs/nodejs/node.exe` |
| 双仓 HEAD | pi-mobile `69ec4837…81b9`（dirty 2276）；pipocket `7182ed94…62f`（dirty 53）；只读 |
| 模型/思考 | 标签 `magpie/auto/deepseek-v4.1-flash`；**思考档位不可见 → UNKNOWN** |

---

## 2. 入口合同（FACT，实测）

一个**精确名称**用例 = 一个进程。启动前拒绝空值；启动后按 machine 事件判定：

| 退出码 | 含义 | 实测用例 | 实测证据 |
|---|---|---|---|
| 0 | 恰好一个请求用例、通过、自身后代已验证消失 | 真实受害者单例（矩阵内 242 ms；真资产复跑 173 ms） | exit 0，`owned alive = 0` |
| 1 | 用例未通过（断言失败 / error / 用例内自杀） | `gate probe failing case`；`gate probe missing terminal state`（用例内 `exit(7)`） | exit 1（failure）；exit 1（error，框架合成终态） |
| 2 | 启动前拒绝（空名/缺 flutter/缺目录/非正超时） | 三名空格名称 | exit 2，且未启动 Flutter |
| 3 | 精确名称无匹配 | `gate probe does not exist` | exit 3 |
| 4 | 精确名称匹配到多个 | 两条同名用例 | exit 4（匹配 2 条，拒绝歧义） |
| 6 | 无终态（无 testDone 或 无 done 事件） | 外部杀掉 runner 的真实 Flutter 运行 | exit 6 |
| 7 | 收尾校验失败（同创建时间的自有进程仍活） | 本轮未触发（作为门保留） | 代码路径 + 20 s 宽限 |
| 124 | 硬超时 | 12 s 慢用例 + 3 s 硬超时 | exit 124 |

**FACT｜不接受「JSON 写 false 而总 exit 0」**：每个分支都先输出 summary 再用同一判定 `exit`；上表 8 个用例中失败分支分别是 1/2/3/4/6/124，无一为 0。

**FACT｜精确筛选**：入口用 `--name '^' + [regex]::Escape(名称) + '$'` 锚定，并在运行后断言「业务用例恰为 1 条且名称逐字符相等」；多匹配与错名称分别以 3/4/5 失败（错名称实测 3，多匹配实测 4）。

---

## 3. 进程身份、后代与收尾（FACT）

- **FACT｜根身份可核**：入口自己写 `<phase>-<stamp>.launcher.cmd`，再用 `cmd.exe /d /c <launcher>` 启动，因此根 = 本次创建的那个 cmd（记录 pid + **CreationDate**）。R1 直接 `Start-Process flutter.bat` 时返回的 pid 不是可用的根身份（实测根 pid 竟是外层 cmd），这是本轮修复的真实缺陷之一。
- **FACT｜后代按关系枚举**：每 500 ms 用 `Win32_Process` 的 `ParentProcessId` 从根做闭包扩展，记录每个 pid 的 `CreationDate`/名称/命令行；**不做系统级 dart/flutter_tester 差集**。
- **FACT｜PID 复用防护**：kill 前重查该 pid 的 `CreationDate`，与登记值不同则标记 `skipped-pid-reused` 并跳过。
- **FACT｜自身保护**：入口把「自己 + 祖先链」记为 protected（本次 9 个祖先 + 自己），kill 列表遇到即 `skipped-self-or-ancestor`，避免把自己打死而丢 summary。实测硬超时运行登记 **8 个自有进程**，kill 列表 **8 条**：**3 条 `taskkill exit 0`**（成功终止）、**1 条 `taskkill exit 128` + stderr「ERROR: The process \"8456\" not found.」**（已被 /T 连带结束，命令失败被如实记录而不是忽略）、**4 条 `already-gone`**。
- **FACT｜等待结果检查**：`taskkill` 用 Start-Process 捕获退出码与 stderr（stdout 为空时按空串处理——R1 直接在 `$null` 上 `.Trim()` 会抛错，本轮修复）。
- **FACT｜收尾校验**：运行后按 pid+creation 重查，最多宽限 20 s（实测 0.001 s），仍有同代自有进程则 exit 7；实测 8 个用例 `stillAliveAfterCleanup=[]`、`cleanupVerified=true`。
- **FACT｜无关进程不被牵连**：硬超时用例期间启动一个 `ping` 哨兵，运行后哨兵 `aliveAfter=true` 且 `sameStartTime=true`。

---

## 4. 「缺终态」的两条真实路径（FACT，分清）

1. **用例内 `exit(7)`**：flutter_tester 被杀，flutter 工具**合成** `testDone(result=error)` 与 `done(success=false)` ⇒ 终态存在，入口按「用例未通过」返回 **1**（不是 6）。
2. **外部杀掉 runner**：本轮由测试装置对入口创建的根进程的子 `dart.exe` 执行 `taskkill /T /F`（真实 Flutter 运行、真实外部 kill），machine 流在 `testStart` 后截断、无 `testDone`、无 `done` ⇒ 入口返回 **6**。

**INFERENCE**：因此「缺终态」不是靠放宽判定伪造的，而是**runner 被外部终止**的必然结果；把 1 和 6 分成两个码，才能区分「用例自己失败」与「框架没给出终态」。

---

## 5. 硬超时（FACT）

| 项 | 实测 |
|---|---|
| 用例 | `gate probe outlives hard timeout`（每 100 ms 写一行，共 12 s） |
| 硬超时 | 3 s |
| 入口退出 | **124**，`hardTimeoutHit=true` |
| kill 列表 | **8 条**：3 × exit 0、1 × exit 128（not found，如实记录）、4 × already-gone；无一条被静默跳过 |
| 收尾 | `stillAliveAfterCleanup=[]`，`cleanupVerified=true`，`cleanupWaitSeconds=0.0` |
| 之后写入 | 进度日志 `sha256|bytes` 在 **+8 s** 完全不变（`noWritesAfterKill=true`） |
| 哨兵 | 存活、启动时间不变 |

**边界**：这是**测试装置的受控进程**，不是产品性能或设备结论。

---

## 6. 真实资产两条用例（FACT，整套与单例分列）

| 运行 | 进程 | 结果 | 用例耗时 | 备注 |
|---|---|---|---|---|
| `first save prepares bundled runtime then takes the common lock` | 独立进程 1 | **success** | **81,573 ms** | 原 120 秒门**未动**；`cleanupVerified=true` |
| `first save fails closed if bundled runtime cannot be prepared` | 独立进程 2（在上一进程之后） | **success** | **173 ms** | 新进程无跨进程残留 |

- **FACT**：两条都在各自进程内通过；这**不是**「9 文件整套全绿」，本轮**没有**跑整套。
- **FACT**：leader 日志里 17/46 的 120 秒超时与 18/47 的受害者原样保留在旧证据中，未被本轮改写。
- **UNKNOWN**：240 秒候选预算能否让完整套件通过——仍未测（需执行者按补丁实跑）。

---

## 7. 窄测试工具补丁、后像、原断言（FACT）

| 项 | 值 |
|---|---|
| 补丁 | `patches/tests-tool-isolated-entry-exit-gate.patch`，sha256 `31eca52f…5833`，1 个 hunk |
| 基线 | R1 入口 `8cd24281…e3ac`（4,214 B，LF，无尾换行） |
| 后像 | R2 入口 `4ec83623…5884`；`patches/after/entry/Run-IsolatedHostCase.ps1` |
| 应用核对 | `git -c core.autocrlf=false apply --check` **exit 0**；apply 后文件哈希 == 后像（逐字节） |
| 补丁范围 | 出口门 + 自身进程身份/后代 + 自身保护 + launcher + run-info + 收尾宽限；**未改任何测试断言** |
| 原断言 | `ds1_r2_exception_host.dart` `2f215dc9…bdf5`、`leader_settings_closeout_test.dart` `62fec0d6…bfe`，与冻结 ZIP **逐字节一致**；两个预算补丁 `81a37891…` / `5aff889d…` **未应用** |
| 新增探针 | 4 个 `r2_gate_*_test.dart` 仅在自有工作树，**不属于候选源码** |

---

## 8. 重封：核验记录绑定最终清单（FACT）

**R1 的问题（FACT）**：`checks/SEAL-FINAL.json` 内的 `finalManifest` 记的是 123 文件 / **422,606 B** / `faa51a23…`，而 R1 实际清单是 123 文件 / **423,679 B** / `545c2ee8…` —— 记录描述的是**更早的一版**，且 R1 清单把 `SEAL-FINAL.json` 本身也列进去，重封即改变被引用的清单。因此它不能作为当前清单凭证。

**R2 的绑定规则（FACT，已实测）**：
1. `SHA256.json` 覆盖**除自身与 `checks/SEAL-VERIFY-FINAL.json` 外的全部文件**（排除项在清单里显式声明）。
2. `checks/SEAL-VERIFY-FINAL.json` 记录 `manifestSha256 = sha256(SHA256.json)`（**最终写入之后**计算）、files/bytes/aggregate、以及**两次独立重读**每一条成员的逐项结果。
3. 复核配方：`sha256(SHA256.json)` 必须等于记录的 `manifestSha256`；每条成员重算必须一致；列出集合必须等于磁盘集合减去两个声明排除项。

---

## 9. 清理（FACT + INFERENCE 分开）

| 尝试 | cwd | 结果 | 原始证据 |
|---|---|---|---|
| 1 | 任务根内部 | **失败**：`PSInvalidOperationException`「因为它正在使用中」 | `checks/cleanup-attempt1.stderr.txt`（原始堆栈）、`cleanup-attempt1.json` |
| 2 | `D:\PiAndroidTemp`（根外） | **成功**：目录消失，55,145 文件 / 1,619,235,274 B 被删 | `checks/cleanup-attempt2.json` |

- **FACT**：失败原因**有原始 stderr**，不需要也不允许再凭记忆断言；本轮**没有**重试第一次的做法、没有改名/改壳/拆分绕过。
- **INFERENCE｜空间差额**：D: 可用空间 +1,713,942,528 B，比逻辑大小多约 94.7 MB；**没有**分配/簇测量，只能推断为簇填充与目录项差异，不能当实测释放量。
- **FACT**：未触碰其他 worker 的 `workspaces` 目录（DS2/DS3/DS4 仍在）；共享 `D:\PiAndroidTemp\temp` 保留。
- **UNKNOWN（R1 遗留）**：R1 首次删除失败当时没有原始 stderr/审批回执，其真实原因**只能记 UNKNOWN**，本轮不推断为「占用」也不补造审批结果。

---

## 10. 残余 UNKNOWN 与建议（不自批）

| ID | UNKNOWN | 缺什么 | 谁补 |
|---|---|---|---|
| U1 | 240 s 候选预算能否让完整 9 文件套件通过 | 隔离副本 apply→编译→整套实跑 | 执行者（leader 接收补丁后） |
| U2 | Android 首次保存/reset 墙钟与包体 | 设备实测 | DS6 |
| U3 | 冷/热缓存是否解释 81.8–120.1 s 离散 | 缓存指标或受控冷热分组 | 下一轮 DS1 |
| U4 | 本机其他 flutter 项目是否会与入口的硬超时/进程枚举互相影响 | 并发场景实测 | 后续 |
| U5 | R1 首次删除失败的真实原因 | 当时的原始 stderr/审批回执（已不存在） | 无 |

**INFERENCE｜建议**：(1) 把本入口作为「需要安装状态」用例的**标准调度**交给 DS5，两个真实解包用例各自独立进程；(2) 若保留 240 s，请要求执行者同时附「超时即停 + 自身后代收尾」的实测（本入口已提供 exit 124 与 kill 证据格式）；(3) 「缺终态」的验收请区分 1 与 6，不要把框架合成终态当成缺终态。

---

## 11. 索引

- 入口：`entry/Run-IsolatedHostCase.ps1`（R2）；`entry/README.md`
- 出口矩阵：`checks/ENTRY-GATE-MATRIX.json`；合同：`checks/ENTRY-SPEC.json`；进程证据：`checks/PROCESS-EVIDENCE.json`
- 真实用例：`checks/REAL-CASE-RUNS.json`；原始 machine 流：`checks/entry-runs/`、`checks/real-runs/`
- 补丁：`patches/`（patch、after、after-before、PATCH-STATUS.json）；补丁核对：`checks/PATCH-ENTRY-VERIFY.json`
- 封存：`SHA256.json`、`checks/SEAL-VERIFY-FINAL.json`；R1 缺陷：`checks/R1-SEAL-ISSUE.json`
- 清理：`checks/cleanup-attempt1.*`、`checks/cleanup-attempt2.json`、`checks/CLEANUP.json`
- 命令：`OPERATIONS.jsonl`；计划与台账：`PLAN.md`、`LEDGER.tsv`