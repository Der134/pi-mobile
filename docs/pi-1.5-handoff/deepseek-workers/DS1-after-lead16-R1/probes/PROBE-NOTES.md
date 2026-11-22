# 探针说明（三个 dart 文件，均**不属于**候选源码）

| 文件 | 作用 | 受控缝 |
|---|---|---|
| `ds1_r1_iso_probe_test.dart` | 同进程：用例 3 预算 1.5 s、安装 6 s → 超时后用例 4 检查守卫/staging/锁 | `DS1_ISO_INSTALL_MS` / `DS1_ISO_BUDGET_MS` / `DS1_ISO_ROOT` / `DS1_ISO_PHASE` |
| `ds1_r1_iso_fresh_probe_test.dart` | 新进程对照：守卫必须为 false，同时磁盘残留仍可见 | 同上 |
| `ds1_r1_real_pair_probe_test.dart` | 真实入口对照：closeout 文件副本，只把第一条用例的 timeout 从 `const 120 s` 改为读 `DS1_ISO_BUDGET_SEC`（断言未动） | `DS1_ISO_BUDGET_SEC` |

**判定口径**：同进程探针的用例 4 **故意**断言「污染存在」；对照运行（预算 15 s > 工作 6 s）下同一断言**应当失败**，这正是检测器有效的证据。
**边界**：这些运行只证明框架时序，不是真实资产耗时，也不是设备结论。
