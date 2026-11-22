# coding-agent-098/115：44条缺直接description的消费者核对

**FACT**：原R4遍历给出44条缺直接`description`路径，本轮44条全部回到固定官方`models.schema.json`解析，编号及路径不删不合并。归档提交`f9a26365568127461c47a07a37dcb42c140a3ac5`，源文件逐字节保存为`sources/official/models.schema.json`；源、原44路径清单、C3归档及8份消费者源的SHA见`FIELD-44-INPUTS-SHA256.json`，逐路径数据见`FIELD-44.json`。

**FACT**：按节点形状主分类：元字段1、对象/数组容器21、ref位置4、标量/联合类型字段18；40条带type/enum/union等结构提示。主分类互斥只是便于核对：容器和ref同样可能是JSON配置可编辑位置，type/enum也不等于完整语义说明。这些计数不是44个产品缺陷或44项必需移动控件。来源：`FIELD-44.json:summary`及44条原始schema节点。

**FACT**：已读的实际移动供应商表单只建立key、baseUrl、extraEnv控制器（`sources/app/lib/ui/providers_page.dart:261–289`），控件及固定提示见:333–405。保存key/env写入auth.json，baseUrl写入models.json的providers容器（`sources/app/lib/settings_manager.dart:320–361`）。因此44条中只有providers容器在这个表单写入链上被间接触达，没有任何一条作为独立完整字段编辑器暴露在该表单。此结论不等于引擎不消费这些配置。

**FACT**：固定设置页通过RPC取得可用模型（`sources/app/lib/settings_page.dart:209–214`），默认模型选择只写settings的defaultProvider/defaultModel（:764–803）；思考预算编辑只写settings.thinkingBudgets（:808–841），它与models的ThinkingLevelMap不是同一配置。模型选择纯逻辑以id/provider/name/type分组、筛选（`sources/app/lib/model_picker.dart:28–66`），不从schema生成这些表单。来源为上述已归档源；本轮未以设备表现代替源码结论。

**FACT**：C3-R3 `final-ui/candidate-source.zip`中72个lib Dart成员按`EDITOR-SCAN.json`记录的schema/editor字面模式检索0命中；该扫描只是辅助定位。**UNKNOWN**：是否存在其他命名或其他版本的通用JSON/schema-aware消费者、它如何展示ref目标说明、C3-R4最终源码/APK是否改变本边界，仍缺对应实际入口、版本及最终清单。后续由原C4回源其最终消费者并留截图/字段写回证据，不能由0命中断言整个产品永远不存在编辑器，也不能据此新增编辑器。

## ref目标及现有说明回退材料

**FACT**：4个缺直接描述的ref全部可解析，分别指向ModelInputLimits两处、ModelCost两处；这两个目标自身也无description，不能说“跟ref就能取得目标自身说明”。它们仍有类型/约束和部分带描述的子字段，具体如下。外部编辑器是否显示父级或子级说明必须实测，不由schema结构推定。

| 原44序号 | ref/目标来源 | 目标约束与子字段说明 |
|---|---|---|
| 6 | **FACT** `/$defs/ModelInputLimits`，schema:447，目标description为空 | **FACT** type=object；带直接描述子字段：maxRequestBytes；无直接描述子字段：images；完整子约束及行号见JSON同序号refTarget |
| 7 | **FACT** `/$defs/ModelCost`，schema:384，目标description为空 | **FACT** type=object；带直接描述子字段：input, output, cacheRead, cacheWrite, tiers；无直接描述子字段：无；完整子约束及行号见JSON同序号refTarget |
| 16 | **FACT** `/$defs/ModelInputLimits`，schema:447，目标description为空 | **FACT** type=object；带直接描述子字段：maxRequestBytes；无直接描述子字段：images；完整子约束及行号见JSON同序号refTarget |
| 37 | **FACT** `/$defs/ModelCost`，schema:384，目标description为空 | **FACT** type=object；带直接描述子字段：input, output, cacheRead, cacheWrite, tiers；无直接描述子字段：无；完整子约束及行号见JSON同序号refTarget |

