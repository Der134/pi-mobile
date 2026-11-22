# 固定 models schema / 生成文档：44路径回源

**FACT**：本轮逐字节读取固定官方源码归档并复核44条原路径；schema与C1-R5归档副本一致。完整输入SHA见 INPUTS-SHA256.json；本脚本只产生本审计目录文件，不运行App/编辑器/设备、不修改固定资产。

**FACT**：固定提交 `f9a26365568127461c47a07a37dcb42c140a3ac5`；schema SHA256 `c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75`；models-configuration.md SHA256 `1eb60b0f1faad6f9fffd62ea257b545dbc983dbe4c5decc4803b1a241d604155`。

**FACT**：主分类为1 schema元字段、21对象/数组容器、4ref位置、18标量/联合字段。四个ref位置全部解析至本地定义；它们的定义自身无description，定义的部分子字段有description。类型/enum/const/约束是结构提示，不能冒充完整语义。来源 FIELD-44.json，sources/official/packages/coding-agent/scripts/generate-schemas.ts:68-105。

**FACT**：生成参考文档直接消费 TypeScript 的 ModelsJsonSchemas、ModelInputLimitsSchema、CompatSchemasByApi，并不解析序列化 models.schema.json 的$ref；它们共用源schema。生成器显式为 models、modelOverrides、inputLimits、compat 配置章节链接；description由当前字段原样取用；documentedObject仅在子字段存在description/default时展开，且不遍历patternProperties。来源 generate-references.ts:6-9,55-96,112-143。

**FACT**：provider/model/modelOverride/compat 顶层声明字段逐项与实际生成文档行核对，完整结果见 FULL-FIELD-COVERAGE.json；它与44条嵌套/容器/元字段检查分列。该文件的未列独立行项保留原名，未改上游资产。

**FACT**：生成文档的已有回退是章节介绍、父字段说明、类型/enum/默认值以及链接；没有运行时根据父description自动补子字段description的逻辑。源代码回退不能等同某外部编辑器的hover行为。models-configuration.md:7要求$schema关联以取得编辑器校验/补全，但没有指定编辑器名称/版本。

**INFERENCE**：部分空单元和省略子行属于固定上游说明范围限制，不能据此认定44个移动页面错误。依据是上述实际生成器与节点差异；若既有产品入口的批准需求与实测提示相违，可推翻。

**UNKNOWN**：外部schema-aware编辑器实际回退表现未验证；缺实际编辑器名称/版本、固定schema关联及hover/completion结果。App现有页面和原始JSON入口由并行消费者核验绑定；本源图谱不替代页面、写回复读或设备证据。

