# Run-IsolatedHostCase.ps1（R3）—— 一个用例一个进程，且受 Job Object 管控

    pwsh -NoProfile -File Run-IsolatedHostCase.ps1 -AppDir <app> -TestFile <test/host/x.dart> -NamePattern "<exact case>" -Phase <p> -HardTimeoutSec <n> [-IsoRoot <dir>] [-CleanupGraceSec 15] [-ResultDir <dir>] [-RunnerPath <runner>]

## 关键行为

- **精确名称**：`--name '^escaped$'`，跑后断言业务用例恰 1 条且名称逐字符相等；空名启动前拒绝（exit 2）。
- **Job Object**：入口先建 job 并设 `KILL_ON_JOB_CLOSE`；launcher 写 `ready` 后等 `go`；入口把根入 job 后才放行。硬超时用 `TerminateJobObject` 并读 `ActiveProcesses`。
- **所有权**：纳入子进程要求父 pid 的**当前** CreationDate 与登记代相同、且子创建 ≥ 父；父不可见 → `unproven`（不纳入、不 kill、不计存活）。
- **观测失败**：CIM 查询失败 → `ok=false` → **exit 8**，绝不当空表；根 CreationDate 缺失 → **exit 8** 且先终止刚启动的根。
- **无 job 即拒绝**：`DS1_R2_DISABLE_JOB=1` 且未显式 `DS1_R3_ALLOW_TREE_ONLY=1` → exit 9；允许树杀时，超时也返回 **9**（不宣称已处理）。

## 出口

| 码 | 含义 |
|---|---|
| 0 | 通过，job 内自有进程为空 |
| 1 | 用例失败 |
| 2 | 启动前拒绝 |
| 3 / 4 / 5 | 无匹配 / 多匹配 / 名称不符 |
| 6 | 无终态 / 框架失败 / 根退出缺失或非零 |
| 7 | 收尾校验失败 |
| 8 | 进程观测或根身份失败 |
| 9 | 受控范围拒绝（无 job / 树杀超时 / unproven） |
| 124 | 硬超时，job 已终止并验证为空 |

## DS5 使用范围

- **可以**：把「需要真实安装状态」的宿主用例逐个用本入口跑（一条用例一个进程），把 124 当「该进程超时且已收尾」。
- **不可以**：把 124/0 当产品性能或设备结论；不可以用树杀模式跑安装用例；不可以用本入口代替 9 文件整套或设备验收。
- 诊断用环境变量：`DS1_R2_FAULT=process_query|cleanup_verification`（注入故障，输出里带 `injectedFault`）、`DS1_R2_DISABLE_JOB`、`DS1_R3_ALLOW_TREE_ONLY`。