**FACT**：部分叶子语义由实际使用位置或父节点说明提供：ModelPromptCache的short/long在promptCache使用位置说明秒数与short/long保留层；ThinkingLevelMap的使用位置说明null表示不支持、各级映射及默认行为；chatTemplateKwargs/Args父节点说明`$var`的三种值；allowedFallbackModels的items说明fallback用途。它们的叶节点本身仍缺直接description。来源：`FIELD-44.json`各条`definitionUsageDescriptions`/`ancestorDescriptions`（含精确schema行号）；不把父说明视为外部编辑器已经展示。

## 44路径逐项

**FACT**：下表“未暴露”只指上述已读供应商/固定设置表单的专属编辑控件；“外部未知”各条均需真实编辑器名/版本、schema绑定、隔离样本、hover/completion/validation结果。完整约束、ref目标、所有父级说明及来源行保留在JSON，表内缩写不改变原路径。

| # | 固定schema路径 | 节点角色与可回源约束 | 已核准移动表单/外部消费者 |
|---|---|---|
| 1 | `/properties/$schema` | **FACT** schema元字段；type="string"；schema:10 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 2 | `/properties/providers` | **FACT** 对象/数组容器；type="object"；schema:13 | **FACT** 容器间接写入；专属编辑未暴露；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 3 | `/properties/providers/patternProperties/^.*$/properties/models` | **FACT** 对象/数组容器；type="array"；schema:62 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 4 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides` | **FACT** 对象/数组容器；type="object"；schema:204 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 5 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/input` | **FACT** 对象/数组容器；type="array"; default=["text"]; items.enum=["text", "image"]；schema:99 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 6 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/inputLimits` | **FACT** ref位置；$ref=#/$defs/ModelInputLimits；schema:111 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 7 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/cost` | **FACT** ref位置；$ref=#/$defs/ModelCost；schema:114 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 8 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/off` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:143 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 9 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/minimal` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:149 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 10 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/low` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:155 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 11 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/medium` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:161 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 12 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/high` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:167 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 13 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/xhigh` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:173 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 14 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/max` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:179 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 15 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/input` | **FACT** 对象/数组容器；type="array"; items.enum=["text", "image"]；schema:223 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 16 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/inputLimits` | **FACT** ref位置；$ref=#/$defs/ModelInputLimits；schema:232 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 17 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/cost` | **FACT** 对象/数组容器；type="object"；schema:235 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 18 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/off` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:316 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 19 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/minimal` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:322 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 20 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/low` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:328 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 21 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/medium` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:334 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 22 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/high` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:340 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 23 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/xhigh` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:346 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 24 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/max` | **FACT** 对象/数组容器；type="object"；有父/使用位置说明；schema:352 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 25 | `/$defs/ModelInputLimits/properties/images` | **FACT** 对象/数组容器；type="object"；schema:455 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 26 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/maxWidth` | **FACT** 实际标量/联合字段；type="integer"; minimum=1；有父/使用位置说明；schema:461 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 27 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/maxHeight` | **FACT** 实际标量/联合字段；type="integer"; minimum=1；有父/使用位置说明；schema:465 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 28 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/jpegQuality` | **FACT** 实际标量/联合字段；type="integer"; minimum=1; maximum=100；有父/使用位置说明；schema:474 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 29 | `/$defs/ModelPromptCache/properties/short` | **FACT** 实际标量/联合字段；type="number"; exclusiveMinimum=0；有父/使用位置说明；schema:499 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 30 | `/$defs/ModelPromptCache/properties/long` | **FACT** 实际标量/联合字段；type="number"; exclusiveMinimum=0；有父/使用位置说明；schema:503 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 31 | `/$defs/ProviderCompat/properties/chatTemplateKwargs/patternProperties/^.*$/anyOf/4/properties/$var` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string","const":"thinking.enabled"},{"type":"string","const":"thinking.effort"},{"type":"string","const":"thinking.budget"}]；有父/使用位置说明；schema:632 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 32 | `/$defs/ProviderCompat/properties/chatTemplateKwargs/patternProperties/^.*$/anyOf/4/properties/omitWhenOff` | **FACT** 实际标量/联合字段；type="boolean"；有父/使用位置说明；schema:648 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 33 | `/$defs/ProviderCompat/properties/chatTemplateArgs/patternProperties/^.*$/anyOf/4/properties/$var` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string","const":"thinking.enabled"},{"type":"string","const":"thinking.effort"},{"type":"string","const":"thinking.budget"}]；有父/使用位置说明；schema:681 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 34 | `/$defs/ProviderCompat/properties/chatTemplateArgs/patternProperties/^.*$/anyOf/4/properties/omitWhenOff` | **FACT** 实际标量/联合字段；type="boolean"；有父/使用位置说明；schema:697 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 35 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/provider` | **FACT** 实际标量/联合字段；type="string"; minLength=1；有父/使用位置说明；schema:1089 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 36 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/model` | **FACT** 实际标量/联合字段；type="string"; minLength=1；有父/使用位置说明；schema:1093 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 37 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/cost` | **FACT** ref位置；$ref=#/$defs/ModelCost；有父/使用位置说明；schema:1097 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 38 | `/$defs/ThinkingLevelMap/properties/off` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string"},{"type":"null"}]；有父/使用位置说明；schema:1138 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 39 | `/$defs/ThinkingLevelMap/properties/minimal` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string"},{"type":"null"}]；有父/使用位置说明；schema:1148 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 40 | `/$defs/ThinkingLevelMap/properties/low` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string"},{"type":"null"}]；有父/使用位置说明；schema:1158 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 41 | `/$defs/ThinkingLevelMap/properties/medium` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string"},{"type":"null"}]；有父/使用位置说明；schema:1168 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 42 | `/$defs/ThinkingLevelMap/properties/high` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string"},{"type":"null"}]；有父/使用位置说明；schema:1178 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 43 | `/$defs/ThinkingLevelMap/properties/xhigh` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string"},{"type":"null"}]；有父/使用位置说明；schema:1188 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |
| 44 | `/$defs/ThinkingLevelMap/properties/max` | **FACT** 实际标量/联合字段；anyOf=[{"type":"string"},{"type":"null"}]；有父/使用位置说明；schema:1198 | **FACT** 未暴露专属编辑；**UNKNOWN** 外部未知，缺上述实际消费者证据 |

