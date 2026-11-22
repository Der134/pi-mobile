# ai-016：原变更范围核准

**FACT**：核准输入固定于官方提交 `f9a26365568127461c47a07a37dcb42c140a3ac5` 和 W3 pi 1.5.0 资产。原文位于 `sources/official/packages/ai/CHANGELOG.md:53`：修复的是四类已经有界的错误文本仍使被截取的全文存活，未声明整个错误或诊断对象具有总预算。本轮逐字节校验 32 个既有清单成员，核验 W3 `pi.tgz` SHA256 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`；逐一从归档读取 17 个源/实际发布成员，未进入历史临时根。来源：`INPUTS-SHA256.json`、`SOURCE-MEMBERS.json`、`verify_ai016.py`。

**FACT**：`ownedSlice` 为截取结果追加一字符再去掉，固定实现明确以此令 V8 复制片段。官方源码 `sources/official/packages/ai/src/utils/text.ts:42–49` 与实际资产 `sources/bundled-dist/utils/text.js:36–43` 均保留该实现。下表只核准被截短片段的持有关系；短文本未触发截短分支、任意引擎/V8版本或全部工作量不由单机样本保证。

## 四个真实调用入口

| 路径 | 固定实现与实际入口 | 已有执行及证据 | 关闭的准确范围 |
|---|---|---|---|
| 遥测错误状态 | **FACT**：`sources/official/packages/ai/src/telemetry.ts:192–196` / `sources/bundled-dist/telemetry.js:173–177`：最终错误状态经 `ownedSlice(...,0,500)`。实际候选 `createModels().fetchDeferred(...,{telemetry:span})` 经官方 `setup` 提供本地 provider 结果，调用的是候选模型及遥测入口，无外部 HTTP。 | **FACT**：官方测试 `sources/official/packages/ai/test/telemetry.test.ts:200–218` 保留遥测span、丢掉 4,000,004 字符 provider 结果；断言500字符及四轮GC后 used_heap_size 增量小于2,000,000。R4适配执行 `../../C1-R4/scripts/telemetry-official.mjs:334–358`，结果 `../../C1-R4/evidence/telemetry-official.json` 对应具名用例PASS。该记录是官方断言的一次性适配器执行，不是声称启动Vitest，也不是外部厂商验收。 | **INFERENCE**：该固定入口留下的500字符span消息不再维持整个4MB消息存活。依据为实际调用、GC断言和发布实现；相同版本同入口能显示该span仍持有源全文的反例可推翻。 |
| 截短供应商body | **FACT**：`sources/official/packages/ai/src/utils/error-body.ts:139–142` / `sources/bundled-dist/utils/error-body.js:120–123` 使用 `ownedSlice`；Mistral真实候选 `stream(...).result()` 的错误格式入口在 `sources/official/packages/ai/src/api/mistral-conversations.ts:267–273`，实际dist `api/mistral-conversations.js:136–143`。正文限4000字符，最终errorMessage含前缀及截短说明，限额不等于整个字符串长度。 | **FACT**：`../../C1-R4/scripts/provider-heap.mjs` 实际调用候选Mistral provider，fetch注入16MiB本地Response HTTP400（1次受控fetch调用，不是socket请求），最终保留4055字符errorMessage；四轮GC后heapUsed增量2,429,472、external增量1,799,305字节。原始：`../../C1-R4/evidence/provider-error-heap.json`。公共截取辅助函数另由官方6MB用例检查片段不保留原全文：`sources/official/packages/ai/test/error-body.test.ts:235–248`、`../../C1-R4/evidence/error-body-official.json`。 | **INFERENCE**：Mistral截短body和公共辅助函数的已执行样本符合片段独立要求。依据为实现、真实候选入口及存活样本；其他供应商未调用分支不能由此继承全部路径通过，同入口源全文仍被片段固定的反例可推翻。 |
| pi-messages诊断body | **FACT**：`sources/official/packages/ai/src/api/pi-messages.ts:124–126,141–159` / `sources/bundled-dist/api/pi-messages.js:38–61`：非JSON错误body被截为8192字符加省略号。实际入口为候选 `stream(model,...).result()` →HTTP400→`createPiMessagesResponseError`→`createErrorEvent`→`createAssistantMessageDiagnostic`。 | **FACT**：原R4 `../../C1-R4/scripts/error-heap-details.mjs` 保留实际details，16MiB受控Response，8193字符；原始 `../../C1-R4/evidence/error-heap-details-pi.json`。更强的真实回环HTTP链路由 `../../C1-R4/followup-20261105-a1dca478/scripts/diagnostic-lifetime.mjs` 运行，each mode 1KiB预热加16MiB响应，保留details时仅details的WeakRef存活；whole/none及leader独立回放见下表。 | **INFERENCE**：已截短的 `details.body` 自身独立，不会因它仍被保留而把该16MiB原文连带固定。依据为真实候选HTTP、WeakRef和内存采样；仅持有相同details仍使完整原文存活的可复现实例可推翻。 |
| Radius网关错误 | **FACT**：`sources/official/packages/ai/src/providers/radius-config.ts:76–92` / `sources/bundled-dist/providers/radius-config.js:47–57`，真实入口 `loadRadiusGatewayConfig` 在HTTP失败时以 `ownedSlice(...,0,512)`构建错误；前后缀使最终message大于512字符。 | **FACT**：`../../C1-R4/scripts/error-heap.mjs` 的radius模式实际调用候选入口，global fetch被本地16MiB Response HTTP400替换（1次受控fetch调用，无socket），保留错误message572字符。四轮GC后heapUsed增量2,362,736、external增量1,799,305字节；原始 `../../C1-R4/evidence/error-heap-radius.json`。 | **INFERENCE**：该固定截取入口的保留错误不再连带固定16MiB输入。依据为实现、候选真实函数和样本观察；同入口同条件的片段源全文保持反例可推翻。 |

## 完整错误、片段与丢引用后的释放

**FACT**：pi-messages把完整响应body用于 `Error.message`（`sources/official/packages/ai/src/api/pi-messages.ts:129–149`），又把原message放进最终助手 `errorMessage`（同文件:341–358）。通用诊断提取明确保存 `error.message` 和 `error.stack`（`sources/official/packages/ai/src/utils/diagnostics.ts:23–39`；实际dist `sources/bundled-dist/utils/diagnostics.js:9–22`）。所以调用者保留整个diagnostics与保留有界details是不同引用选择；完整字段仍大，不构成片段仍引用全文的证据。

**FACT**：以下均回读原始JSON并核验SHA，不新增HTTP/GC调用。heldDelta/releasedDelta是该进程 `heapUsed + external` 相对预热后基线的字节增量，不是RSS、峰值、诊断对象序列化大小或全局预算。来源：`../../C1-R4/followup-20261105-a1dca478/lifetime-{whole,details,none}/result.json`；leader独立来源 `../../lead/C1-R4-review/replay/lifetime-{whole,details,none}/result.json`，两者真实HTTP各6请求，均只是历史复用。

| 保留方式 | 续做held / released增量bytes | leader独立held / released增量bytes | WeakRef实际关系 |
|---|---:|---:|---|
| whole diagnostics | **FACT** 17,323,448 / 527,888 | **FACT** 17,326,720 / 531,216 | **FACT** 持有时result不可达，diagnostics/error/details可达；撤掉引用并8轮GC后四者均不可达 |
| details only | **FACT** 544,552 / 527,952 | **FACT** 542,656 / 528,608 | **FACT** 持有时只有details可达；撤掉后四者均不可达 |
| none | **FACT** 527,096 / 527,888 | **FACT** 527,744 / 528,536 | **FACT** 两个观测时点四者均不可达 |

**FACT**：whole样本 `diagnostic.error.message` 为16,777,233字符，stack为16,777,744字符，而 `details.body` 为8193字符，SHA为 `0cf1ed1f5e9350935938da4a6264aee9c8e6a1fad6da5df3db70df788f10e1d2`；撤掉调用者的whole引用后错误/诊断/details均不可达。来源：续做 `lifetime-whole/result.json`。这说明该样本的完整错误是调用者实际选择保留，并有实际释放观察；不据此承诺全部对象永无泄漏。

**FACT**：固定pi-messages对可解析JSON错误另保存 `details.error` 原对象，没有以 `truncateDiagnosticString`处理它（`sources/official/packages/ai/src/api/pi-messages.ts:147–157`）。因此本核准只针对原文所说的有界文本；不把全部诊断字段或全部供应商完整错误称为有界，也不将未测的大JSON错误当作已执行用例。

## 状态建议与可选预算契约

**INFERENCE（状态建议，不代用户拍板）**：按 `CHANGELOG.md:53` 的原范围，建议把ai-016从 `FACT_PARTIAL` 修订为 `FACT_LOCAL`，明确限定为“固定pi 1.5.0、四类已截短错误片段的独立持有关系已由已有实际入口与回源实现满足”。原134行的编号、原文、owner=C1均保留；四类有界路径有实际调用证据，完整错误的主动保留与最终释放已有更强证据。此建议没有把整个诊断预算默认为原关闭条件，也没有把全部平台/厂商或移动最终组合写成已验收。若原始变更另有要求完整diagnostics限额的权威契约，或四真实入口中出现片段固定原文的反例，应撤回此建议并保留红例。本子任务不改根整表，由主任务基于相同范围合并。

**UNKNOWN（单独可选契约）**：整个diagnostics是否需要预算、预算按字符/字节还是内存计、按字段还是整个数组计、保留多久、message/stack与parsed error细节如何兼容、界面/导出能否丢失这些信息，目前没有经核准的产品决定。判定所需材料是明确预算目标、错误及堆栈展示/导出的兼容约束、对应上游版本策略与验收反例；下一步由负责人核准这项独立契约，再决定是否需要上游补丁。它不作为已确认App缺陷，不默认截断、删stack、更换错误展示或修改固定引擎资产。

**FACT**：本轮App/引擎产品修改0，新HTTP0、新GC0、新Dart/analyze/完整逻辑0；只回源、核验清单并保存证据成员。未引入依赖、未访问真实凭证或设备、未建立临时目录、未触碰旧审批拒绝目录。来源：本子任务工具执行及输出脚本。无需最小产品补丁；若原入口真失败，后续先记录真实红例再实施最小修复。

## 复核与复跑入口

1. 本轮只读复核：`python docs/pi-1.5-handoff/C1-R5/ai016/verify_ai016.py`；核验已选32个原清单成员、W3完整资产SHA和17个成员SHA，不触发网络/GC。当前结果见 `CHECK-RESULT.json`。
2. 需要重新取运行证据时，以新系统临时根按 `../../C1-R4/REPRO.md` 固定原候选；不得去旧脚本所含历史临时路径。R4 `scripts/telemetry-official.mjs` 是含旧绝对导入的已归档适配器，必须由同版官方测试与原 `scripts/shim.mjs` / `scripts/adapt-official-v2.mjs` 流程在新根重新适配导入，不能直接执行旧绝对路径。
3. Provider/Radius原入口分别为 `../../C1-R4/scripts/provider-heap.mjs` 和 `scripts/error-heap.mjs radius`；需要 `node --expose-gc`、新根设置 `C1_ROOT`，以及独立新输出目录 `R4_ROOT/evidence`。Pi更强HTTP用例沿续做 `REPRO.md` 的原装配与 `scripts/diagnostic-lifetime.mjs whole|details|none`，其根定位以脚本位置为准，需照原说明重建engine/delivery位置，不能直接从交付目录运行。以上运行在本轮均未执行。

**INFERENCE（复盘）**：本案可复用教训是“已截短字段的独立性”“调用者主动保留完整错误”“丢引用后释放”“整个对象预算”应分别核准；现有AGENTS范围、回源、无证据不写PASS规则已足够，无需新增永久规则。依据为本报告四类源码与存活证据；若出现新型重复失误再复核是否需要立规。
