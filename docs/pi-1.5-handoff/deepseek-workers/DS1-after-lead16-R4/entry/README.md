# Run-IsolatedHostCase.ps1（R4）—— 一例一进程，Job 硬门 + 唯一 nonce 握手 + 终态计数

    pwsh -NoProfile -File Run-IsolatedHostCase.ps1 -AppDir <app> -TestFile <test/host/x.dart> -NamePattern "<exact case>" -Phase <p> -HardTimeoutSec <n> [-IsoRoot <dir>] [-CleanupGraceSec 15] [-ResultDir <dir>] [-RunnerPath <runner>]

## 关键行为

- **精确名称**：`--name '^escaped$'`；跑后断言业务用例恰 1 条且名称逐字符相等；空名启动前拒绝（exit 2）。
- **启动前 Job 硬门**：先 `CreateJobObject` → `SetInformationJobObject(JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE)`（整块 BASIC_LIMIT 赋值，避免嵌套赋值静默失效）→ `QueryInformationJobObject` 回查 flags=8192；任何一步失败记原始返回/win32 后 **exit 9，不启动任何业务**。无 Job 不运行（树杀模式不承载安装用例）。
- **唯一 nonce 握手**：每次运行建唯一 `<Phase>-<stamp>-<nonce>/` 运行目录，ready/go/launcher/machine/run-info 全在其中。launcher 写 ready 后等 go；入口在 ready 后 `AssignProcessToJobObject` 根进程并复读结果，成功才写 go。ready 缺失/迟到/根提前退出/Assign 失败一律 **exit 9，业务 runner 从未派生**。R3 的“600 次后 goto run”已删除；保留的约 120 s give-up 只退出、绝不起业务。
- **所有权**：纳入子进程要求父 pid 的**当前** CreationDate 与登记代相同、子创建 ≥ 父；父不可见 → `unproven`（不纳入、不 kill、不计存活）。只对本入口启动且代际匹配的 PID 做 taskkill，不做系统级 dart 差集。
- **观测失败**：CIM 查询失败 → **exit 8**，绝不当空表；根 CreationDate 缺失 → **exit 8** 且先有界收尾。
- **终态硬门**：成功 0 与“已处理超时”124 之前，要求 `TerminateJobObject` 返回 true 且最终 `ActiveProcesses==0`；使用 `CleanupGraceSec` 有界重复查询（非固定 500 ms）。查询 null 不是 0：正常路径 **8**、超时路径 **7**；终止失败/仍活/正常遗留清理失败 **7**。
- **有界收尾**：拒绝/观测失败/异常路径统一 bounded 终止自有 Job、按代际清自有树、复读自有进程，并显式 `CloseHandle` 自己打开的 Job/进程句柄（summary 记录句柄计数）。

## 出口

| 码 | 含义 |
|---|---|
| 0 | 通过，job 内自有进程为空（active=0） |
| 1 | 用例失败 |
| 2 | 启动前拒绝（空名/路径/预算） |
| 3 / 4 / 5 | 无匹配 / 多匹配 / 名称不符 |
| 6 | 无终态 / 框架失败 / 根退出缺失或非零 |
| 7 | 收尾未确认（终止失败/仍活/遗留清理失败/超时未确认） |
| 8 | 进程观测、身份、Job 查询或入口内部失败 |
| 9 | 受控范围/启动前拒绝（Job 创建/限值/kill-on-close/Assign/握手/无 Job） |
| 124 | 硬超时，Job 已终止并验证为空 |

## 诊断注入（仅测试；默认关；输出带 `injectedFault`）

`DS1_R4_FAULT=job_create|job_limits|ready_missing|ready_late|assign|job_query|job_query_timeout|terminate|terminate_alive|leftover_terminate`；
兼容 `DS1_R2_FAULT=process_query|cleanup_verification`；`DS1_R2_DISABLE_JOB=1` 表示启动前拒绝；`DS1_R3_ALLOW_TREE_ONLY` 仅记录，不再允许无 Job 运行。
另需的用例环境（DS1 真实资产）：`DS1_CLOSEOUT_ROOT`、`DS1_CLOSEOUT_NODE`、`DS1_CLOSEOUT_PHASE`；`-IsoRoot` 会写入 `DS1_ISO_ROOT` 供探针使用。

## DS5 使用范围（leader 接收后才成立）

- **可以**：把“需要真实安装状态”的宿主用例逐个用本入口跑（一条用例一个进程），把 124 当“该进程超时且已收尾”。
- **不可以**：把 124/0 当产品性能或设备结论；不可以用树杀模式跑安装用例；不可以用本入口代替 9 文件整套或设备验收。