| 原序号 | 原路径 | 节点判据 | 生成文档实际结果 | 消费者结论 |
|---|---|---|---|---|
| 1 | `/properties/$schema` | FACT schema_meta；schema:10 | FACT metadata-intro；参考文档:7 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 2 | `/properties/providers` | FACT object_array_container；schema:13 | FACT section-intro；参考文档:11 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 3 | `/properties/providers/patternProperties/^.*$/properties/models` | FACT object_array_container；schema:62 | FACT exact-row；参考文档:23；父行:23 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 4 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides` | FACT object_array_container；schema:204 | FACT exact-row；参考文档:24；父行:24 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 5 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/input` | FACT object_array_container；schema:99 | FACT exact-row；参考文档:38；父行:38 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 6 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/inputLimits` | FACT ref_location；schema:111；已跟ref | FACT exact-row；参考文档:39；父行:39 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 7 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/cost` | FACT ref_location；schema:114；已跟ref | FACT exact-row；参考文档:40；父行:40 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 8 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/off` | FACT object_array_container；schema:143 | FACT parent-row-only；参考文档:无独立行；父行:55 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 9 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/minimal` | FACT object_array_container；schema:149 | FACT parent-row-only；参考文档:无独立行；父行:55 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 10 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/low` | FACT object_array_container；schema:155 | FACT parent-row-only；参考文档:无独立行；父行:55 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 11 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/medium` | FACT object_array_container；schema:161 | FACT parent-row-only；参考文档:无独立行；父行:55 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 12 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/high` | FACT object_array_container；schema:167 | FACT parent-row-only；参考文档:无独立行；父行:55 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 13 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/xhigh` | FACT object_array_container；schema:173 | FACT parent-row-only；参考文档:无独立行；父行:55 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 14 | `/properties/providers/patternProperties/^.*$/properties/models/items/properties/samplingParamsByThinkingLevel/properties/max` | FACT object_array_container；schema:179 | FACT parent-row-only；参考文档:无独立行；父行:55 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 15 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/input` | FACT object_array_container；schema:223 | FACT exact-row；参考文档:68；父行:68 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 16 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/inputLimits` | FACT ref_location；schema:232；已跟ref | FACT exact-row；参考文档:69；父行:69 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 17 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/cost` | FACT object_array_container；schema:235 | FACT exact-row；参考文档:70；父行:70 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 18 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/off` | FACT object_array_container；schema:316 | FACT parent-row-only；参考文档:无独立行；父行:85 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 19 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/minimal` | FACT object_array_container；schema:322 | FACT parent-row-only；参考文档:无独立行；父行:85 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 20 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/low` | FACT object_array_container；schema:328 | FACT parent-row-only；参考文档:无独立行；父行:85 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 21 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/medium` | FACT object_array_container；schema:334 | FACT parent-row-only；参考文档:无独立行；父行:85 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 22 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/high` | FACT object_array_container；schema:340 | FACT parent-row-only；参考文档:无独立行；父行:85 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 23 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/xhigh` | FACT object_array_container；schema:346 | FACT parent-row-only；参考文档:无独立行；父行:85 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 24 | `/properties/providers/patternProperties/^.*$/properties/modelOverrides/patternProperties/^.*$/properties/samplingParamsByThinkingLevel/properties/max` | FACT object_array_container；schema:352 | FACT parent-row-only；参考文档:无独立行；父行:85 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 25 | `/$defs/ModelInputLimits/properties/images` | FACT object_array_container；schema:455 | FACT exact-row；参考文档:96；父行:96 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 26 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/maxWidth` | FACT scalar_or_union_field；schema:461 | FACT exact-row；参考文档:98；父行:96 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 27 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/maxHeight` | FACT scalar_or_union_field；schema:465 | FACT exact-row；参考文档:99；父行:96 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 28 | `/$defs/ModelInputLimits/properties/images/properties/resize/properties/jpegQuality` | FACT scalar_or_union_field；schema:474 | FACT exact-row；参考文档:101；父行:96 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 29 | `/$defs/ModelPromptCache/properties/short` | FACT scalar_or_union_field；schema:499 | FACT parent-row-only；参考文档:无独立行；父行:51, 81 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 30 | `/$defs/ModelPromptCache/properties/long` | FACT scalar_or_union_field；schema:503 | FACT parent-row-only；参考文档:无独立行；父行:51, 81 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 31 | `/$defs/ProviderCompat/properties/chatTemplateKwargs/patternProperties/^.*$/anyOf/4/properties/$var` | FACT scalar_or_union_field；schema:632 | FACT parent-row-only；参考文档:无独立行；父行:124 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 32 | `/$defs/ProviderCompat/properties/chatTemplateKwargs/patternProperties/^.*$/anyOf/4/properties/omitWhenOff` | FACT scalar_or_union_field；schema:648 | FACT parent-row-only；参考文档:无独立行；父行:124 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 33 | `/$defs/ProviderCompat/properties/chatTemplateArgs/patternProperties/^.*$/anyOf/4/properties/$var` | FACT scalar_or_union_field；schema:681 | FACT parent-row-only；参考文档:无独立行；父行:125 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 34 | `/$defs/ProviderCompat/properties/chatTemplateArgs/patternProperties/^.*$/anyOf/4/properties/omitWhenOff` | FACT scalar_or_union_field；schema:697 | FACT parent-row-only；参考文档:无独立行；父行:125 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 35 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/provider` | FACT scalar_or_union_field；schema:1089 | FACT parent-row-only；参考文档:无独立行；父行:175 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 36 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/model` | FACT scalar_or_union_field；schema:1093 | FACT parent-row-only；参考文档:无独立行；父行:175 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 37 | `/$defs/ProviderCompat/properties/allowedFallbackModels/items/properties/cost` | FACT ref_location；schema:1097；已跟ref | FACT parent-row-only；参考文档:无独立行；父行:175 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 38 | `/$defs/ThinkingLevelMap/properties/off` | FACT scalar_or_union_field；schema:1138 | FACT parent-row-only；参考文档:无独立行；父行:37, 67 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 39 | `/$defs/ThinkingLevelMap/properties/minimal` | FACT scalar_or_union_field；schema:1148 | FACT parent-row-only；参考文档:无独立行；父行:37, 67 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 40 | `/$defs/ThinkingLevelMap/properties/low` | FACT scalar_or_union_field；schema:1158 | FACT parent-row-only；参考文档:无独立行；父行:37, 67 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 41 | `/$defs/ThinkingLevelMap/properties/medium` | FACT scalar_or_union_field；schema:1168 | FACT parent-row-only；参考文档:无独立行；父行:37, 67 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 42 | `/$defs/ThinkingLevelMap/properties/high` | FACT scalar_or_union_field；schema:1178 | FACT parent-row-only；参考文档:无独立行；父行:37, 67 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 43 | `/$defs/ThinkingLevelMap/properties/xhigh` | FACT scalar_or_union_field；schema:1188 | FACT parent-row-only；参考文档:无独立行；父行:37, 67 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |
| 44 | `/$defs/ThinkingLevelMap/properties/max` | FACT scalar_or_union_field；schema:1198 | FACT parent-row-only；参考文档:无独立行；父行:37, 67 | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |

**FACT**：完整每条节点、限制、ref链、父/使用位置说明、文档原行及说明见 FIELD-44.json；原编号两行与原状态见 TWO-ROWS.json，未修改C1表。

**INFERENCE（复盘）**：容器、ref、标量与文档生成器的展开条件要分别取证，现有AGENTS的回源/范围/实际消费者规则足够，无需新增永久规则。
