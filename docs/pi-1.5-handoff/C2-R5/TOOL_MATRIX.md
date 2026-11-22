# Android 工具矩阵（未完成）

**FACT**：以下历史行回引 `../C2-R4/resume-20261105/TOOL_MATRIX.md` 和 `lens-engine3-events.stdout`；本轮两项失败见 `before-faux-events.jsonl`。历史观察限专用模拟器和手工夹具，不是产品部署或实体设备通过。

| 工具 | 当前证据及剩余判据 |
|---|---|
| pi_lens_activate_tools | **FACT**：本轮隔离模拟器返回激活列表，见 `matrix-device-events.jsonl`。**UNKNOWN**：最终组合和设备原始 RPC 待测。 |
| ast_grep_outline | **UNKNOWN**：候选 CLI 下真实输出及可检验结构待测。 |
| ast_grep_search | **FACT**：历史 R3 样本返回两处。**UNKNOWN**：最终部署及设备待测。 |
| ast_grep_replace | **UNKNOWN**：预览、写入及字节恢复分别待测。 |
| lsp_navigation | **FACT**：历史 R3 定义一处、引用三处；本轮隔离样本又返回一处定义，见 `lsp-before-recovery-events.jsonl`。**UNKNOWN**：最终部署及实体设备待测。 |
| lens_diagnostics | **FACT**：修前冷、热均未确认；修后热调用确认一文件并返回 TS2322，冷调用未确认，辅助扫描不完整；见 `lsp-before-recovery-events.jsonl`、`lsp-recovery-events.jsonl`。**UNKNOWN**：最终部署与设备原始 RPC 待测。 |
| lens_diagnostic_mark | **FACT**：模拟器根据实际已确认诊断动态生成身份，defer 与 suppress 均有工具返回，suppress 写入并恢复原文件字节；见 `lsp-recovery-events.jsonl`、`lsp-event-checks.json`。**UNKNOWN**：defer 会话状态、恢复后刷新、原始 RPC 帧及最终设备候选待测。 |
| symbol_search | **UNKNOWN**：受限项目根下冷索引初始、等待及最终结果待测。 |
| module_report | **FACT**：修改前真实调用初始化失败；修后在专用模拟器夹具返回 fresh 和一个导出符号，见 `before-faux-events.jsonl`、`after-faux-events.jsonl`。**UNKNOWN**：最终部署和实体设备待测。 |
| project_report | **UNKNOWN**：受限项目根下冷索引初始、等待及最终结果待测。 |
| read_symbol | **FACT**：修改前真实调用初始化失败；修后在专用模拟器夹具找到 alpha，见同上原始事件。**UNKNOWN**：最终部署和实体设备待测。 |
| read_enclosing | **UNKNOWN**：函数内部真实位置待测；函数外未找到不能作为通过。 |
| effective_config | **FACT**：历史 R3 返回配置。**UNKNOWN**：最终部署及设备待测。 |
