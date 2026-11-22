# C1-R3 配置范围

**FACT**：本轮SettingsManager产品和宿主测试字节未变，见FINAL-SOURCE-r3.json、SEVEN-FILES-VERIFY.json。沿用../C1-R2/SETTINGS-MANAGER.md、settings-manager-final-v2/与logs/settings-host-final-v2.command.json的真实应用SettingsManager.instance调用；它覆盖plain/BOM settings/models/mcp/自建假auth，未知键/headers/env/url、四枚举、codemode删键、项目只读哨兵、损坏拒写与恢复。已核对R2完整2955项，无需机械重跑。

**FACT**：本轮mcp-cli-r3为引擎真实runMcpCommand，8次局部调用；项目BOM文件读前后hash相同。它补CLI -l/未知选项/拼写建议/BOM add/remove，不作为App写回正确性的替代证据。固定官方schema generator实际运行，Models参考及四schema逐字节匹配；字段说明的边界见reference-r3/descriptions.json。

**UNKNOWN**：Android设置页面点击→SettingsManager→落盘→页面复读与恢复，仍由C3/W6负责。没有新增或改动C4责任产品文件。具体所有字段编辑器提示并未全部覆盖，coding-agent-115仍部分覆盖。
