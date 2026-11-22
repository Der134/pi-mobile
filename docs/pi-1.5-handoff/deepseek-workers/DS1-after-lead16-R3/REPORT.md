# DS1-after-lead16-R3：所有权同代证明、观测失败硬拒绝、Job Object 生命周期

**一句话**：R2 入口未获准作 DS5 标准调度，原因是三处**具体**缺陷：父 PID 复用会误纳无关子进程、进程查询失败会被当成空表、短命中间父退出后的后代无法证明受控；外加根进程非零退出仍报 0。本轮把这三处改成**可证明**的行为（父代当前 CreationDate 同代校验、观测失败独立非零、Windows Job Object + 启动握手），并用真进程逐条验证。**未改产品、未改测试断言、未跑整套、未自批。**

**FACT｜本轮边界**：产品 `app/lib/**` 未改（无产品补丁）；测试断言与 120 秒门未改；两个 240 秒预算补丁未应用；9 文件整套未跑；无设备命令；R2 交付与共享文件只读。

---

## 0. 结论摘要

| # | 结论 | 证据 |
|---|---|---|
| 1 | 本包两个检查脚本**原样复现** leader 结论：R2 存在「旧父 PID 复用后误纳无关子进程」与「根 exit 99 仍 Emit 0」 | `checks/REPRODUCTION-PACKAGE-R3.json`、`scripts/package-repro/` |
| 2 | R3 修好父代同代校验：旧父复用 → 子**不纳入、不 kill**；同代子正常纳入；父不可见 → 记 unproven；子早于父 → 拒绝 | `checks/OWNERSHIP-R3.json` |
| 3 | 观测失败与空表分开：查询失败 → **exit 8**，绝不 cleanupVerified=true；根 CreationDate 缺失 → **exit 8** 且不启动后续判定 | `checks/GATE-MATRIX-R3.json` |
| 4 | Job Object（in-box kernel32）+ 启动握手：根在**派生 runner 之前**入 job，短命中间父退出后叶子仍在 job 内 | 同下 |
| 5 | 短命中间父真实场景：**exit 124**、job 已终止、`activeAfterTerminate=0`、叶子 pid 死亡、+8 s 零写入（被观察文件本体与前后哈希已归档） | `checks/GATE-MATRIX-R3.json`、`checks/write-observation/` |
| 6 | 同一场景禁用 job（仅树杀）→ **exit 9 明确拒绝**，不宣称超时已处理 | 同上 |
| 7 | 根进程真实非零：带合法 machine 事件的 stub 根 exit 99 → **exit 6**；exit 0 → **exit 0** | 同上 |
| 8 | 真实资产：安装用例单独 **92,642 ms success**（原 120 秒门未动）；其后新进程受害者 **218 ms success** | `checks/REAL-CASE-RUNS-R3.json` |
| 9 | 窄补丁 `git apply --check` 0，后像逐字节一致；候选测试文件与冻结 ZIP 哈希一致 | `checks/PATCH-ENTRY-VERIFY-R3.json`、`checks/ORIGINAL-ASSERTIONS-R3.json` |
| 10 | 清理首次失败有**原始 stderr**；卷空间差额**不归因**（其他 worker 同时在写） | `checks/CLEANUP-R3.json` |

---

## 1. 环境与输入（FACT）

| 项 | 值 |
|---|---|
| 入口 | `D:\PiAndroidDispatch\pi-1.5-ds12-r2-review-20261106\Run-DS1.cmd`（内部 Use-ProjectTemp.cmd） |
| TEMP 落点 | `D:\PiAndroidTemp\temp`；当前进程与 python/node/pwsh 子进程一致（`checks/ENV-VERIFY.json` PASS） |
| 任务根 | `D:\PiAndroidTemp\workspaces\DS1-after-lead16-R3-20261106-113548`（唯一，已清理） |
| 固定输入 | candidate-source.zip `7deca59b…9659` / 427,334,154 B / 622 成员；pi.tgz `0b38ddf1…b505`；npm.tgz `cb7359b4…2866`；engine_manifest `31dfc95e…52a2`（16 / 1.5.0）全部匹配（`checks/INPUT-HASHES-R3.json`） |
| 工具链 | Flutter 3.47.5 / Dart 3.13.4；Node `D:/Programs/nodejs/node.exe` |
| 双仓 HEAD | pi-mobile `69ec4837…`；pipocket `7182ed94…`；只读 |
| 模型/思考 | `magpie/auto/deepseek-v4.1-flash`；**档位不可见 → UNKNOWN** |

