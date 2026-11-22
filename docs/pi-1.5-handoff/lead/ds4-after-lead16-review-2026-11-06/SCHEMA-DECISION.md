# schema消费接口：leader实施决定

**FACT 事实｜状态**：选择下面的最小实施路线交DS4；当前**尚未实现或验收该接口**，不是宣称schema九项消费者已经修好。依据：DS4的P10、leader的[实际bundled CLI红例](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REGISTRY-MAIN-RED.json)、tool-definition-wrapper.js的两个字段投影，见SOURCE-DETAILS.json。

1. 给实际工具定义/执行工具增加可选的本地元数据字段`schemaDocuments`；值沿用现有compile选项`schemas`的URI→schema文档映射类型。它是本地校验元数据，不加入模型参数schema，不加入模型/provider请求，不新增App配置/UI/网络取schema。
2. 将该字段从Extension/SDK定义保留到AgentTool，兼顾ToolDefinition→AgentTool及反向重建。当前wrapper两个函数都只逐字段拷贝，不会保留任意新增字段；只改validateToolArguments不够。
3. validateToolArguments从这个工具读取schemaDocuments，并仅在显式提供时向compile传schemas。无该字段的工具完全保持现有formats/coerce/unresolvedRefs与WeakMap缓存行为。
4. 首版显式registry分支绕过现有仅按parameters对象缓存的WeakMap；不新增复杂多级缓存。用同一个parameters对象/两个不同registry、不同工具与registry变更验证无缓存串用。性能单列，后续无证据不另加缓存抽象。
5. 不新增模块级全局registerSchemaDocuments API。测试shim的第三参数只是实验，不能把它当成已打通的Agent调用接口。
6. 保持pi-ai显式传formats的既有策略。pi-schema README:89–103明示传formats选择检查，DS4观察到的默认差异不直接判为新产品缺陷；本次不全局放宽格式校验。原九项expected仍不变，新接口还须验证原1/2/3通过实际消费路径。
7. 动态MCP以目前pi的inputSchema→parameters转换为边界，不能从零匹配断言整个MCP协议不能承载任何元信息。本次不私造MCP字段、不自动远程下载meta；缺文档输入时按现有明确拒绝/支持范围报告。MCP/outputSchema的其他支持不随扩展接口自动升级。
8. 由DS4交源码/运行时窄增量和真正新bundle实验；DS5统一合并、更新来源说明、给改字节的引擎分配高于16的资产版本。旧16结果不串给新资产，最终App/设备门仍由DS5/DS6完成。

**INFERENCE 推断｜选择依据**：现有compile已接受本地文档映射；逐工具元数据可限定影响面，绕过显式registry缓存能直接避免错误共享。若源码中另有漏失投影、API类型不兼容或实际bundle仍不达，须修正这条实现链并保留红例，不能把范围改小凑通过。

**FACT 事实｜不关闭项**：当前九项包级与11项旧CLI范围继续分列；设备、真实外部授权、完整规范和动态MCP外部注册表没有因此通过。134行只定位既有schema-001，0–8是它的反例编号。
