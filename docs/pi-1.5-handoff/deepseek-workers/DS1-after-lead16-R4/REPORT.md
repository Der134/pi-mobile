# DS1-after-lead16-R4：Job 启动/握手/终态硬门 + 真实进程故障门与 kill-on-close 实测

**一句话（INFERENCE）**：R3 审查列出的五类阻断已按"结果决定出口"的原则修好：Job 创建/限值/kill-on-close/Assign 全部改成**启动业务前**的硬门，握手不再 fail-open，连续/并发/旧 go 文件不能触发错误业务，所有错误路径有界收尾且只动自己启动的进程；宿主侧另发现并修复了 R3 的两个真实缺陷（kill-on-close 限值实际未设置、launcher 超时兜底语义）。**未改产品、未跑 9 文件整套、未碰设备、未自批**；是否接受由 leader 决定，接收前 DS5 不得把新入口当标准门。

**FACT 事实｜本轮结论边界**：产品源码 `app/lib/**`（74 个成员）与 `test/host/leader_settings_closeout_test.dart`、`ds1_r2_exception_host.dart` 均与封存 `candidate-source.zip` 成员逐字节一致（`checks/ORIGINAL-ASSERTIONS-R4.json`）。本轮唯一代码变更是宿主测试入口 `entry/Run-IsolatedHostCase.ps1`（工具/测试脚手架），无产品补丁。没有设备命令、没有真实模型/付费调用。

---

## 0. 结论摘要

| # | 结论（FACT 除非另注） | 证据 |
|---|---|---|
| 1 | R3 的出口判断缺陷**原样复现**：受控尾状态里 terminated=false/active=1 仍 124、普通残留 0、查询 null 仍 0；握手块在 handshake=false/assigned=false 时仍写 go | `checks/step1/JOB-GATES-CHECK-before.json`、`checks/step1/HANDSHAKE-CHECK-before.json` |
| 2 | leader 补丁在 R3 入口副本上 `apply --check`→`apply` 均 exit 0，后像 sha256=`bdddf1cb…d834`，与派发包候选逐字节一致；同判据 6 例旧红新绿 | `checks/step1/STEP1-GATES.json`；注意：这是**尾部状态块**受控检查，未执行真实 Job API/CIM/进程/杀进程 |
| 3 | R4 入口把 CreateJobObject、SetInformationJobObject(KILL_ON_JOB_CLOSE)、限值回查、AssignProcessToJobObject 全部变成**启动业务前**硬门；每类失败记录原始返回/win32，业务日志 0 字节 | `checks/RUN-GATES-FAULT-R4.json` 中 `r4-job-create-fault`、`r4-job-limits-fault`、`r4-assign-fault` |
| 4 | **R3 的 killOnClose=true 是假阳性（新发现）**：R3 只记录 SetInformationJobObject 的返回值；实测嵌套结构赋值 `$ext.BasicLimitInformation.LimitFlags = 0x2000` 静默不生效（回读 0），R3 实际以 LimitFlags=0 调用了 Set 并返回 true。R4 改为整块 BASIC_LIMIT 赋值并**回查** flags=8192 | `checks/debug-flags.stdout.txt`；`checks/smoke/` R4 早期拒绝日志；`checks/REAL-CASE-RUNS-R4.json` job.killOnClose=true |
| 5 | 每次运行有唯一 nonce 运行目录，ready/go/launcher/machine/run-info 均带 nonce；同 Phase/ResultDir 连续与并发互不串扰，预放旧 go 不被消费；R3 的 `if %n% GEQ 600 goto run` 兜底已删除（保留的 120 s give-up 只退出、绝不起业务） | `checks/entry/ENTRY-STATIC-R4.json`；`checks/RUN-GATES-FAULT-R4.json` 的 nonce 组 |
| 6 | ready 缺失/迟到、Assign 失败、等待耗尽均拒绝（exit 9），业务 runner 从未派生；拒绝路径有界终止自有 Job/根进程并复读空 | 同上 `r4-ready-missing`、`r4-ready-late`、`r4-assign-fault` |
| 7 | 成功 0 与"已处理超时"124 之前硬核 Terminate 返回与最终 ActiveProcesses=0；查询 null 不是 0（正常路径 8、超时路径 7）；终止失败/仍活/正常遗留清理失败分别 7 | `checks/RUN-GATES-FAULT-R4.json` 的 query/terminate/leftover 五例；`checks/entry/ENTRY-STATIC-R4.json` leader 矩阵 |
| 8 | 原八场景（原 id/原 expected）在最终字节上真实进程复跑全绿；真实非零根→6、短命中间父→124 且 job 终止/active=0/叶子死/`+8 s` 零写入 | `checks/RUN-GATES-REAL-R4.json`（15 例 / 52 检查 / 0 失败） |
| 9 | **入口被强杀时 KILL_ON_JOB_CLOSE 实测成立**：仅强杀入口 pwsh（不做树杀），叶子 0.313 s 后死亡，日志在"死后快照"与 `+8 s` 逐字节相同；R3 的 U3 UNKNOWN 由此关闭 | `checks/KILL-ON-CLOSE-R4.json`、`checks/kill-on-close/` |
| 10 | 真实资产：安装单例 exit 0（case 117,427 ms，wall 130.668 s，job-object，cleanupVerified，最终 active 0）；其后新进程受害者 exit 0（case 352 ms，wall 15.795 s）。**9 文件整套未跑、不主张**；无 240 s 性能主张，未改 staged flush | `checks/REAL-CASE-RUNS-R4.json`、`checks/real-runs/` |
| 11 | 窄补丁只动入口：R3 `c31ef59c…5edf` → R4 `adc4dab1…4029`（43,486 B / 743 行；diff 458+/134−）；check→apply 0，后像一致 | `checks/PATCH-VERIFY-R4.json`、`entry/Run-IsolatedHostCase.ps1` |

