# C2-R3 使用说明

**FACT**：`REPORT.md` 是未完成的阶段性记录，入口失败与缺失验证不得视为 C2 通过。

**FACT**：`freeze_inputs.py` 核对历史清单和当前直接输入；`rebuild_baseline.py` 在系统临时目录新建稳定基线并写入新的 `baseline/`；`snapshot_baseline.py` 保存基线与最终逐文件哈希。重跑前须在全新交付目录使用脚本副本，避免覆盖当前证据；本轮临时副本已经清理。

**FACT**：`lsp_probe.cjs` 仅完成语法检查，待取得并校验 `typescript-language-server@5.3.0` 和 `typescript@5.9.3` 的完整离线包后，在新目录运行：

```powershell
node lsp_probe.cjs <verified-language-server-root> <verified-typescript-root> <new-output-directory>
```

**UNKNOWN**：该夹具对真实服务器的兼容性；需运行并回源验证完整 JSONL。它不代替 Android lens 测试。

**FACT**：`SHA256.json` 覆盖此目录各文件（不含自身）；逐项校验应重新计算文件长度和完整 SHA256。`preflight-001/` 是首次失败留下的空目录，清单只覆盖文件。
