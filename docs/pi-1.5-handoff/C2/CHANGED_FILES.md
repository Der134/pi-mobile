# C2 变更文件清单

**FACT**：本轮的持久交接只在本目录；不提交 git、不改共享 App、公共引擎资产或桌面 `.pi` 配置。已存在的 `logs-attempt1/` 为失败的首次尝试，保留未覆盖。依据：开工和收尾仓库状态记录。

| 交付 | 用途 |
|---|---|
| `REPORT.md`、`README.md` | 能力矩阵、失败边界、关闭条件及重跑方法 |
| `INPUTS.json`、`INPUTS_EXTRA.json`、`SHA256.json` | 全长输入哈希和本目录文件清单；大量 App 与 npm 文件的逐项哈希位于 `logs/` |
| `test-fixture.patch` | W4 两个测试探针的 schema 修正，可用于独立副本；不是产品修复 |
| `setup.py`、`prepare-runtime.py`、`run-host.py`、`lens-probe.mjs`、`wasm-probe.mjs`、`build-test-patch.py`、`device-check.py` | 隔离基线、依赖复制、真实主机 RPC、WASM、测试补丁和 ADB 诊断脚本 |
| `logs/host-run*/` | 两次主机原始帧、faux 脚本、样本前后和差异 |
| `logs/` 其余文件、`logs-attempt1/` | 补丁检查、输入散列、设备诊断、WASM 结果及初次错误 |

**UNKNOWN**：没有产品适配补丁或 Android 安装产物；关闭条件及原因见 `REPORT.md`。
