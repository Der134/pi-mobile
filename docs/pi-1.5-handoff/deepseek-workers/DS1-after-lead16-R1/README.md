# DS1-after-lead16-R1 — 读我

**这是什么**：DS1 本轮的证据更正 + 宿主测试超时隔离实验交付。**不是**发布通过、**不是**设备结论、**不是**产品改动。

## 先读哪个

1. `REPORT.md` —— 结论、更正清单、实验与残余 UNKNOWN（本交付的核心）。
2. `checks/RECOMPUTE-1718-4647.json` —— 17/18、46/47 的逐事件重算与时间基更正。
3. `checks/TIMEOUT-ISOLATION.json` —— 五组隔离运行与它们的原始 machine 日志指针。
4. `checks/RATIO-CACHE.json` / `checks/DELETION-ATTRIBUTION.json` / `checks/SEAL-RECHECK.json` —— 另外三个被质疑的旧结论。
5. `entry/Run-IsolatedHostCase.ps1` —— 给 DS5 的隔离入口（一个安装用例 = 一个进程）。

## 目录

| 路径 | 内容 |
|---|---|
| `REPORT.md` | 主报告（每条结论带 FACT/INFERENCE/UNKNOWN） |
| `INPUTS.json` | 入口链、TEMP 落点、固定输入哈希、双仓 HEAD、所有权 |
| `CHANGED_FILES.json` | 本轮新建了什么；明确「无产品改动、无共享文件改动」 |
| `OPERATIONS.jsonl` | 每条命令的 argv/cwd/时间/退出码/日志路径 |
| `OPEN-ITEMS.json` | 残余 UNKNOWN + 归属（含一条需 leader 裁决的 DECISION） |
| `PLAN.md` / `LEDGER.tsv` | 开工前的计划与决策台账 |
| `checks/*.json` | 每条约结论对应一个可复算记录 |
| `checks/ops/*` | 每条命令的原始 stdout/stderr（含 dart test machine 流） |
| `checks/iso-results/*` | 隔离运行的 machine 日志原文 |
| `probes/*.dart` | 三个探针（受控缝、独立进程对照、真实入口对照） |
| `patches/*` | 派发候选补丁副本（**未应用**）+ 严格核对结果 + 后像 |
| `scripts/*` | 本轮全部分析脚本（可重算） |
| `SHA256.json` | 不自包含封存清单（不含自身） |

## 三条边界（别读错）

- 受控缝实验只证明**框架时序**：超时不取消未完成 Future、同进程下一项会读到同一状态、独立进程则不会。
- 2 s 预算的真实入口对照只复现**污染机制**；240 s 与 120 s 都是宿主测试预算，**不是**设备或产品性能。
- 冷/热缓存一律 **UNKNOWN**：本轮与上一轮都没有缓存状态采集。
