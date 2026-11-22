# C4 coding-agent-098/115：44路径实际消费者处置

**FACT**：44条逐一沿用原编号和路径，包含1元字段、21容器、4引用、18标量/联合类型。原始节点、引用链、生成文档行和真实语言服务返回均保存在FIELD-44.json；分类不是App缺陷计数。

**FACT**：App现有供应商/默认模型表单不消费models.schema或生成文档。providers容器仅被Base URL写回间接触达；普通扩展多行对话框没有models/schema绑定。源码依据见consumer-audit/REPORT.md及逐行摘录。

**FACT**：已安装VS Code 1.144.1真实JSON语言服务在固定schema下展开71个实例路径；71个键悬停返回空说明，71个目标补全的说明也为空。带description的9个父/子对照正常显示说明；类型/枚举结构补全另计，不能当语义说明。语言服务原始返回见editor-audit/。未执行GUI悬停截图。

**FACT**：12条有生成文档独立行、30条仅有父行、2条由介绍或章节说明；81个provider/model/modelOverride/compat顶层声明字段均有文档行。生成物不能代替页面消费。

**FACT**：经C3→C2→C4明确交接，平板正式1.4.4/253、pi1.3.0/asset12的现有目录、空表单和Base URL固定提示已截图；未保存任何配置。独立debug安装返回INSTALL_FAILED_USER_RESTRICTED，未重试；正式包哈希、输入法和无debug包基线已复读并释放设备。见tablet/REPORT.md。

**UNKNOWN**：候选1.5.0页面写回/复读、手机与GUI编辑器截图仍未验证；正式旧包只读截图不能替代这些条件。

| 原序号 | schema路径 | 节点/文档 | 实际语言服务 | App处置 |
|---|---|---|---|---|
| 1 | `/properties/$schema` | **FACT** schema_meta；schema:10；metadata-intro | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 2 | `/properties/providers` | **FACT** object_array_container；schema:13；section-intro | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** Base URL间接触达容器；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 3 | `/properties/providers/patternProperties/^.*$/properties/models` | **FACT** object_array_container；schema:62；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 4 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides` | **FACT** object_array_container；schema:204；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 5 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/input` | **FACT** object_array_container；schema:99；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 6 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/inputLimits` | **FACT** ref_location；schema:111；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 7 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/cost` | **FACT** ref_location；schema:114；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 8 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/off` | **FACT** object_array_container；schema:143；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 9 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/minimal` | **FACT** object_array_container；schema:149；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 10 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/low` | **FACT** object_array_container；schema:155；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 11 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/medium` | **FACT** object_array_container；schema:161；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 12 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/high` | **FACT** object_array_container；schema:167；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 13 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/xhigh` | **FACT** object_array_container；schema:173；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 14 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/max` | **FACT** object_array_container；schema:179；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 15 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/input` | **FACT** object_array_container；schema:223；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 16 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/inputLimits` | **FACT** ref_location；schema:232；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 17 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/cost` | **FACT** object_array_container；schema:235；exact-row | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 18 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/off` | **FACT** object_array_container；schema:316；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 19 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/minimal` | **FACT** object_array_container；schema:322；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 20 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/low` | **FACT** object_array_container；schema:328；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 21 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/medium` | **FACT** object_array_container；schema:334；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 22 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/high` | **FACT** object_array_container；schema:340；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 23 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/xhigh` | **FACT** object_array_container；schema:346；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 24 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/max` | **FACT** object_array_container；schema:352；parent-row-only | **FACT** 1处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 25 | `/$defs/ModelInputLimits/properties/images` | **FACT** object_array_container；schema:455；exact-row | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 26 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/maxWidth` | **FACT** scalar_or_union_field；schema:461；exact-row | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 27 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/maxHeight` | **FACT** scalar_or_union_field；schema:465；exact-row | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 28 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/jpegQuality` | **FACT** scalar_or_union_field；schema:474；exact-row | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 29 | `/$defs/ModelPromptCache/properties/short` | **FACT** scalar_or_union_field；schema:499；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 30 | `/$defs/ModelPromptCache/properties/long` | **FACT** scalar_or_union_field；schema:503；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 31 | `/$defs/ProviderCompat/properties/chatTemplateKwargs/patternProperties/^.*$/anyOf/4/properties/$var` | **FACT** scalar_or_union_field；schema:632；parent-row-only | **FACT** 3处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 32 | `/$defs/ProviderCompat/properties/chatTemplateKwargs/patternProperties/^.*$/anyOf/4/properties/omitWhenOff` | **FACT** scalar_or_union_field；schema:648；parent-row-only | **FACT** 3处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 33 | `/$defs/ProviderCompat/properties/chatTemplateArgs/patternProperties/^.*$/anyOf/4/properties/$var` | **FACT** scalar_or_union_field；schema:681；parent-row-only | **FACT** 3处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 34 | `/$defs/ProviderCompat/properties/chatTemplateArgs/patternProperties/^.*$/anyOf/4/properties/omitWhenOff` | **FACT** scalar_or_union_field；schema:697；parent-row-only | **FACT** 3处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 35 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/provider` | **FACT** scalar_or_union_field；schema:1089；parent-row-only | **FACT** 3处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 36 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/model` | **FACT** scalar_or_union_field；schema:1093；parent-row-only | **FACT** 3处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 37 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/cost` | **FACT** ref_location；schema:1097；parent-row-only | **FACT** 3处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 38 | `/$defs/ThinkingLevelMap/properties/off` | **FACT** scalar_or_union_field；schema:1138；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 39 | `/$defs/ThinkingLevelMap/properties/minimal` | **FACT** scalar_or_union_field；schema:1148；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 40 | `/$defs/ThinkingLevelMap/properties/low` | **FACT** scalar_or_union_field；schema:1158；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 41 | `/$defs/ThinkingLevelMap/properties/medium` | **FACT** scalar_or_union_field；schema:1168；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 42 | `/$defs/ThinkingLevelMap/properties/high` | **FACT** scalar_or_union_field；schema:1178；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 43 | `/$defs/ThinkingLevelMap/properties/xhigh` | **FACT** scalar_or_union_field；schema:1188；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |
| 44 | `/$defs/ThinkingLevelMap/properties/max` | **FACT** scalar_or_union_field；schema:1198；parent-row-only | **FACT** 2处键悬停/目标补全说明为空；结构候选见JSON | **FACT** 未暴露该专属字段控件；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |

**INFERENCE**：当前证据支持把缺直接description视为逐节点的上游说明限制与现有产品支持边界；若找到已承诺的实际入口并复现缺失，应重新归为具体App缺陷。没有依照表格新建编辑器或GUI字段。
