# C2-R4 Android 13 工具矩阵

**FACT**：测试对象为 API 36 x86_64 专用模拟器，经 arm64 转译运行隔离 debug APK。首轮（R1）以 HOME 为根目录、未配置 CLI；第三轮（R3）为独立项目、手工安装 CLI/LSP 和 lens Android 候选补丁。R4 扩展测试仅记录了激活，未继续完成。原始事件分别为 `lens-engine-events.stdout`、`lens-engine3-events.stdout`、`cleanup-final-events4.stdout`。下列状态均仅限上述夹具。

| 工具 | 实际观察 | 验收状态 |
|---|---|---|
| pi_lens_activate_tools | R1、R3、R4 实际返回激活列表 | **FACT** 夹具验证 |
| ast_grep_search | R1 缺 CLI；R3 返回 alpha(1)、alpha(2)，2 处 | **FACT** 候选夹具通过基本搜索 |
| ast_grep_replace | R1 预览和写入均因 CLI 缺失失败；R4 未执行到该项 | **UNKNOWN** 修复候选及回滚未验证 |
| ast_grep_outline | R1 缺 CLI；R4 未执行到该项 | **UNKNOWN** 修复候选未验证 |
| lsp_navigation | R1 无服务；R3 definition 1、references 3 | **FACT** 候选夹具成功；真实设备未知 |
| lens_diagnostics | R1 无服务；R3 返回 1 文件未确认，等待预算耗尽 | **UNKNOWN** 不可解释为零诊断；lens 诊断未通过 |
| lens_diagnostic_mark | 未实际调用，未取得 lens 真实诊断标识 | **UNKNOWN** defer/suppress 未验证 |
| symbol_search | R1 因根目录在 HOME 拒绝索引 | **UNKNOWN** 项目目录下未验证 |
| module_report | R1 tree-sitter 初始化失败 | **UNKNOWN** 候选未复测 |
| project_report | R1 索引尚未就绪 | **UNKNOWN** 候选未复测 |
| read_symbol | R1 tree-sitter 初始化失败 | **UNKNOWN** 候选未复测 |
| read_enclosing | R1 tree-sitter 初始化失败 | **UNKNOWN** 候选未复测 |
| effective_config | R1、R3 均返回配置 | **FACT** 夹具验证 |

**FACT**：独立的 EngineService Node 直连 LSP 探针收到 TS2322；这不等于 lens_diagnostics 已确认该诊断。见 `node-capture-protocol2.stdout`。
**UNKNOWN**：冷启动/故障注入、不可信项目、路径边界、完整写入与恢复、两台实体设备及最终集成均未验证。
