# schema-001：固定支持范围与实际消费者

**FACT 事实**：本轮回源固定 `f9a26365568127461c47a07a37dcb42c140a3ac5` 的 `@earendil-works/pi-schema@1.5.0`、W3 pi 1.5.0 资产、固定六包和 C3-R3 final-ui App 源码；没有执行已有 9 个反例，没有更改 App、引擎、库或旧报告。输入逐字节 SHA 见 `INPUTS.json`、`SCAN.json`；六包所读 904 个文本文件全部匹配原 `C1/w1-dependencies.json`，见 `SIX-INPUT-CHECK.json`。C3-R3 源用于识别既有消费者，不冒充正在执行的 C3-R4 最终源码。

**INFERENCE 推断（状态建议）**：`schema-001` 保持 `FACT_PARTIAL`、owner=C1。原变更的本地入口已有执行证据，固定支持边界也已查清；剩余是按下表接受支持范围，或明确要求修复哪些反例。这里给出处理建议，不把建议写成用户接受或规范全部通过。依据：原行 `C1-R4/followup-20261105-a1dca478/COVERAGE-ROWS.json` 的 requiredAssertionsVerbatim/remainingAssertions，以及下列固定源码和反例；新的支持范围接受记录或上游修复可改变此建议。

## 固定声明与真实差异

**FACT 事实**：固定 CHANGELOG 第 7 行声明 `compile/check/errors`、draft 2020-12/7、无 eval/Function 和可选 formats。固定 README 第 7–8 行写 2222/2223 core；第 178–186 行列已支持关键词及不支持 vocabulary 开关、content 断言、draft 2019-09 `$recursiveRef`；`types.ts:14–30` 将 draft 和 formats 暴露为编译选项。这里是固定上游范围，不是移动迁移新引入的缺陷。原件快照：`sources/official/packages/schema/{CHANGELOG.md,README.md,src/types.ts}`。

**FACT 事实**：`test/conformance.test.ts:9–22` 明列 9 个 known failures，33–42 行以 `it.fails` 表示已知反例；`C1-R4/evidence/conformance-official.json` 的 8426 条包含 check 与 errors 一致性及失败预期，不能称 8426 项规范通过。本轮保留完整原 schema、data、expected、actual、errors 于 `KNOWN-DIFFERENCES.json`，与续做原 result.json 的真实值逐项对应。

| 分类／编号 | FACT：真实输入与 expected → actual | FACT：固定来源 | INFERENCE：影响及可推翻条件 |
|---|---|---|---|
| 跨 draft／1 | 2020-12 根引用 2019-09 `ignore-prefixItems.json`；`[1,2,3]`；true → false（第 0 项被要求 string） | `KNOWN-DIFFERENCES.json results[0]`；conformance:15 | 混 draft 引用可错拒有效值；只有实际传入这种 schema 才触发，不能由单个 draft7 标记推断已触发。 |
| format 策略／2 | 自定义 meta-schema `format-assertion:false`，ipv4=`not-an-ipv4`；false → true | results[1]；conformance:12 | 该调用没有从 meta-schema 启用断言，会漏拒；移动工具入口另显式传 formats，不能直接照搬该 actual。 |
| format 策略／3 | 自定义 meta-schema `format-assertion:true`，同 invalid ipv4；false → true | results[2]；conformance:13 | 与上项一样需区分编译时 formats 与 meta-schema 控制；实际消费者选项或新结果可推翻影响判断。 |
| vocabulary／4 | meta-schema 无 validation vocabulary；`numberProperty:1` 低于 minimum10；true → false | results[3]；conformance:11 | 未遵从关闭 validation vocabulary，可错拒；需实际自定义元 schema 才能判定产品受影响。 |
| 可选 content／5 | contentMediaType=application/json，输入 `{:}`；false → true | results[4]；conformance:18 | 若调用者依赖内容语法校验，会漏拒；普通文本字段不是该反例。 |
| 可选 content／6 | contentEncoding=base64，输入 `eyJmb28iOi%iYmFyIn0K`；false → true | results[5]；conformance:19 | 若依赖 base64 断言，会漏拒；本轮不增加内容解析器。 |
| 可选 content／7 | contentMediaType+base64，`ezp9Cg==` 编码了无效 JSON；false → true | results[6]；conformance:20 | 字符串类型检查不等于解码后内容验证；需明确支持 content 才能要求此行为。 |
| 可选 content／8 | 同 schema，`{}` 是 JSON 文本但无效 base64；false → true | results[7]；conformance:21 | 与上项同一可选内容边界，不能把反向预期通过写为规范通过。 |
| 跨 draft／9 | draft7 根经 allOf 引用 2019-09 dependentRequired；`{"foo":"any value"}` 缺 bar；false → true | results[8]；conformance:16 | 混 draft 引用可漏拒无效值；`Resolver` 固定单次编译 draft，需真实此类外部 schema 才能判定产品受影响。 |