## 原owner与验收续接

**FACT**：本交付保留coding-agent-098/115的原C4消费者责任，未修改C1整表状态、App或引擎，也没有设备输入、schema编辑器开发、新依赖或新增App测试。范围和来源见`FIELD-44.json`；本轮为静态源核准，不冒充最终页面验收。

**INFERENCE**：建议098/115继续保持部分状态，余项缩为“原计划实际消费者的说明/约束展示与最终绑定”。依据为44节点的结构差别和已读固定表单范围；可由C4提供原有消费者的已同意验收要求及真实红例推翻。单纯description为空不足以认定App缺陷，也不足以强制新增每一个上游字段的GUI。

1. C4先绑定既有消费者最终源码/资产/主APK，确认已有原始JSON入口或外部编辑器；不存在的消费者只记范围，不扩建。
2. 用44条序号定位schema行，逐项观察本地description、ref目标、父/使用位置描述、类型/enum/范围限制是否被已有消费者展示。保存真实输入、截图和字段写回复读；不把可解析schema或生成文档作为页面通过。
3. 若确认属于已约定产品功能的缺陷，先保留红例再最小修复；配置仍走SettingsManager，假配置隔离，不读凭证或改只读项目配置。设备排队C3→C2→C4。
4. 将两行结果及44明细回交C1合并，未找到实际环境时逐条保留UNKNOWN所缺；不把本源图谱作为发布许可。

**FACT**：复核入口：`python docs/pi-1.5-handoff/C1-R5/consumers/field44.py`重新逐项解析、跟ref、校验归档成员并生成JSON，记录输入SHA；它不启动编辑器/设备或产品测试。`FIELD-44-OUTPUTS-SHA256.json`覆盖本子任务文件及源schema，不含自身。

**INFERENCE（复盘）**：本案只需沿用既有“证据回源、实际消费者、限制范围、不得扩需求”规则，无需新增永久规则；依据为容器/ref/真实字段必须分开判断的本轮44节点结果，后续真实消费者反例可修订处置。
