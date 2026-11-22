# Run-IsolatedHostCase.ps1（R2）—— 一个用例一个进程

## 合同

    pwsh -NoProfile -File Run-IsolatedHostCase.ps1 -AppDir <app> -TestFile <test/host/x.dart> -NamePattern "<exact case name>" -Phase <p> -IsoRoot <dir> -HardTimeoutSec <n> [-CleanupGraceSec 15] [-ResultDir <dir>]

- `-NamePattern` **必填且非空**；入口用 `--name '^escaped$'` 精确锚定，跑完再断言业务用例恰 1 条且名称逐字符相等。
- 每次运行写 `<phase>-<stamp>.launcher.cmd`、`.run-info.json`（根 pid + 创建时间）、`.machine.jsonl`、`.stderr.txt`、taskkill 日志。
- stdout 只有一行 JSON summary；退出码见下表（summary.exitCode 与进程退出码一致）。

| 退出码 | 含义 |
|---|---|
| 0 | 恰好一个请求用例通过，自身后代已验证消失 |
| 1 | 用例未通过（failure/error/用例内自杀） |
| 2 | 启动前拒绝（空名、缺 flutter、缺目录、非正超时） |
| 3 | 精确名称无匹配 |
| 4 | 精确名称匹配多个（拒绝歧义） |
| 5 | 匹配到的唯一用例名称与请求不符 |
| 6 | 无终态（无 testDone 或无 done 事件） |
| 7 | 收尾校验失败（同创建时间的自有进程仍活） |
| 124 | 硬超时；已尝试终止自有树并记录每条 taskkill 退出码 |

## 归属规则

- 根 = 入口自己启动的那个 `cmd.exe`（pid + CreationDate），不是系统里所有 dart。
- 后代按 `Win32_Process.ParentProcessId` 每 500 ms 闭包扩展；kill 前核对 CreationDate，防止 PID 复用误杀。
- 入口自身与祖先永不被杀（`skipped-self-or-ancestor`）。
- 收尾校验最多宽限 `-CleanupGraceSec` 秒；仍活则 exit 7。

## 实测（本轮）

| 调用 | 退出码 | 说明 |
|---|---|---|
| 真实受害者单例 | 0 | 173 ms，通过，后代清空 |
| 失败探针 | 1 | 断言失败 |
| 用例内 `exit(7)` | 1 | 框架合成 error 终态 |
| 空名称 | 2 | 启动前拒绝 |
| 错名称 | 3 | 无匹配 |
| 重名探针 | 4 | 匹配 2 条 |
| 外部杀 runner | 6 | 真实 Flutter 流被截断 |
| 12 s 慢用例 + 3 s 硬超时 | 124 | taskkill 逐条记录、+8 s 零写入、哨兵存活 |

## 边界

宿主测试调度工具：不改产品、不改断言、不替代设备验收；受控进程不是性能证据。
