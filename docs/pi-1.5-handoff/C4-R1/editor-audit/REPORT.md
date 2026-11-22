# 已安装 VS Code JSON 语言服务实际核验

**FACT**：本轮调用宿主已安装 VS Code `1.144.1`、commit `261c84cb1eddf11235f9e2c921425e9663fbe556` 的真实 JSON 语言服务器 `jsonServerMain.js --stdio`，使用 JSON-RPC 的 initialize/didOpen/hover/completion 及该版本实际支持的 `json/validate`，没有新建编辑器或安装库。版本与 commit 回读安装目录 package/product.json，服务器 SHA256 为 `b5425799cbb01710aa2f1ca48fd215d16e9c0d0d6f86447e2faeeaf5582d61e6`；运行命令、Node 版本/hash、product/package hash 见 `EXECUTION.json`。

**FACT**：固定 schema 来自 `C1-R5/consumers/sources/official/models.schema.json`，SHA256 为 `c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75`。隔离假 models 样本以 `$schema` 的 file URI 关联该原文件，样本 SHA256 为 `cb0717c4e54be2688cbc5a3d0bd94ad5b98f913dee90a74289f0d0592efcba91`。全部 schema 请求交由本协议客户端处理，只允许这个本地固定文件 URI（Windows 驱动盘大小写归一）；最终服务请求该文件两次，没有其他 URI 请求，也未出网。原始请求/响应逐条见 `raw-protocol.jsonl`；schema 未修改。

**FACT**：44 个原路径逐一覆盖，跟随 ref 后实际展开为 71 个实例键路径。71/71 hover 返回对象且 `contents:[""]`，所以是“空说明”，不是 `null`，也不是“有说明”。71/71 在空键补全样本中命中目标键，但目标 completion item 的 `documentation` 均为空串。原始各结果见 `RESULT.json`；便于合并的每路径摘要见 `FIELD-44-OBSERVED.json`。

**FACT**：30/71 的值补全返回非空结构候选。实际例子：`input` 给 `text/image`，`$var` 给 `thinking.enabled/thinking.effort/thinking.budget`，`omitWhenOff` 给 true/false，ThinkingLevelMap 各档位给 null。这些候选是枚举、类型和联合类型的结构提示；它们不构成字段语义描述。其余 41 个值位置返回空补全列表，只能解释为本样本及该位置的实际输出，不能从空列表推断 schema 不含约束。来源：`RESULT.json` 的 valueCompletionResult。

**FACT**：9 个带 description 的对照 hover 正常返回说明：provider.name、ModelCost.input、ModelInputLimits.maxRequestBytes、images.resize、promptCache、samplingParamsByThinkingLevel、thinkingLevelMap、provider.compat、compat.supportsStore。`inputLimits/cost` 的 ref 自身无描述时 hover 仍为空；有说明子字段不自动填到父键。promptCache 的父说明、samplingParamsByThinkingLevel 的父说明、thinkingLevelMap 的父说明，也没有自动继承为 short/long 或各档位键的说明。来源：`RESULT.json:controls` 与对应 44 行实际 hover。

**FACT**：最终同一假 models 样本的 `json/validate` 返回 `[]`；用于补全的各独立样本只把一个目标键改为 `""`，目的是请求该位置的真实键补全，不将这些改名样本称为合法配置。所有样本保存在 `fixtures.zip`，归档 testzip 通过；最终进程退出 0，任务专属系统 TEMP 根已删除，执行记录见 `EXECUTION.json`。

**INFERENCE**：这证明固定上游资产的这些缺直接描述路径，在本机安装的实际语言服务中仍有说明限制，同时一部分结构候选可用；它不证明 44 个 App 页面错误。App 供应商表单不消费此 schema，外部语言服务不能代替手机/平板页面证据。依据：本轮真实协议与 `../consumer-audit/REPORT.md`；如果最终 App 新增 schema 绑定或另一个受支持编辑器有不同回退行为，应按那个消费者重判。

**UNKNOWN**：本子任务没有通过 VS Code GUI 触发悬浮/补全面板，也没有对手机/平板输入。要判定 GUI 最终显示的内容，需要同 schema/样本、安装版本及实际 GUI 截图；本轮原始语言服务结果不能冒称该截图。没有修改 App、上游 schema、生成文档或用户配置，没有增加产品测试。

运行步骤：

1. 执行 `python F:\workspace\pi-mobile\docs\pi-1.5-handoff\C4-R1\editor-audit\replay.py`，核对 schema/服务器仍匹配本记录 SHA。
2. 查看 stdout 的 rows=44、instancePaths=71、denied=[]、tempDeleted=true；查看 `EXECUTION.json` 的 exitCode=0、fixtureArchiveValid=true。
3. 执行同目录 `summarize.py`，核对 `RESULT.json` 的 71 个空说明、71 个目标键命中及 30 个值候选列表；每条原始响应保留在 raw-protocol。

**FACT（客户端适配记录）**：首次语法拼写错误发生在进程启动前。启动后的尝试原始输出保存在 attempt1–attempt6；目录不代表产品版本。attempt1 为客户端样本构造覆盖了正例 name，未发 hover；attempt2 为客户端未兼容 `vscode/content` 数组参数；attempt3 在成功获得首项 hover/completion 后请求了本版未处理的 completionItem/resolve（-32601）；attempt4 的原始结果已覆盖全量，但摘要把 `[""]` 误列为有内容；attempt5 已修正空说明分类并完整覆盖；attempt6 为探测 advertised diagnosticProvider 时收到 textDocument/diagnostic 的 -32601。本轮回源服务器实现后改用其注册的 `json/validate`，最终完整重跑成功。上述均为客户端兼容/摘要错误，不归因于 schema 或 App；attempt6 目录内沿留的 RESULT 是前次结果，不能与其失败 EXECUTION 绑定。最终根目录 RESULT/EXECUTION/raw-protocol 是同一次完整运行。每次已创建的任务 TEMP 均先归档再删除；无旧审批拒绝目录操作。

**INFERENCE（复盘）**：需要区分 null、`contents:[""]` 与非空说明，并回源实际服务器方法而不是仅凭 advertised capability 猜请求。本轮原始响应和失败尝试均保留，可由别人独立复核；无需修改项目永久规则。