**INFERENCE 推断｜接收建议**：把 R4 入口作为"需要安装状态"的宿主用例调度候选，前提仍是接受"无 Job 即启动前拒绝、树杀模式不承载安装用例"；完整 9 文件套件、Android/设备与性能需别的证据，不因本包 15+15 例而关闭。

---

## 1. 环境与输入（FACT）

| 项 | 值 |
|---|---|
| 入口 | `D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\Run-DS1.cmd`（内部调用 AGENTS §5.8 官方 `Use-ProjectTemp.cmd`） |
| 环境探针 | `Run-DS1.cmd python -X utf8 -B …\Verify-Environment.py` → **PASS**；进程与 python/node/pwsh 子进程 TEMP 均为 `D:\PiAndroidTemp\temp`（`checks/ENV-VERIFY-R4.json`） |
| 任务根 | `D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3`（唯一；交付校验后已删除并复读） |
| 固定源码 | `candidate-source.zip` sha256 `7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659` / 427,334,154 B / 622 成员；解出 622 文件 / 546,271,380 B；`testzip=null`；解压前拒绝绝对路径/盘符/`..`/链接/加密成员（0 个） |
| 引擎资产 | `pi.tgz` `0b38ddf1…b505`、`npm.tgz` `cb7359b4…2866`、`engine_manifest.json` `31dfc95e…52a2` = `{"assetVersion":16,"piVersion":"1.5.0"}`（全部匹配） |
| 机器本地文件 | 3 个 `local.properties` 按封存规则缺失，已按本机 `sdk.dir=D:\Android\Sdk` / `flutter.sdk=F:\flutter-sdk` 重建（仅本机路径，无产品逻辑；`checks/FIXTURES-R4.json`） |
| 工具链 | Flutter 3.47.5 / Dart 3.13.4；Node v24.21.0；Python 3.14.7；pwsh 7.6.9；git 2.55.0 |
| 双仓 | pi-mobile HEAD `69ec4837…1b9`（工作树本轮开始前已有 2,276 项脏状态，本轮不提交）；pipocket HEAD `7182ed94…62f`（53 项，只读） |
| 只读取证 | F: 固定输入/SDK/封存证据、D: 派发包均只读；本轮**没有**写入或覆盖封存 JSON |
| 模型/思考档 | 会话模型标签 `deepseek-flash`；**思考开关/档位入口不可见 → UNKNOWN**，不虚构 high |

