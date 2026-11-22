# DS1-after-lead16-R2 — 读我

**这是什么**：把宿主测试超时隔离入口做成**真实出口门**（一个精确名称用例一个进程），并用真进程把 0/1/2/3/4/6/124 全部走一遍；同时按 leader 指出的封存缺陷重封。**不是**发布通过、**不是**设备结论、**不是**产品改动、**不是** 9 文件整套全绿。

## 先读

1. `REPORT.md` —— 出口门、真实进程证据、真资产两条用例、封存更正、清理。
2. `checks/ENTRY-SPEC.json` —— 退出码合同 + 每个码的实测用例。
3. `checks/ENTRY-GATE-MATRIX.json` —— 8 个真实出口的 summary + 退出码 + 硬超时/哨兵/无写入。
4. `checks/PROCESS-EVIDENCE.json` —— 每次运行的根身份、后代、kill 尝试与 taskkill 退出码、收尾校验。
5. `entry/Run-IsolatedHostCase.ps1` + `entry/README.md` —— 给 DS5 的入口。

## 目录

| 路径 | 内容 |
|---|---|
| `REPORT.md` | 主报告（每条结论带 FACT/INFERENCE/UNKNOWN） |
| `INPUTS.json` / `CHANGED_FILES.json` / `OPEN-ITEMS.json` | 输入、改动、残余未知 |
| `OPERATIONS.jsonl` | 命令 argv/cwd/时间/退出码/日志 |
| `checks/` | 每条结论一个 JSON；`checks/ops` 原始 stdout/stderr；`checks/entry-runs` 与 `checks/real-runs` 原始 machine 流 |
| `entry/` | R2 入口脚本 |
| `patches/` | 窄补丁 + 后像 + 基线 + 应用核对 |
| `probes/` | 4 个门控探针（不属于候选源码） |
| `scripts/` | 驱动与分析脚本（可复算） |
| `SHA256.json` | 清单（不含自身与 `checks/SEAL-VERIFY-FINAL.json`） |

## 三条边界

- 受控进程只证明**框架/进程时序**，不是产品性能或设备结论。
- 真资产两条用例各自通过 ≠ 9 文件整套通过（本轮没跑整套）。
- 硬超时/缺终态的验收请区分 1（用例自己失败）与 6（runner 未给终态）。