---

## 2. 入口合同（R3，10 个出口）

| 码 | 含义 | 本轮实测 |
|---|---|---|
| 0 | 一个精确用例通过，job 内自有进程已验证为空 | 真实受害者；stub 根 exit 0；残留泄漏被清理后 |
| 1 | 用例未通过 | 沿用 R2 证据（本轮未重跑） |
| 2 | 启动前拒绝 | 沿用 R2 证据（空名） |
| 3 | 精确名无匹配 | 沿用 R2 证据 |
| 4 | 精确名多匹配 | 沿用 R2 证据 |
| 5 | 名称不符 | 代码路径（R2 八场景未覆盖，R3 仍未构造） |
| 6 | 无终态 / 框架失败 / **根退出缺失或非零** | 根 exit 99 真实进程 → **6** |
| 7 | 收尾校验失败 | 注入故障（明确标注 `injectedFault=cleanup_verification`）→ **7** |
| 8 | **进程观测或根身份失败** | 注入查询故障 → **8**（立即失败，不启动后续判定） |
| 9 | **受控范围拒绝**（无 job / 树杀模式超时 / unproven 后代） | 树杀模式超时 → **9** |
| 124 | 硬超时且 job 已终止并验证为空 | 短命中间父场景 → **124** |

**FACT**：`summary.exitCode` 与进程退出码一致；无「JSON 写 false 而总 0」。

---

## 3. 所有权：必须核**当前父代**同代（FACT）

**旧缺陷（复现）**：本包 `check-ownership.ps1` 对 R2 入口原样运行得到 `staleParentAdoptsUnrelatedChild=true`、`adoptedChildPassesKillCreationPredicate=true`、`shortLivedIntermediateLeafMissed=true`、`emptyViewReportedAlive=0` —— 与 leader 记录逐项一致。

**R3 判定规则（FACT）**：纳入子进程必须同时满足
1. 父 pid 在 owned 中；2. **当前进程表中该父 pid 的 CreationDate 等于登记代**；3. 子 CreationDate ≥ 父登记代；
否则记 `rejectedReusedParents`（`parent-generation-mismatch` / `child-older-than-parent`）或 `unprovenDescendants`（`parent-not-in-current-table`），**既不纳入 owned，也不进 kill 列表、也不计入存活判定**。

| 受控用例 | 期望 | 实测（`checks/OWNERSHIP-R3.json`） |
|---|---|---|
| A 旧父 PID 被无关父复用 | 不纳入 | `childAdopted=false`，rejected=`parent-generation-mismatch`，alive=[]，killList 不含 |
| B 同代真实子 | 纳入 | `adopted=true` |
| C 中间父已消失 | unproven | `unproven=[{pid:300, why:parent-not-in-current-table}]` |
| D 子早于父 | 拒绝 | rejected=`child-older-than-parent` |
| E 空视图 | 不能单独证明消失 | aliveReported=0，且入口用 `Get-ProcRowsOrFail` 的 ok 标志区分（见 §4） |

**UNKNOWN**：本机**自然发生**的 PID 复用未被构造（需要 pid 耗尽或长期运行）；A 是对 leader 反例形状的受控复现，不是自然事件。

---

## 4. 观测失败、身份缺失、消失必须分开（FACT）

- `Get-ProcRowsStrict` 用 `-ErrorAction Stop` 查询 CIM；`Get-ProcRowsOrFail` 返回 `{ok,rows,error}`，**失败时 ok=false 且 rows 为空**，调用方必须先看 ok。
- **FACT｜查询失败 → exit 8**：注入故障（`DS1_R2_FAULT=process_query`，明确标注为注入）实测 exit 8，reason「process observation failed immediately after launch」；**没有**把空表当成功，也**没有**留下活根（启动后立即失败并 taskkill 根）。
- **FACT｜根 CreationDate 缺失 → exit 8**：代码路径为「观测不到根创建时间 → identityFailure → taskkill 根 → exit 8」；本机未自然复现该状态（UNKNOWN），以受控状态与代码路径为证。
- **FACT｜空视图 vs 消失**：`Get-OwnedAliveStates` 本身无法区分（harness 用例 E 已写明）；入口的区分点在 `ok` 标志，不在函数返回值。
- **FACT｜异常路径也收尾**：启动失败、观测失败、身份失败三条路径都先终止自己刚启动的根再退出，不 throw 后遗留。