**FACT 事实｜一次环境异常（已修复，保留原始记录）**：开工时 DSH 沙箱无法为工作区 `F:\workspace\pi-mobile` 授予写权限（`SetNamedSecurityInfoW failed (Win32 5): grantWrite`）。用官方 ACL 诊断脚本确认根因是目录缺 `WRITE_OWNER`，已给当前用户补完全控制（不改文件内容/所有者），验证通过后用户将本会话切为 full access。恢复目录记录：`F:\workspace\acl-recovery-DS1-20261106\acl-report-159dc57cfa3244579ce1d9b679d61495.jsonl`。此后所有命令走 D 盘入口。

---

## 2. R3 审查阻断 → R4 修复对照

| R3 阻断（DS1-REVIEW.md） | R4 修复 | 证据 |
|---|---|---|
| 1. Job API 结果只记录、不决定出口：超时在 cleanup 门之前 124；正常出口不要求最终 Job 活进程 0；查询 null 当 0 | 出口门重写：assigned 时先核 killOnClose=true；超时要求 terminated=true ∧ activeAfterTerminate=0 ∧ cleanupVerified=true，否则 7；正常要求 activeAfterRun 非 null（null→8），>0 时要求 leftoverTerminated=true ∧ activeAfterLeftoverCleanup=0，否则 7；124/0 之前都过这两道 | `checks/entry/ENTRY-STATIC-R4.json` 矩阵；`checks/RUN-GATES-FAULT-R4.json` |
| 2. leader 出口补丁只测判据、非完整入口 | 补丁在 R3 副本 check→apply 后像哈希一致，同判据绿；随后 R4 把同一门槛并入最终入口，并用**真实进程**故障门验证 | `checks/step1/`、`checks/RUN-GATES-FAULT-R4.json` |
| 3. 握手失效仍放行：handshake=false/assigned=false/不许树杀仍写 go；600 次等待后 goto run；秒级 stamp 可复用旧 go | 删除 goto run 兜底；ready 等待 15 s 有界，缺失/迟到/根提前退出/Assign 失败一律 **exit 9**，绝不写 go、绝不派生 runner；ready/go/launcher/log 全部进唯一 nonce 运行目录 | `checks/RUN-GATES-FAULT-R4.json` ready/assign/nonce 组；`checks/entry/ENTRY-STATIC-R4.json` |
| 4. kill-on-close 设置失败未启动前拒绝 | Create/Set/限值回查全部前移为**启动前**硬门：失败记录原始返回+win32→exit 9，连根进程都不起；`DS1_R2_DISABLE_JOB=1` 也改为启动前拒绝（树杀不再承载运行） | `r4-job-create-fault`、`r4-job-limits-fault`、`r4-nojob-refusal` |
| 5. 错误路径收尾不完整；成功返回空过程视图可当全空 | 拒绝/观测失败/异常路径统一 `Invoke-BoundedOwnedCleanup`：bounded TerminateJobObject + CleanupGraceSec 重复查询 + 仅对"本入口启动且代际匹配"的 PID 做 taskkill + 复读自有进程；`Close-OwnedHandles` 释放 Job/进程句柄并记录句柄计数；顶层 try/catch 兜住异常→bounded 收尾→exit 8 | `checks/RUN-GATES-FAULT-R4.json`、各 summary 的 `job.safetyWait`/`handles`/`residual`；两套件结束残留学进程=0 |

---

## 3. 本轮新发现（FACT）

