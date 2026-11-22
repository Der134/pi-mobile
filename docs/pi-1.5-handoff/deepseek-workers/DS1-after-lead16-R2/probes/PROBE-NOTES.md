# 门控探针（4 个，**不属于**候选源码）

| 文件 | 用途 | 预期出口 |
|---|---|---|
| `r2_gate_fail_test.dart` | 断言失败；另用于「错名称（3）」 | 1 / 3 |
| `r2_gate_duplicate_name_test.dart` | 两条同名用例 → 精确名匹配 2 条 | 4 |
| `r2_gate_missing_done_test.dart` | 用例内 `exit(7)` → Flutter 合成 error 终态 | 1（不是 6） |
| `r2_gate_hard_timeout_test.dart` | 每 100 ms 写一行共 12 s；用于硬超时（124）与外部杀 runner（6） | 124 / 6 |

「缺终态（6）」的**真实**产生方式是外部杀掉 runner（本轮由测试装置对入口根进程的 `dart.exe` 子进程执行 `taskkill /T /F`），不是让用例自己 `exit()`。