**FACT 事实**：`src/resolver.ts:36` 只依据 `options.draft` 选 7 或 2020-12，`src/compiler.ts:83–87` 将此 draft 保留在编译上下文；没有按每个被引用文档的 `$schema` 切换 draft。`compiler.ts:524–528` 将 content/vocabulary 放在注释关键词集合。来源为同目录完整源码快照；其 SHA 与原 tar 成员一致，见 `SCAN.json`。

## 消费与风险影响表

**FACT 事实**：下表所引 `O/`=`sources/official/packages/`，`N/`=`sources/six/node_modules/`，`A/`=`sources/app/app/lib/`。`SIX-KEYWORD-AUDIT.json` 记录逐包检索范围、文件数量和命中行；这是静态字面量清单，不证明所有动态运行输入。检索包含六包自己的 bundle，排除嵌套 node_modules；bundle 内嵌库的 `$ref` 实现命中不能当作真实工具 schema 使用反例。

| 消费者 | FACT：实际入口及选项 | INFERENCE：9 项限制的对应影响 | UNKNOWN：还缺的证据 |
|---|---|---|---|
| 移动 App 的工具调用 | `O/agent/src/agent-loop.ts:737` 调 `validateToolArguments`；`O/ai/src/utils/validation.ts:15` 编译 `{formats,coerce:true,unresolvedRefs:"reject"}`，59 行 parse 克隆后的工具参数 | 这是 pi-schema 的真实产品路径。formats 显式启用，故 format2/3 的无 formats actual 不能直接当作移动结果；自定义 vocabulary/content 不受支持；draft 默认2020-12，缺失外部 ref 在其位置拒绝 | 外部 MCP/扩展运行时提供的 schema 及其实际调用；不能断言从不使用。C3/W6 最终源码/APK/运行路径绑定另交。 |
| App models 配置与供应商页面 | `A/settings_manager.dart:304–311,338–362` 读写 models.json 的 baseUrl；引擎 `O/coding-agent/src/core/model-config.ts:5,134,193` 用 TypeBox `Compile/Check`，虽 pi-ai builders 产 JSON Schema 后桥接 | 该配置校验不是直接调用 pi-schema compile。不能将此处 TypeBox 的结果拿来关闭 pi-schema 9 项，也不能将9项默认算作 App 配置页错误 | 新 C4 入口/字段消费证据及最终冻结源码。所读72个 App lib 文件对关键字无命中只描述该输入集合。 |
| pi-web-access 0.46.0 | `N/pi-web-access/index.ts:3,1429–1454` TypeBox 参数并 registerTool；`mcp-tool-definitions.ts:8,120` 对工具输入另有 TypeBox Value.Check | 注册参数随普通工具走宿主 pi-schema；内部 Value.Check 是另一个校验器，必须区分。所读105文本文件无 contentMediaType/contentEncoding/$vocabulary 字面量 | 实际启用的远端工具输入 schema、用户配置和最终移动调用；静态检索不能证明运行时不可能出现。 |
| rpiv-ask-user-question 2.15.0 | `N/@juicesharp/rpiv-ask-user-question/tool/types.ts:1,40,57,87` TypeBox 问题/选项参数；`ask-user-question.ts:476–485` 注册 | 普通对象/数组/字符串工具参数有真实宿主路径；所读63文本文件无上述三个限制关键词字面量 | 最终用户配置或未来动态传入内容，不能从该固定源码证明永不使用。 |
| rpiv-todo 2.15.0 | `N/@juicesharp/rpiv-todo/tool/types.ts:2,101,123` TypeBox 参数；`todo.ts:72–79` 注册 | 与前项同属宿主工具参数路径；所读31文本文件无三个限制关键词字面量 | 最终组合运行证据归原owner；本轮不重跑已充分工具实验。 |
| pi-lens 4.4.8 | `N/pi-lens/dist/index.js:153825,153889,156699` 参数/注册；包内另有 draft7 规则 schema 与2020-12配置 schema（SCAN和SIX审计所列路径） | 两种 draft 文件并存不是跨 draft ref 反例。其工具参数经宿主校验；配置/规则文件的独立消费者不等于宿主 compile，不能混算 | 实际读取规则 schema 的编辑器/检查器和是否存在混 draft refs 运行输入；C2最终资产与消费者绑定。 |
| pi-powerline-footer 0.22.0 | `N/pi-powerline-footer/index.ts:2520,2623,3560` 命令/footer 注册；所读40文本文件的本检索未找到 pi-schema 直接入口或限制关键词 | 当前证据主要是 UI/命令消费，不能据此声称该包真实调用了任一反例 | 更广动态扩展输入及间接宿主调用，检索未找到不等于从不使用。 |
| pi-subagents 0.84.0 | `N/pi-subagents/src/extension/schemas.js:37–46` 接受 object-root 任意 outputSchema；`src/runs/shared/structured-output.js:143–151` 嵌入工具参数，157–164加载 TypeBox Compile，381–391另验证输出 | 存在用户给任意 schema 的真实入口；嵌入参数经宿主 pi-schema，之后 TypeBox验证是独立路径。不能宣称该包不受限制，不能拿 TypeBox结果替代 pi-schema 规范结果 | 实际用户/agent outputSchema 是否含9类输入；所读432文本文件无 contentMediaType/contentEncoding/$vocabulary 字面量，只能约束固定实现，不约束用户对象。 |