**UNKNOWN**：真实 CIM 查询失败（非注入）在本机未出现，其表现是否与注入一致只能由代码路径保证，不能声称已实测。

---

## 5. Job Object + 握手：短命中间父（FACT）

**机制**：入口先 `CreateJobObject` 并设 `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`；launcher `.cmd` 写 `ready` 后**等待 `go`**；入口在收到 ready 后 `AssignProcessToJobObject`，再写 go 让 runner 派生。因此 runner 及其**所有后代**（含中间父已退出的重孙）都在 job 内。硬超时用 `TerminateJobObject` 并 `QueryInformationJobObject(JobObjectBasicAccountingInformation)` 读 `ActiveProcesses`。

**FACT｜真实场景**（runner 立即派生一个中间 `cmd`，中间父随即退出，叶子在**新控制台**继续写日志；硬超时 4 s）：

| 项 | 实测 |
|---|---|
| 入口退出 | **124**（`hardTimeoutHit=true`） |
| job | created/assigned/handshake 均 true；`terminated=true`；`activeAfterTerminate=0` |
| 叶子 | pid 32256 **死亡**（`aliveAfter=false`） |
| 写入 | 叶子日志 `2367 B / sha256 9644BBDC…` 在退出时与 **+8 s** 完全相同；文件本体与两份哈希已归档 `checks/write-observation/` |
| 无关进程 | 无（未做系统级 dart 差集；仅 job + 同代后代） |

**FACT｜对照：禁用 job（`DS1_R2_DISABLE_JOB=1` + 显式 `DS1_R3_ALLOW_TREE_ONLY=1`）** → **exit 9 拒绝**，reason「hard timeout under tree-only scope: reparented or short-lived-parent descendants cannot be enumerated, so the timeout is NOT claimed as handled」。
- 该次叶子的日志同样停在 62 行后不再增长、进程也已消失——**这不能算控制力**：叶子与根共享/继承的控制台在根被杀时一起退出，属宿主行为；入口仍拒绝，因为树杀模式**没有枚举重孙的手段**，无证据即不得宣称。

**FACT｜残留清理**：stub 在根退出后留下一个子进程（`STUB_LEAK=1`）→ `activeAfterRun=1` → 入口 `TerminateJobObject` 清理 → `activeAfterLeftoverCleanup=0` → exit 0，不留残留。

**INFERENCE**：Job Object 是这里唯一能覆盖「父已死、孙仍活」的 in-box 机制；`KILL_ON_JOB_CLOSE` 还保证入口自身崩溃时整棵树随句柄关闭被终止（本机未专门注入入口崩溃，UNKNOWN）。

---

## 6. 真实资产（FACT，整套与单例分列）

| 运行 | 进程 | 结果 | 用例耗时 | 作用域 |
|---|---|---|---|---|
| `first save prepares bundled runtime then takes the common lock` | 独立进程 1 | success | **92,642 ms** | job-object，`cleanupVerified=true` |
| `first save fails closed if bundled runtime cannot be prepared` | 独立进程 2（其后） | success | **218 ms** | job-object，`cleanupVerified=true` |

- **FACT**：两条各自通过；原 120 秒门未动。**本轮没有跑 9 文件整套**，不得据此说整套全绿。
- **FACT**：leader 日志里 17/46 的 120 秒超时与 18/47 的受害者证据原样保留，未被改写。

---

## 7. 文案更正（按 leader 指正逐条）

见 `checks/CORRECTIONS-R3.json`：
1. **FACT**：R2 矩阵受害者那条用例的原 machine 流是 **3023−2956 = 67 ms**；R2 报告里的 242 ms 取自 summary 行而非 machine 差值。
2. **FACT**：**173 ms** 是另一轮真实资产受害者（r2-real-victim-after-normal），与矩阵受害者不是同一次运行，R2 把两者写在一句里。
3. **FACT**：R2 八场景中 `cleanupVerified=true` 只适用于**七个已启动**场景；空名拒绝从未启动，值为 **null**。
4. **FACT**：R2 八场景**没有**触发出口 5 与 7；「八场景」不等于出口全覆盖。R3 新增 8、9，5 仍只有代码路径。
5. **FACT**：R2 的 +8 s 观察只有 stdout 自述；R3 归档被观察文件本体 + 前后哈希 + 采样时刻（`checks/write-observation/`）。

