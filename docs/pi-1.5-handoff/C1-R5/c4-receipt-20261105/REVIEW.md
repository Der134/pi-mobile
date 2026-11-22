# C4冻结回交接收：098／115保持部分

**FACT**：已回源C4-R1冻结清单SHA`da67a1213be8e1cd7df518143d25f512aff8880189f2718c9c82ea21f956a386`，其`files`中的366项大小与SHA全部匹配。两行原owner均为`C1 / C4`，状态仍FACT_PARTIAL；134行121／11／2及13行分组保持，未改原R5整表、清单或ZIP。来源：RECEIPT.json、INPUTS.json；只读复核入口verify_receipt.py。

| 原编号 | FACT：本次可接收的实际证据 | UNKNOWN：仍需判断／取得的材料 | 状态 |
|---|---|---|---|
| coding-agent-098 | 固定schema和生成文档中81个顶层provider/model/modelOverride/compat声明字段均有文档行；44条特殊路径映射为12独立行、30父行、2介绍，原指针全部保留；实际App页面不消费该schema的源码边界已绑定较新C3 | 对“每字段”的嵌套层级、父行/介绍是否满足本次支持目标作明确范围记录，或指定实际缺少说明的字段/文档行修复。候选App保存复读属于其实际配置功能尚未验证项，不能据此将生成文档本身判错 | FACT_PARTIAL |
| coding-agent-115 | 真实安装的VS Code JSON语言服务对44路径展开71实例：71个键悬停说明为空、71个目标键补全说明为空；30值位置有结构候选，9个带描述对照正常。这个消费者实际运行结果已收到，不再笼统说“尚无外部编辑器结果” | 明确缺说明节点在本次支持范围内如何处置：接受固定资产的精确说明边界，或指定应有说明的具体字段及同消费者修复结果。GUI像素仅在明确属于支持范围时追加，不能默认为新要求 | FACT_PARTIAL |

**FACT**：独立解析最终`editor-audit/raw-protocol.jsonl`，按请求ID回源80个hover和142个completion响应，结果内容与71实例及9对照记录对应；不是把`contents:[""]`对象非空当作有说明。服务器实际文件SHA、固定本地schema SHA均与执行记录一致，fixtures.zip CRC正常。最终fixture校验为空错误列表；本次没有再次启动语言服务或新增网络调用。来源：RECEIPT.json的editor、C4-R1/editor-audit/RESULT.json、EXECUTION.json和原始协议。

**INFERENCE（两行范围核准）**：接收上述本地运行、生成映射与真实消费者边界证据，不能据此接收“所有嵌套字段已有说明”或“44个App缺陷”的结论。依据是实际71处空说明、部分父行映射、App固定表单不消费该schema；支持目标的明确接受记录或指定字段修复可改变当前部分状态。这里没有新增移动编辑器、GUI字段或验证器需求，也没有代用户接受范围。

**FACT（最新组合绑定）**：已直接核对较新C3-R4/final-v2源码归档SHA`9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`及主APK SHA`c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`；11个配置/扩展UI消费者与C4实际检查的旧d008源码逐字节相同，25资产相同且与v2 APK内逐字节对应，APK CRC通过。没有覆盖新候选或重加R2。来源：RECEIPT.json.latestC3、C4-R1/checks/LATEST-V2-BINDING.json。

**FACT**：C4的analyze／logic／23项runtime记录对应旧d008源码，不能转称整份v2验证；本次C1没有重跑App检查或构建。v2更改的归并器行为属于C3，11个消费者相同只支持本次配置消费映射，不证明整包行为相同。来源：C4-R1/checks/RESULT.json、COMMANDS.json及三份原始stdout；C3新源身份另列于RECEIPT。

**FACT（设备边界）**：已目视C4平板`16-advanced.png`：空Anthropic表单显示固定Key占位和“Base URL覆盖（可留空）”。它来自正式1.4.4／pi1.3／asset12，不是本次候选；没有保存。候选安装原文为`INSTALL_FAILED_USER_RESTRICTED: Install canceled by user`，没有换入口重试。CLOSEOUT记录正式包SHA前后相同、输入法相同、debug不存在，未操作手机。设备页面／写回不得由宿主检查或旧正式截图代替。来源：C4-R1/tablet/REPORT.md、16-advanced-screen.json、debug-install.stdout/stderr、CLOSEOUT.json。

**FACT（独立C4遗留）**：已回读跨进程交错文件：初始placement=below→真实powerline进程提交above→App旧快照提交后回到below，`extensionUpdateLost=true`。它是C4原配置协调任务的真实红例，不新增为C1第135行，不挂到schema说明修复上，也不由C1改EngineService或伪造共同提交接口。原powerline适配包和相关补丁仅接收来源记录，未擅自并入C3运行资产。来源：C4-R1/main-task/raw/settings-race/race-result.json、INTERFACE-C3.md、PRODUCT-CHANGES.json。

**FACT（操作与清理）**：本接收只读原证据并写本目录，App/引擎/资产修改、检查、构建、设备、模型、GC和benchmark新执行均为0。没有创建临时根。C4 main-task的历史清理命令被自动审批审查在CreateProcess前拒绝，理由`blocked by policy`；本次未读取该临时目录或改用其他方式删除。来源：C4-R1/main-task/cleanup.json。接收脚本最初按数组读取对象型清单、猜错v2 APK文件名，均在本地核验阶段报错；已按实际`files`结构和真实文件名修正，不是产品反例。现有回源／范围规则足够，不新增永久规则。

**UNKNOWN**：两行均尚缺上述明确支持范围或具体字段修复结果；schema-001的九差异范围也不因接收C4而自动接受。未来只有对应真实结果或明确范围记录才更新原状态；本次仅登记新增证据。