## 对应验收目标的处理建议

| 目标 | INFERENCE：建议 | 变更条件／可推翻依据 |
|---|---|---|
| 固定1.5.0移动迁移：原声明能力及既定支持范围 | 接受“draft7/2020-12单次编译语义、显式 formats、content为注释、无 vocabulary 切换及跨draft切换”的支持范围；保留9项真实差异清单；以已记录的实际工具/schema入口证据评价迁移 | 需明确范围接受记录后才建议修订行状态；本报告本身不作接受决定。若最终产品声明更宽或实际受支持schema依赖反例，则重新评估。 |
| 所有官方测试零规范差异／任意JSON Schema | 保持部分；明确9个反例所需能力，再向上游处理。当前代码与README不支持这个更宽目标 | 新版本修复且原输入 expected/actual真正一致才可关闭，`it.fails`退出0不满足。 |
| content解析或文档解析器 | 本轮不扩展；若以后明确要content断言，独立需求再定输入编码/大小/安全及失败契约 | 本轮没有相应授权；不通过添加解析器清空表格。 |
| 外部 MCP／subagents 任意schema | 记录具体schema、宿主编译选项及调用路径，按实际限制评估或解释错误 | 只有找到真实入口及反例才可判定产品缺陷；无运行输入仍 UNKNOWN。 |

**INFERENCE 推断（仅在要求修复上游限制时）**：固定包是 `@earendil-works/pi-schema@1.5.0`，应保留本包与 W3 `pi.tgz` 原 SHA，不悄改同名固定资产；将需要的反例逐项提交上游后，选择确切新版本/提交，重锁依赖、更新 pi.tgz/engine_manifest 的资产身份与 SHA，再复核 W4/C1/C2/C3 补丁组合。新版本号、新增依赖及体积目前 UNKNOWN，必须以实际补丁和锁文件判定，不能预编造。原 W3 pi.tgz SHA=`65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`；来源 `SCAN.json archives`、原 `C1-R4/ASSETS.json`。

**INFERENCE 推断（恢复与验证）**：未来改变运行包时，应保存改前 pi.tgz/manifest/配置迁移材料及对应 App 产物绑定，验证能恢复到改前固定候选；新增包的许可、依赖闭包和最终Android运行仍需重查。最小验证集合先是对应 results[n] 的真实 expected==actual，再是官方规范、原工具参数/类型/强转兼容与最终源码的专项/analyze/完整逻辑，设备路径由原队列执行。实际新补丁的路径/依赖变化可改变此集合；本轮没有补丁，不触发重建。

## 复跑与本轮计数

1. 只回源核准：在工作区根执行 `python -X utf8 docs/pi-1.5-handoff/C1-R5/schema001/audit.py`。它只读固定归档/清单，写本目录证据；核验904个六包文本文件与原清单，保留9项真实差异，不调用模型或测试。
2. 若实际支持范围改变，再按原 `C1-R4/followup-20261105-a1dca478/scripts/schema-boundaries.mjs` 的新系统临时副本入口复现对应反例；不重复使用已被拒绝清理的旧目录。

**FACT 事实**：本轮新增规范测试0、HTTP/GC0、模型/收费请求0、Dart检查0、产品修改0；复用的原规范与强转检查见 `C1-R4/evidence/conformance-official.json`、`coerce-official.json` 以及原R4报告。本轮只新增静态输入/源码/差异核验。源从归档流式读取并直接存本目录，没有建立临时根。文件清单与SHA见 `SHA256.json`。

**INFERENCE 推断（复盘）**：本轮重点是分开规范实际结果、固定上游范围与移动消费者影响；既有回源/不扩需求/逐字节规则已覆盖，无新增永久规则建议。若后续真实运行发现新的重复性失误，再按既有生命周期记录。