1. **R3 `job.killOnClose=true` 是假阳性**。`scripts/debug-flags.ps1` 实测：`$ext.BasicLimitInformation.LimitFlags = 0x2000` 之后回读为 **0**（PowerShell 对盒装结构体的嵌套成员赋值静默不落盘），用 0 限值调用 `SetInformationJobObject` 仍返回 **true**；R3 只记录该返回值。R4 改为先构造 `BASIC_LIMIT` 再整块赋值，marshal 后回读 8192，并以 `QueryInformationJobObject` 回查 flags=8192 作为启动前硬门。**INFERENCE**：R3 的短父场景由显式 `TerminateJobObject` 收尾成立，但"kill-on-close 生效"在 R3 从未被证明；R4 的强杀实验（§6.7）才是首次真实证据。
2. **launcher 兜底语义修正**：R3 `if %n% GEQ 600 goto run` 是"超时也起业务"；R4 改为 `if %n% GEQ 120 goto giveup`，只 `exit /b 125` **绝不起业务**，仅覆盖"入口在 Assign 前被强杀"的孤儿窗口。轮询回跳点带回存在性检查（首版实现曾因回跳到计数器而漏看 go，已在本轮证据里留红并修正）。
3. **派发包 leader 补丁是 CRLF 而 R3 入口是 LF**，`git apply` 原样必失败；本轮仅做行终止符 CRLF→LF 归一（内容逐行等价，`checks/step1/DS1-job-result-gates-normalized-check.txt`=True），**没有**用 `--ignore-whitespace`。
4. **R2 的 `gate-hard-timeout` 3 s 预算在本机不足以让探针开始写**（真实 flutter 启动约 5.9 s）；R4 驱动把该用例的外层 hard timeout 调为 12 s（纯驱动参数），原 id/expected=124/产品测试 120 s 门不变，从而恢复"写中→超时→写入停止"的真实证据。

---

## 4. 入口合同（R4）

| 码 | 含义 | 本轮实测 |
|---|---|---|
| 0 | 恰一条精确用例通过；Job 内自有进程已验证为空（active=0） | 真实受害者/安装单例/stub 正常路径 |
| 1 | 用例未通过 | 真实失败探针 |
| 2 | 启动前拒绝（空名/目录/文件/runner/超时为非正） | 空名 |
| 3 / 4 / 5 | 无匹配 / 多匹配 / 名称不符 | 3、4 真实复跑；5 仍仅代码路径 |
| 6 | 无终态 / 框架失败 / 根退出缺失或非零 | 真实非零根 99、外部杀 runner |
| 7 | 收尾未确认（终止失败/仍活/遗留清理失败/超时未确认） | 注入 terminate/terminate_alive/leftover_terminate/query_timeout |
| 8 | 进程观测/身份/Job 查询/入口内部失败（null≠0） | 注入 process_query、job_query；cleanup_verification→7 |
| 9 | 受控范围拒绝：Job 创建/限值/kill-on-close 未确认/Assign 失败/ready 缺失·迟到/无 Job | create/limits/ready×2/assign/nojob |
| 124 | 硬超时且 Job 已终止并验证为空 | 真实短命中间父、硬超时探针 |

**诊断注入（仅测试，默认关；输出 `injectedFault`/`injectedFaults` 标明）**：`DS1_R4_FAULT=job_create|job_limits|ready_missing|ready_late|assign|job_query|job_query_timeout|terminate|terminate_alive|leftover_terminate`；兼容 `DS1_R2_FAULT=process_query|cleanup_verification`；`DS1_R2_DISABLE_JOB=1` 现在表示启动前拒绝。

**INFERENCE｜DS5 可用范围（leader 接收后才成立）**：可把"需要真实安装状态"的宿主用例逐条用本入口跑（一例一进程），把 124 当"该进程超时且已收尾"；不要把 0/124 当产品性能或设备结论；不可用树杀模式跑安装用例；不可替代 9 文件整套或设备验收。

---

## 5. 每步验收（机器可读见 `ACCEPTANCE-MATRIX.json`）

