# 补丁（窄、仅测试工具）

| 文件 | 内容 |
|---|---|
| `tests-tool-isolated-entry-exit-gate.patch` | R1 入口 → R2 入口的窄 diff（exit gates、自身进程身份/后代、自身保护、launcher、run-info、收尾宽限） |
| `after/entry/Run-IsolatedHostCase.ps1` | 后像（应用后应有的字节） |
| `after-before/entry/Run-IsolatedHostCase.ps1` | 基线（补丁应使用的 R1 字节） |

核对（`checks/PATCH-ENTRY-VERIFY.json`）：
- `git -c core.autocrlf=false apply --check` → **exit 0**
- apply 后文件 sha256 = 后像 sha256（`4ec83623…`，逐字节）
- 基线 sha256 = `8cd24281…`，与 R1 交付一致

**未应用**到候选源码；**没有**产品补丁；两个 240 秒预算补丁**未应用**且与冻结哈希一致。断言未改。
