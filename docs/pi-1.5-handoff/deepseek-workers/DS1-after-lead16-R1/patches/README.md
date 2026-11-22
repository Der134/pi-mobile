# 候选补丁（**未应用**到候选源码）

| 文件 | 目标 | 状态 |
|---|---|---|
| `tests-host-fresh-budget.patch` | `app/test/host/ds1_r2_exception_host.dart` | 严格应用通过；`git apply --check` exit 0；**未应用** |
| `tests-host-first-save-budget.patch` | `app/test/host/leader_settings_closeout_test.dart` | 同上 |
| `after/` | 应用后应有的两个文件 | 仅作后像，未写入候选 |

细节与哈希见 `PATCH-STATUS.json` 与 `checks/PATCH-VERIFY-R1.json`。

**注意**：这两个补丁只是把「真实解包」两条用例的**宿主测试预算**从 120 s 放到 240 s。它们**不**取消超时后仍在跑的 Future，也**不**是设备或产品性能证据。真正的隔离手段见 `../entry/Run-IsolatedHostCase.ps1`。