1. **旧门复现 + leader 补丁**：旧列 6 例红（124/0/9/7/8/7 的 corrected 列与 `JOB-GATES-CHECK.json` 一致），握手旧块 `originalWritesGo=true` 复现；补丁后像 `bdddf1cb…`。**FACT**：两类检查都是**尾部状态块**，不执行真实 Job/CIM/杀进程（原脚本 scope 原文保留）。
2. **启动前 Job 硬门**：create/limits/assign 三类注入全部 exit 9、原始返回/win32 入库、业务日志 0 字节/0 事件；`killOnCloseFlags=8192` 回查通过后才进入启动。
3. **唯一 nonce 握手**：ready 缺失（等满 15 s 拒绝）、ready 迟到（22 s 后到，入口已拒）、预放 4 个旧 go（含 R3 形状）均未触发错误业务；同 Phase/ResultDir 连续两次、并发两次各自独立 nonce 目录与 machine 日志。
4. **生命周期/句柄**：拒绝/观测失败/异常路径均 bounded 收尾；每个 summary 记录 `handles{start,atExit,jobHandleOpened,processHandlesOpened/Closed}`、`job.safetyWait`、`killAttempts`；两套件收尾"自有命令行进程"=0。
5. **终态计数**：正常查询 null→8；超时查询 null→7；terminate=false→7；terminate=true 但 active=1→7；正常遗留 terminate=false→7。leader 6 例受控矩阵在最终字节上仍 0/124/9/7/8/7。
6. **受控故障门 + 回归**：真实进程 15 例/52 检查全绿（原八场景原 id/expected + 真实非零根 + 短父 + 无 Job 拒绝 + 硬超时）；注入 15 例/59 检查全绿；所有注入带 `injectedFault`，拒绝均断言"原因字符串 + 业务日志 0 + 进程状态"。
7. **kill-on-close 强杀**：本入口自建无用户数据样本（stub→中间 cmd→leaf 写日志）；只 `taskkill /F` 入口 pwsh（pid 35012），叶子 41948 在 0.313 s 死亡；日志 `51ee58d5…|1077`（杀前）→ `684feaa4…|1163`（死后快照）→ `+8 s` 逐字节相同；无驱动方树杀，残留自有进程 0。**构造/实进程分层**：真实进程实验；自然 PID 复用与真实 CIM 故障仍 UNKNOWN。
8. **真实资产**：安装单例与后续新进程受害者分列（§0 第 10 条）；`nineFileSuite=NOT RUN / NOT CLAIMED`、`productPerformance.claimed=false` 写入 JSON；120 s 单测门未动（原测试文件逐字节一致）。
9. **交付**：本包（见 §9）。

---

## 6. 证据汇总

- 真实进程门：`checks/RUN-GATES-REAL-R4.json`（15 例 / 52 检查 / 0 失败；每例 summary + machine/stderr/launcher/ready/go/run-info 原始文件在 `checks/gates-real/`）。
- 注入与 nonce 门：`checks/RUN-GATES-FAULT-R4.json`（15 例 / 59 检查 / 0 失败；原始文件在 `checks/gates-fault/`、`checks/nonce/`）。
- 强杀测试：`checks/KILL-ON-CLOSE-R4.json`（真实 pid/文件/时间线；原始 leaf 日志与 taskkill 输出在 `checks/kill-on-close/`）。
- 真实资产：`checks/REAL-CASE-RUNS-R4.json`（install 117,427 ms / wall 130.668 s / owned 11；victim 352 ms / wall 15.795 s / owned 7；均 job-object、cleanupVerified、finalActive=0）。
- 静态与门矩阵：`checks/entry/ENTRY-STATIC-R4.json`（parser 0；leader 6 例矩阵；无 goto-run 兜底；nonce 路径存在）。
- 旧门复现：`checks/step1/`（含 leader 检查脚本副本、LF 归一补丁、前后矩阵与 stdout/stderr）。
- 输入与断言：`checks/EXTRACT-R4.json`、`checks/ORIGINAL-ASSERTIONS-R4.json`、`checks/FIXTURES-R4.json`、`checks/FIXTURES-REAL-R4.json`、`checks/ENV-SNAPSHOT.json`。
- 过程日志：`OPERATIONS.jsonl`（原始 D 路径 argv/cwd/时间/exit/日志路径；37+ 记录）、`OPERATIONS-ARCHIVED.jsonl`（日志映射到本包 `logs/ops/`）、`ops/**`（每次入口调用的 .cmd 原文）。
- 说明：`checks/` 中同目录可能同时留有**中间失败尝试**的原始运行目录（红例留存）；**权威结论**以各 `*_R4.json` 矩阵与 `SHA256.json`/`SEAL-VERIFY-FINAL.json` 封存为准，失败尝试未被删除也未改写。

