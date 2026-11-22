# DS1-after-lead16-R1 计划（ds-plan-loop）

目标一句话：在**不改产品代码、不改共享文件、不自行批准**的前提下，(a) 用原始日志逐条重算并更正原 DS1 报告的关键数字与归因，(b) 用真实测试框架做「单用例超时后未完成 Future 是否污染下一项」的最小受控实验并交隔离入口，(c) 给出完整哈希与残余 UNKNOWN。

## 步骤与验收（每步一个可观察检查）

| # | 动作 | 验收检查 |
|---|---|---|
| 1 | 通过 `Run-DS1.cmd` 核验 D 盘 TEMP/任务根落点 | `checks/ENV-VERIFY.json` status=PASS，子进程 temp 均为 D:/PiAndroidTemp/temp |
| 2 | 解析原 `checks/raw/host.stdout.jsonl` 等原始事件，重算 34 例与 17/18、46/47 | `checks/HOST-EVENTS.json` 逐例（start/done 相对全套起点 + 用例耗时 + result）；与 REPORT 数字逐条对照表 |
| 3 | 核查 533/90087 比例与冷/热缓存归因是否有独立观测 | `checks/RATIO-CACHE.json`：给出精确比例、数据来源是否同轮、缓存状态采集布尔 |
| 4 | 外部删除/重建：分列「是否发生」「归因」证据 | `checks/DELETION-ATTRIBUTION.json`：三份 SOURCE-CHECK 差异 + 清理记录命中 + EXTERNAL-DELETION before/after |
| 5 | 复算 182 成员 + 清单自身 + `checks/SHA256-VERIFY.json` 完整哈希与文件计数 | `checks/SEAL-RECHECK.json` ok=true，两个额外条目 64 位哈希，多余文件列清 |
| 6 | 两测试补丁严格路径核对（冻结目标哈希 / 内存应用 / 仅注释） | `checks/PATCH-VERIFY-R1.json` 2/2 一致 |
| 7 | 真实框架受控实验：同进程污染复现、新进程洁净、无遗留进程/写入 | `checks/raw/iso-probe-*.stdout/meta` 三份原始日志 + `checks/TIMEOUT-ISOLATION.json` |
| 8 | 交 DS5 的隔离入口脚本 + 原套件状态 | `deliver/entry/Run-IsolatedHostCase.ps1` 实跑输出 JSON；REPORT 中单列原套件状态 |
| 9 | 封存交付并双读 | `SHA256.json` 逐条重算一致；双读两次哈希相同 |
| 10 | 只清理本任务自有 D 盘目录 | 目录消失复读 + 空间变化记录 |

## 硬边界（不做的）

- 不改产品 `app/lib/**`；不改原封存；不改共享 `pipocket/`；不写设备；不读真实凭证。
- 不删失败断言、不改 120 秒门、不用「加大门限」冒充修复。
- 不把受控缝实验当真实资产耗时或设备通过。

---

## 执行结果（收尾时补记）

| # | 步骤 | 状态 | 证据 |
|---|---|---|---|
| 1 | 入口/环境核验 | 完成 | @@checks/ENV-VERIFY.json@@ PASS |
| 2 | 原始事件重算 34 例与 17/18、46/47 | 完成 | @@checks/HOST-EVENTS.json@@、@@checks/RECOMPUTE-1718-4647.json@@ |
| 3 | 533/90087 比例与冷热缓存核查 | 完成 | @@checks/RATIO-CACHE.json@@（比例 0.5917%，缓存状态未采集=UNKNOWN） |
| 4 | 外部删除/重建分列证据 | 完成 | @@checks/DELETION-ATTRIBUTION.json@@（删除/重建=UNKNOWN，外部归因无证据） |
| 5 | 182 成员 + 2 个额外完整哈希与计数口径 | 完成 | @@checks/SEAL-RECHECK.json@@（182/184、两个 64 位哈希） |
| 6 | 两补丁严格核对 | 完成 | @@checks/PATCH-VERIFY-R1.json@@（冻结哈希一致、git apply --check 0、仅注释、name=fresh 保留） |
| 7 | 真实框架超时隔离实验 | 完成 | @@checks/TIMEOUT-ISOLATION.json@@（同进程污染、对照、新进程洁净、真实入口 2 s 复现、退出即止） |
| 8 | 交 DS5 的隔离入口 | 完成 | @@entry/Run-IsolatedHostCase.ps1@@ + @@entry/README.md@@（实测 146 ms success） |
| 9 | 封存并双读 | 完成 | @@SHA256.json@@ + @@checks/SEAL-FINAL.json@@（两次读一致） |
| 10 | 清理自有 D 盘根 | 完成 | @@checks/CLEANUP.json@@（目录消失，释放 1,999,163,392 B） |

**边界**：所有步骤都只在本 worker 自有 D 盘任务根与本次交付目录内动作；产品、共享仓库、封存交付、设备均未触碰。
