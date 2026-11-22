# 补丁（窄，仅测试工具）

| 文件 | 内容 |
|---|---|
| `tests-tool-isolated-entry-ownership-job.patch` | R2 入口 → R3 入口（5 hunks）：父代同代证明、观测失败硬拒绝、Job Object + 握手、树杀模式拒绝、根退出门 |
| `after/entry/Run-IsolatedHostCase.ps1` | 后像 `c31ef59c…5edf` |
| `after-before/entry/Run-IsolatedHostCase.ps1` | 基线（R2 入口）`4ec83623…5edf` |

核对（`checks/PATCH-ENTRY-VERIFY-R3.json`）：`git -c core.autocrlf=false apply --check` **exit 0**；apply 后与后像**逐字节一致**。

**未应用**到候选源码；**没有**产品补丁；两个 240 秒预算补丁未应用；断言未改。