## 7. 未运行 / 未主张（UNKNOWN）

| ID | UNKNOWN | 缺什么 | 谁补 |
|---|---|---|---|
| U1 | 完整 9 文件宿主套件 | 独立整套运行与预算决策 | leader 接收后执行者/DS4 线 |
| U2 | 自然 PID 复用 | 长期运行或 PID 耗尽的真实观测（未破坏环境制造） | 后续宿主轮 |
| U3 | 真实 CIM 查询失败（非注入） | 真实失败现场 | 后续宿主轮 |
| U4 | 出口 5（名称不符）真实路径 | 构造"匹配到但字面名不同"的真实 runner | 后续宿主轮 |
| U5 | Android 墙钟/设备行为 | 设备实测 | DS6 |
| U6 | 产品性能 / 240 s 预算 | 单独的性能实验与预算决策（本轮未改 staged flush） | leader/DS4 |
| U7 | R3 封存报告 `killOnClose=true` 字段更正 | 只在本包 NOTE 记录，不改 R3 封存 | leader |

**ASSUMPTION 假设**：本机 `D:\Android\Sdk`/`F:\flutter-sdk` 与固定输入仍是当前有效构建路径；若换机需按 `INPUTS.json` 重建 `local.properties` 与 fixture。**被证伪后**只需重跑 `scripts/prep-fixtures-real-r4.ps1` 与真实资产脚本，不改入口合同。

## 8. 复盘（INFERENCE｜建议给 leader，不改长期记忆）

1. "记录 API 返回值"不是"检查"：R3 的 killOnClose 假阳性说明**必须回读被设置后的状态**（flags/计数/句柄），否则 Set 成功也会骗过门。
2. 失败放行路径要**在启动前**切断，而不是末尾非零补偿：本轮把 Job/握手门前移后才做到"业务日志 0 字节"。
3. 定时/超时参数要按**真实环境时延**标定（flutter 启动 5.9 s vs 3 s 预算；600 次 ping 仅 ~7 s），否则"超时兜底"会变成"提前放弃"。
4. 建议 leader 考虑把"入口必须回读已设置的限值/最终计数"写入交接核验清单；本轮不自行修改 AGENTS/长期文档。

---

## 9. 交付物与封存

- 最终入口：`entry/Run-IsolatedHostCase.ps1`（sha256 `adc4dab1e41fe66ca7a1a1bfdf40a1d74342dd46698a9d76e4dd2cb9836a4029`，43,486 B）
- 窄补丁：`patches/entry-Run-IsolatedHostCase-R4.patch`（sha256 `3dbae1e9b41bc465cd1c3149577a0deee7941557acc9ed7238a38d992f488c59`，44,321 B；1 文件 458+/134−）
- 清单/矩阵：`INPUTS.json`、`CHANGED_FILES.json`、`ACCEPTANCE-MATRIX.json`、`OPEN-ITEMS.json`、`checks/DIGEST-R4.json`
- 封存：`SHA256.json` 覆盖除自身与 `checks/SEAL-VERIFY-FINAL.json`、`checks/DELIVERY-VERIFY.json` 外的全部文件（排除项在清单内显式声明）；`SEAL-VERIFY-FINAL.json` 记录 `sha256(SHA256.json)` 与两次独立重读；`DELIVERY-VERIFY.json` 记录逐文件双读结果与排除项哈希。
- 复现驱动：`scripts/**`（含 `build_r4_entry.py` 生成器、`step1-gates.ps1`、`run-gates-real-r4.ps1`、`run-gates-fault-r4.ps1`、`run-kill-on-close-r4.ps1`、`run-real-r4.ps1`、`prep-fixtures-*.ps1`、`final-assertions.py`、`digest-r4.ps1`、`assemble-delivery-r4.ps1`、`seal-delivery-r4.ps1`）。

**边界声明（FACT）**：不改共享 App、不改产品源码、不设备命令、不提交/发布、不覆盖封存；本包是 worker 证据与候选，不构成自批；leader 接收前 DS5 不得把新入口当标准门。
