# DS1-after-lead16-R3 — 读我

**这是什么**：把宿主测试隔离入口的**所有权与生命周期**做成可证明行为，并用真进程逐条验证。**不是**发布通过、**不是**设备结论、**不是**产品改动、**不是** 9 文件整套全绿。

## 先读

1. `REPORT.md` —— 所有权同代证明、观测失败、Job Object、根非零出口、更正与清理。
2. `checks/GATE-MATRIX-R3.json` —— 8 个真实出口 + 叶子观测 + 作业对象计数。
3. `checks/OWNERSHIP-R3.json` —— 父代复用反例与同代正例。
4. `checks/REPRODUCTION-PACKAGE-R3.json` —— 本包两个检查脚本的原样复现。
5. `entry/Run-IsolatedHostCase.ps1` + `entry/README.md` —— DS5 使用范围。

## 目录

| 路径 | 内容 |
|---|---|
| `REPORT.md` | 主报告（FACT/INFERENCE/UNKNOWN） |
| `checks/` | 每条结论一个 JSON；`checks/ops` 原始输出；`checks/gates`/`real-runs` machine 流；`checks/leaf` 与 `checks/write-observation` 被观察文件本体 |
| `entry/` | R3 入口 |
| `patches/` | 窄补丁 + 后像 + 基线 + 应用核对 |
| `probes/` | 受控 stub 与 leaf（不属于候选源码） |
| `scripts/` | 驱动、harness 与本包检查脚本副本 |
| `SHA256.json` | 清单（不含自身与 `checks/SEAL-VERIFY-FINAL.json`） |

## 三条边界

- 受控 stub/leaf 只证明**入口行为**，不是产品性能或设备结论。
- 真资产两条用例各自通过 ≠ 9 文件整套通过（本轮未跑整套）。
- 无 job object 时入口**拒绝**（exit 9），这不是缺陷而是设计：树杀模式无法枚举重孙。
