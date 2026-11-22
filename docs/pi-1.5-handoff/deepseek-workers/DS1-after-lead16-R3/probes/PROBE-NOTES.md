# 探针（不属于候选源码）

| 文件 | 用途 |
|---|---|
| `stub-events.cmd` | 发出合法 machine 流并可控退出码（STUB_EXIT / STUB_CASE / STUB_LEAK）→ 根非零门、cleanup 门、残留清理 |
| `stub-exit99.cmd` | 无事件、退出 99 的最小根（备用） |
| `stub-short-parent.cmd` | 派生中间 `cmd` 后立即退出、叶子在**新控制台**继续写日志 → 短命中间父场景 |
| `leaf.ps1` | 叶子：写自身 pid/creation 与每 100 ms 一行 tick，供「是否停止写入」判定 |

用法与替换占位（`__LEAFLOG__` / `__PROBES__`）见 `scripts/run-gates-r3.ps1`。
