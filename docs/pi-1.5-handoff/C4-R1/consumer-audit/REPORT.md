# 现有配置消费者只读核对

**FACT**：本子任务只读共享源码与已归档 C3-R4 最终源码，不改产品、不操作设备、不读或复制用户 auth/models/mcp 文件；只写本目录证据。共享 PiPocket HEAD 为 `7182ed947b97aba909dd39858d0ac0455b53262f`。源码引用均以 `C3-R4/final/candidate-source.zip` 内成员为准，归档 SHA256 为 `d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e`。来源：`SOURCE-VERIFY.json`。

**FACT**：开始核对时 `docs/pi-1.5-handoff` 下没有 C4 既有交付目录；原 C4 提示词位于 `lead/W4-prompts-2026-11-05/C4.md`，要求 powerline/web-access 的移动适配。本目录是本轮子任务新输出，不把 C1-R5 的静态映射称为 C4 已完成产品实现。来源：本轮目录枚举、上述原提示词及 `C1-R5/CONSUMER-HANDOFF.md:16-25`。

| 消费者 | 已复核入口与数据 | schema/文档消费及边界 |
|---|---|---|
| App 供应商配置页面 | **FACT**：设置页“供应商凭证”→“供应商目录”进入 `ProviderCatalogPage`（`app/lib/settings_page.dart:1162-1169`）；表单控制器仅 key/baseUrl/extraEnv（`app/lib/ui/providers_page.dart:261-268`），保存走 `SettingsManager.saveProviderCredential`（:284-289）；key 提示来自 `ProviderSpec.keyHint`，Base URL 提示为固定文字“Base URL 覆盖（可留空）”，其余来自 `EnvField.label/hint`（:333-405）。 | **FACT**：没有从 models.schema 或生成文档读取描述的调用。`models.json` 仅 Base URL 经 SettingsManager 写 `providers.<id>.baseUrl`；凭证及 extraEnv 写 auth，不等于 schema 的 `providers.<id>.apiKey` 字段（`app/lib/settings_manager.dart:321-362`）。**INFERENCE**：这里没有可执行的 schema/ref 描述回退；若后续源码增加相关调用可推翻。 |
| App 默认模型选择 | **FACT**：设置页从 RPC `get_available_models` 取列表（`app/lib/settings_page.dart:209-214`），弹层选模型或手输 provider/modelId，保存 `settings.json.defaultProvider/defaultModel`（:764-804）；思考预算另写 `settings.json.thinkingBudgets`（:808-841）。 | **FACT**：这些不是编辑 `models.json.models[]`、`modelOverrides`、`compat` 或 `ThinkingLevelMap` 的入口。模型名称/类型回退来自 RPC Map 和 `model_picker.dart:28-67`，不是 schema description。 |
| 原始 models JSON 编辑入口 | **FACT**：此候选 72 个 lib Dart 成员未命中 models.schema、生成文档文件名、JSON 编辑器常见字面与 schema URI 关联模式；已人工回读设置页、供应商页及 SettingsManager，未见通用 models 原文读写接口。`SettingsManager._readModelsJson/_updateModels` 均私有（:304-312），`readMcpText` 是另一配置的内部读原文接口，不是 models 编辑页。 | **UNKNOWN**：未取得其他命名或其他版本的可进入原始 models JSON 编辑页；判定存在须给实际导航入口、源码调用及该版本页面证据。当前没有入口不能据上游“editors”自行新增。 |
| 既有扩展多行编辑对话框 | **FACT**：App 已处理扩展 `EditorRequest`，实作为普通多行 `_input`，由扩展提供 title/prefill，并把文本回给扩展（`app/lib/extension_ui.dart:54-60,157-158`；`app/lib/extension_ui_host.dart:116-143`）。 | **FACT**：这个通用文本对话框没有 schema 字段、models 文件绑定或提示回退调用，不能将其等同于已支持 models.schema 的原始 JSON 编辑器。是否由某扩展另行提供模型配置工作流需该扩展实际入口证据；本次读源未证明这种绑定。 |
| 外部 schema-aware 编辑器 | **UNKNOWN**：本子任务未操作外部编辑器，未测任何 hover/completion。 | **UNKNOWN**：需要名称、版本、固定 schema URI/哈希、样例文件及指针，并实测同消费者 ref/父级/子字段说明回退。源码存在描述不等于某编辑器显示描述。 |

**FACT**：上述 App 供应商表单和默认模型选择的 schema/生成文档版本为“不消费”；这与引擎资产可能携带这些文件不同。`SOURCE-VERIFY.json` 记录各源文件完整字节 SHA、行文本差异及四项零命中扫描。该零命中只是辅助定位，不据此宣称整个产品永远没有编辑器。

**FACT**：C3-R4 最终候选与共享源码的供应商页面、ConfigStore、providers、model_picker 只存在字节行尾差异，逐行相同。SettingsManager 相对共享版只在 `writeSettings` 使用 `mergeSettingsPatch` 并增加注释，使后续行号多一；本次关心的 models 保存代码一致。来源：`SOURCE-VERIFY.json:comparison`。

**FACT**：`SettingsManager` 的 models 修改先经 `ConfigStore` 读原对象，然后只增删该供应商 `baseUrl`；非空 provider 对象、其他 provider、`models`、`modelOverrides`、`compat` 等未在该分支删除（`app/lib/settings_manager.dart:304-312,340-362`）。`ConfigStore` 按文件排队读改写，坏 JSON 拒绝并留原文备份，写入走同目录临时文件与 rename（`app/lib/config_store.dart:12-63`）。本段是源码路径结论，不是本轮设备写回验证。

**INFERENCE**：截至本次读源，coding-agent-098/115 未出现可直接归为“44 个 App 提示错误”的证据；44 条中的 `providers` 容器被 Base URL 表单间接触达，其余没有该表单的独立字段控制。容器缺直接说明与现有具体字段提示不能混算。若最终实际页面暴露这些 schema 字段、明确契约要求显示相应说明且复现缺失，才形成 App 缺陷。

**UNKNOWN**：现有 Base URL 字段的实际设备布局、保存/复读，以及在缺 description 节点上的外部编辑器行为，本子任务无设备或编辑器执行证据；由主任务按队列补齐。只读审计未触发产品变化，未为此新增测试、未用历史 analyze/logic 冒称新通过。

复跑：从任意工作目录执行 `python F:\workspace\pi-mobile\docs\pi-1.5-handoff\C4-R1\consumer-audit\audit.py`。检查 stdout 中归档 SHA、72 个 lib 成员、四项扫描计数和 11 份源对照；查看 `SOURCE-EXCERPTS.json` 可按原行号回源。本脚本仅写本证据目录，不接触真实配置或临时目录。

**INFERENCE（复盘）**：这里可复用的防错点是把“schema 编辑器”“扩展普通文本对话框”“供应商凭证表单”分别绑定真实数据来源；现有 AGENTS 的消费者回源及范围纪律足够，不建议新增永久规则。