---

## 8. 窄补丁、后像、原断言（FACT）

| 项 | 值 |
|---|---|
| 补丁 | `patches/tests-tool-isolated-entry-ownership-job.patch`，sha256 `20ad2043…c0a4`，5 个 hunk |
| 基线 | R2 入口 `4ec83623…5edf`（只读 R2 交付） |
| 后像 | R3 入口 `c31ef59c…5edf`；`patches/after/entry/Run-IsolatedHostCase.ps1` |
| 应用核对 | `git -c core.autocrlf=false apply --check` **exit 0**；apply 后哈希 == 后像 |
| 范围 | 所有权同代证明、观测失败硬拒绝、Job Object + 握手、树杀模式拒绝、根退出门；**未改任何测试断言** |
| 原断言 | `ds1_r2_exception_host.dart` `2f215dc9…bdf5`、`leader_settings_closeout_test.dart` `62fec0d6…bfe` 与冻结 ZIP 一致；预算补丁未应用 |
| 新增探针 | `probes/*`（stub-events / stub-short-parent / leaf）**不属于候选源码** |

---

## 9. 封存与清理（FACT）

- **封存**：`SHA256.json` 覆盖除自身与 `checks/SEAL-VERIFY-FINAL.json` 外的全部文件（排除项在清单里显式声明）；`checks/SEAL-VERIFY-FINAL.json` 记录**最终** `sha256(SHA256.json)` + 两次独立重读；写记录后复读仍有效。未制造中间封存。
- **清理**：首次失败**抓到原始 stderr**（`PSInvalidOperationException`「正在使用中」）；第二次从根外删除成功，55,138 文件 / 1,619,206,075 B，目录消失复读。
- **INFERENCE｜空间差额**：D: 卷可用空间增加 13,614,153,728 B，远大于逻辑大小；同时段 DS2/DS3/DS4 在写同一卷，**不能**归因于本次删除，只能记 UNKNOWN/推断。

---

## 10. 残余 UNKNOWN（含补证者）

| ID | UNKNOWN | 缺什么 | 谁补 |
|---|---|---|---|
| U1 | 自然发生的 PID 复用（非构造） | 长期运行/pid 耗尽的真实观测 | 后续轮 |
| U2 | 真实 CIM 查询失败（非注入）的表现 | 真实失败现场 | 后续轮 |
| U3 | 入口自身被强杀时 KILL_ON_JOB_CLOSE 是否如预期 | 注入入口崩溃实验 | 后续轮 |
| U4 | 240 s 预算能否让完整 9 文件套件通过 | 隔离副本实跑 | 执行者（leader 接收后） |
| U5 | Android 首次保存/reset 墙钟 | 设备实测 | DS6 |
| U6 | 出口 5 的真实路径 | 构造「匹配到但名称不同」的真实运行 | 后续轮 |

**INFERENCE｜建议**：(1) 把 R3 入口作为「需要安装状态」用例的调度候选，前提是接受「无 job 即拒绝」；(2) 不要用树杀模式跑安装用例；(3) 缺终态（6）与用例失败（1）请分开验收。

---

## 11. 索引

- 入口：`entry/Run-IsolatedHostCase.ps1`、`entry/README.md`
- 出口矩阵：`checks/GATE-MATRIX-R3.json`；合同：`checks/ENTRY-SPEC-R3.json`；进程证据：`checks/PROCESS-EVIDENCE-R3.json`
- 所有权：`checks/OWNERSHIP-R3.json`；包内复现：`checks/REPRODUCTION-PACKAGE-R3.json`
- 根退出：`checks/ROOT-EXIT-R3.json`
- 真资产：`checks/REAL-CASE-RUNS-R3.json`
- 写入观察：`checks/write-observation/`、`checks/leaf/`
- 补丁：`patches/`；断言：`checks/ORIGINAL-ASSERTIONS-R3.json`
- 更正：`checks/CORRECTIONS-R3.json`；清理：`checks/CLEANUP-R3.json`
- 命令：`OPERATIONS.jsonl`
