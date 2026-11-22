# W0 独立审查：Pi 1.3.0 → 1.5.0

日期：2026-11-04。审查对象：[W0 原报告](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md)。

**FACT**：本次所审文件的 SHA-256 为 `93c0565eeb638f06beb011e15c56b6a45c7fdc0a1342dc0466e0a433a3ea7e80`。下文原报告行号均对应这个版本。本次保留原报告，只新增独立审查记录。

**INFERENCE**：收紧此前的验收判断：来源收集和版本锁可以作为 W3 输入；矩阵分类及探针规格存在四项需要补正的问题，不宜直接作为 W4 的完整验收清单。依据是下述逐项调用路径核查；若补充真实入口和相应断言，相关限制可解除。这里的 P2 表示需修正的交接文档问题，不表示已复现移动端运行故障。

## 1. 审查范围与已经复核的证据

**FACT**：本轮完成了全部 377 行的来源对账，以及关键移动端入口、上游调用路径和探针的针对性审查；没有逐条运行 377 项行为。来源重新取自官方固定提交、GitHub 发布接口和 npm registry，未仅凭 W0 的转述验收。

| FACT：检查对象 | 本轮结果 | 复核办法与边界 |
|---|---|---|
| 三个正式标签 | 1.3.0、1.4.0、1.5.0 的提交均与 W0 相符 | GitHub `git/matching-refs/tags/v1.` 目录与标签信息；检查区间内正式版本 |
| 六个 npm 包 | 16 条版本记录的 integrity 全部相符；schema 在该区间只有 1.5.0 | 读取六份完整版本目录；不是对全部安装包内容的验证 |
| 矩阵来源覆盖 | 377 行、377 个唯一编号、11 个包；遗漏顶层条目 0 | 从固定 changelog 的 1.4.0/1.5.0 节解析顶层条目，与报告的来源行起点逐项对账 |
| 原文一致性 | 377 行规范化后不一致 0 | 对照每行原文链接的起止行；按报告 §3 已声明的方式排除 fenced code，保留子项文本，合并排版空白、解码表格转义。此结果不验收影响分类 |
| 固定来源路径 | 报告引用的 42 个唯一仓库文件路径均可取回 | 目标提交 `f9a26365568127461c47a07a37dcb42c140a3ac5`，逐文件读取 |
| 历史 1.4.0 节 | 六包对应节与目标提交中保留的 1.4.0 节一致 | coding-agent、ai、agent、mcp、codemode、tui 的历史标签内容对照 |
| 1.4.0/1.5.0 发布正文 | UTF-8 正文哈希与 W0 相符；还原发布页绝对链接后，与 coding-agent 对应 changelog 节相同 | 本轮重新读取官方发布接口，不将可变发布页当作固定源码 |
| RPC 文档与实现 | 两份文档及 rpc-mode.ts、rpc-types.ts、rpc-client.ts 在 1.3.0 与 1.5.0 间逐字节相同 | 直接比较两提交内容；不代表其调用的引擎内部行为没有变化 |
| P-S 的核心强转样例 | 实际执行四条纯参数断言，退出 0 | 宿主 Node v24.21.0，官方 validation.ts + 核验 integrity 的 pi-schema@1.5.0；详见 §4 |

**FACT**：包级条目数为 coding-agent 138、ai 53、agent 3、mcp 3、codemode 1、schema 7、tui 23、durable 102、chord 32、env 3、telemetry 12，合计 377。重复 highlights 和跨包重复发布项按原报告的来源覆盖口径保留，不解释为 377 个互不重复的产品功能。

**FACT**：发布正文校验值分别为：1.4.0 `1cacb926fdc38f1b79262a8299c11a9c27342b2cda52c2de50f5ffb18d68acb7`；1.5.0 `b3fe61e08299fd12232f1df42626b294347450f9a42a2185b2717371dd344ce3`。来源：[官方 1.4.0 发布接口](https://api.github.com/repos/earendil-works/pi/releases/tags/v1.4.0)、[官方 1.5.0 发布接口](https://api.github.com/repos/earendil-works/pi/releases/tags/v1.5.0)。

**FACT**：本轮根仓库 HEAD 为 `69ec483749f2139a548b6e2de4df968ca04e81b9`，pipocket HEAD 为 `7182ed947b97aba909dd39858d0ac0455b53262f`；与 W0 记录一致。状态读取仍提示全局 ignore 文件不可访问，不能据此声称工作区干净。

## 2. 四项需要补正的问题

### R1（P2）：终端界面变更被标成移动端自动继承

**FACT**：原报告 [239 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:239)、[250 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:250)、[265 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:265) 将 coding-agent-008、019、034 归为 `M / 仅引擎继承 / P-M`；[324 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:324) 将 coding-agent-093 的超宽公式回退归为 `E / P-E/X`。

**FACT**：设备码登录的 Enter 操作位于上游 [login-dialog.ts](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/modes/interactive/components/login-dialog.ts#L171-L215)；模型模糊排序和名称显示位于交互终端的 [model-selector.ts](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/modes/interactive/components/model-selector.ts#L283-L334)；公式回退位于终端包的 [markdown.ts](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/tui/src/components/markdown.ts#L583-L595)。这些证据不能由 `core/exec.ts` 或模型目录检查替代。

**FACT**：移动端的 [model_picker.dart:51](F:/workspace/pi-mobile/pipocket/app/lib/model_picker.dart:51) 使用多词包含匹配，`filterModels` 保持输入顺序；[providers.dart:99](F:/workspace/pi-mobile/pipocket/app/lib/providers.dart:99) 明示相关交互式登录在 App 内不支持。更换引擎资产不会替换这些 Dart 实现。

**INFERENCE**：按原分类交接，worker 可能把终端修复当作移动端已获得的能力，或花时间运行无关的进程测试。应将上述终端行为归入终端边界检查；若移动端已有相似功能，另列其独立实现和回归依据。若后续发现具体扩展把相应能力接入移动端，则依据该入口重新评估。不要由本次纠错自行扩大为新增登录、搜索或公式界面需求。

补正及验收：

1. 分别修正四行的分类、移动端适用性、实际源码和探针；区分登录交互行为与可能由其他客户端消费的提供商选项。
2. 回扫其他终端行，尤其含 `/model`、键盘操作、终端启动提示、渲染的复合条目；不能仅按关键词分组。
3. 每项必须说明“哪段代码负责行为、移动端是否调用、何种证据可关闭”；只验证包能加载不得关闭界面行为。

### R2（P2）：直接调用 pi-ai 的破坏性变更没有对应扩展迁移检查

**FACT**：原报告 [405 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:405)至 407 行的 ai-031、032、033 全部标成 `M / 仅引擎继承 / P-M`。上游 [ai/CHANGELOG.md:73](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/CHANGELOG.md#L73-L75) 明确包含：`telemetryContext` 更名且无兼容别名、旧 user-agent 导入路径和函数删除、`resolveTranscriptTools` 参数与返回字段变更。

**FACT**：原报告 [P-M](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:128) 规定模型枚举与选择等检查；[P-O](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:133) 明列的直接消费包仅有 durable/chord/env/telemetry。两个规格都没有逐项要求检查上述 pi-ai 旧导入、旧参数或旧字段。

**INFERENCE**：引擎内部适配完成不能证明自装扩展的直接调用也兼容。若 W1 清单中存在消费者，原探针可能在扩展仍有导入错误或选项失效时被判完成。反证是 W1 对实际包及其相关依赖的搜索证明没有消费者，或实际消费者已完成相应导入、类型与行为验证。

补正及验收：

1. 将引擎内部行为与扩展直接调用分开；ai-032 内的默认请求头变化与删除导入入口也分开处理。
2. 给 W1 明确搜索项：`telemetryContext`、`pi-ai/utils/pi-user-agent`、`getPiUserAgent`、`resolveTranscriptTools`、`anchorsAdditions`；覆盖已安装包的实际入口和相关依赖，记录包名、版本、文件位置。
3. 有命中时，W4 按宿主加载和独立调用两条实际路径分别验证；类型检查不能替代 JavaScript 选项生效的断言。无命中时附搜索范围后标“不适用”，不凭猜测改所有扩展。

### R3（P2）：提供商探针缺少请求触发，且部分请求修复分配给了进程探针

**FACT**：原报告 [128 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:128) 的 P-M 限定“仅 get_available_models/set_model/set_thinking_level”，却要求判断工具声明、空输出、严格工具回退及错误重试。上游 [rpc-mode.ts:470](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/modes/rpc/rpc-mode.ts#L470-L499) 的相应原生分支读取模型快照或设置选项；模型请求有独立的 [prompt 分支](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/modes/rpc/rpc-mode.ts#L394-L407)。原探针没有指定这一步或等价的直接调用。

**FACT**：原报告 [318 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:318)的 coding-agent-087、[395 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:395)的 ai-021，都是 OpenCode DeepSeek 长缓存选项导致不支持参数的请求修复，却指向 `P-E/X`。P-E 检查扩展加载/交互，P-X 检查进程输出/取消，均未规定发送这类请求；P-M 也未列长缓存的具体输入。

**INFERENCE**：照原步骤运行，不能保证受控提供商收到待测请求，因而可能出现“没有实际测到却勾选通过”。此问题通过明确触发、确认命中目标适配器、检查捕获请求和调用次数即可消除；不能仅补一句“本地服务记录请求”。

补正及验收：

1. 将目录/选项检查与请求行为检查拆开；前者保留零推理，后者明确使用 RPC `prompt` 或目标 SDK 的具体调用。
2. 每个请求用例固定提供商、模型、协议、配置和输入。受控端点须至少收到一次符合协议的完整请求；收到零次即为“未触发”，不得通过。
3. 对长缓存修复明确使用相应 OpenCode/DeepSeek 模型与 `cacheRetention=long`，在捕获的请求中断言不出现不支持的 `prompt_cache_retention`。把两条重复来源关联到同一行为证据。
4. 严格工具回退、1308、413 等分别给出与相应适配器一致的响应序列、终止状态及预期调用次数。不能用 OpenAI 兼容服务替代所有提供商协议；必要时采用对应官方传输测试入口，并说明覆盖边界。
5. 使用隔离配置、假凭证、受控本地端点并限制外连；保存脱敏后的请求结构和计数。不得为补齐证据改用真实计费调用。
6. 回扫其他映射到 P-E/X 的提供商请求项，例如 ai-027、ai-028；按具体行为更正关联，不扩大应用代码改动范围。

### R4（P2）：分支摘要与普通压缩混用，当前探针没有触发分支摘要

**FACT**：原报告 [292 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:292)的 coding-agent-061、[326 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:326)的 coding-agent-095 分别涉及分支摘要的 thinking 与隐藏/失败内容处理，却都关联 P-H/H2/A。P-H 列出读取、fork、clone 等操作；[P-H2](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:125) 明确执行 `compact`。

**FACT**：移动端 [session_manager.dart:708](F:/workspace/pi-mobile/pipocket/app/lib/session_manager.dart:708) 的 `/tree` 是 `get_tree` 只读概览。上游 [rpc-mode.ts:611](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/modes/rpc/rpc-mode.ts#L611-L651) 的 fork/clone 调用 `runtimeHost.fork`，get_tree 只返回会话树；该命令分发文件没有 `navigate_tree`/`navigateTree` 命令。

**FACT**：实际分支摘要位于 [AgentSession.navigateTree](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/agent-session.ts#L4045-L4048)，在 `summarize=true`、有待摘要条目且未被扩展摘要替代时调用 [generateBranchSummary](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/agent-session.ts#L4134-L4150)。

**INFERENCE**：普通压缩通过不能关闭这两项分支摘要检查。当前原生移动端入口应标为不可达；若 W1 发现实际扩展调用导航摘要，则按该扩展或直接 SDK 路径单独测试。可推翻此判断的证据是明确的实际调用链，不能仅以命令都叫 `/tree` 为依据。

补正及验收：

1. 分开记录 compact 与 branch summary 的适用范围、触发入口和断言。
2. 需要验证分支摘要时，使用真实授权会话的临时副本，选择与当前 leaf 不同、存在可摘要历史的目标，调用 `navigateTree(targetId, {summarize: true})` 或已查明的实际扩展入口。
3. 断言确实发生分支摘要请求并得到对应摘要结果，再检查 thinking 选项及隐藏/失败内容是否被排除；不能仅断言树能读或 compact 成功。
4. 无实际消费者时保留“不适用及证据”；不因补正审计而新增移动端分支导航界面。

## 3. 下一步分工与完成条件

**INFERENCE**：W1 的扩展盘点和 W3 的固定资产核验可以继续，四项问题不影响已核对的版本定位。W4 的正式验收清单需先完成本次补正，并等待 W1 的实际消费证据、W3 的可运行目标；依据见 R1–R4。W3 能取包不等于 Android 已验证兼容。

**UNKNOWN**：实际扩展是否消费 R2/R4 的接口，仍缺 W1 的包、版本及调用位置；目标引擎在 Android 是否正常，仍缺 W3 的运行结果；真实会话、设备交互及后台行为仍缺相应 W4/W6 证据。W0 已明确其未运行动态探针，本轮不把这种已声明边界另算缺陷。

给 W0 的补正提示词（可直接复制）：

```text
你继续执行 W0，只修正审计文档。本轮不是引擎升级、应用实现或设备测试。

先读 F:/workspace/pi-mobile/AGENTS.md、PROJECT.md、TODO.md，以及：
1. docs/pi-1.3-to-1.5-audit-2026-11-04.md
2. docs/pi-1.3-to-1.5-audit-review-2026-11-04.md
根仓库与 pipocket 是独立仓库；保留其他 worker 和用户的所有既有改动。

依次执行：
1. 记录两个仓库 HEAD、状态，以及审计报告当前哈希。若与审查记录不同，先定位差异再应用意见。
   验证：不覆盖未知修改；每处修改均可映射到 R1–R4 或同类回扫结果。
2. 按 R1 回源核对四个示例，并回扫同类终端变更。修正族、适用性、源码和探针。
   验证：每项有实际行为所在文件；不能凭引擎升级宣称 Flutter 已继承终端界面。
3. 按 R2 为 pi-ai 直接消费者补充 W1 搜索清单与 W4 导入、类型、行为验证要求。
   验证：三项 Breaking Changes 均有消费者判定入口；未知消费者保持 UNKNOWN。
4. 按 R3 拆分模型目录检查与提供商请求检查，补充明确调用、协议、固定输入、捕获请求和计数断言；修正错误的 P-E/X 关联。
   验证：每个请求用例都有能够真正触发该实现的操作，零请求不能判通过。
5. 按 R4 拆分 compact 和分支摘要，写清实际移动端、SDK、扩展路径及不适用条件。
   验证：不能用 get_tree/fork/clone/compact 的结果关闭 navigateTree 分支摘要检查。
6. 回扫全部 377 行的“上游原文 → 行为实现 → 实际消费者 → 触发操作 → 断言”关联。
   对复合条目可增加子项，但保留原来源编号和覆盖口径；无证据处写 UNKNOWN，不编造调用链。
   验证：给出更正编号清单，未发生适用性验证的条目不标已验证。
7. 同步更新报告 §4 影响族、§5 最小交接、§6 探针和 §10 交接结论，避免只改矩阵不改执行步骤。
   验证：四处引用的探针名称、前置条件和责任人一致；只读审计继续与运行结果分开。
8. 重做来源/编号覆盖检查，并逐项人工检查改动的探针能否触发断言对象。
   验证：来源 377 项仍全覆盖；任何新增子项不冒充新增上游发布项；记录真实命令及退出码。
9. 输出 R1–R4 的回应表：接受/不接受、原始证据、改动编号、仍未知事项。
   不接受意见时提供反证。不要把原报告已披露的动态未验证改写成 PASS。
10. 核对最终改动范围、报告哈希与两个仓库状态；清理仅本轮创建的系统临时文件。
    不修改审查记录、应用代码、用户配置、只读功能书或既有证据；不安装/更新用户扩展、不构建、不计费调用、不操作设备、不提交。

所有实质陈述标 FACT / INFERENCE / ASSUMPTION / UNKNOWN，附来源或缺少的证据。
最终汇报只给：更正清单、检查结果、W1/W3/W4 可使用的交接结论及剩余 UNKNOWN。
```

## 4. 本轮实际运行的 P-S 核心样例

**FACT**：从官方 npm 取回 pi-schema@1.5.0，先核验 SHA-512 与 registry integrity，再仅将普通文件解入本轮系统临时目录；未运行安装脚本。宿主 Node 直接载入目标提交的 `packages/ai/src/utils/validation.ts`，而非完整 pi-ai 顶层入口。

```javascript
import assert from 'node:assert/strict';
import {validateToolArguments} from './packages/ai/src/utils/validation.ts';
const tool = {name:'probe_echo', description:'local echo', parameters:{
  type:'object', properties:{s:{type:'string'}, n:{type:'integer'},
    a:{type:'array',items:{type:'string'}}, b:{type:'boolean'}, optional:{type:'string'}},
  required:['s','n','a','b']
}};
const input = {s:null,n:'3.5',a:'x',b:'true',optional:null};
const call = args => validateToolArguments(tool, {type:'toolCall',id:'s',name:tool.name,arguments:args});
assert.deepEqual(call(input), {s:'null',n:3,a:['x'],b:true});
assert.deepEqual(input, {s:null,n:'3.5',a:'x',b:'true',optional:null});
assert.throws(() => call({}));
assert.throws(() => call({s:'x',n:'abc',a:[],b:true}));
```

**FACT**：上面按相同输入/断言整理显示；实际临时脚本为三个调用分别用了 s1/s2/s3。执行输出 `{"probe":"P-S source-level","value":{"s":"null","n":3,"a":["x"],"b":true},"assertions":4,"node":"v24.21.0"}`，退出码 0。源码：[validation.ts](https://github.com/earendil-works/pi/blob/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/src/utils/validation.ts)。

**UNKNOWN**：该运行不验证完整包入口、扩展加载、全部 TypeBox 差异或 Android。关闭这些未知项仍分别需要对应打包环境、实际扩展与设备证据。本轮没有运行全套应用检查、构建、完整引擎、真实模型或设备操作。

## 5. 审查过程复盘

**FACT**：本轮归一化检查曾将缩进代码块/列表排版当成差异，调整为报告已声明的摘录规则后，377 项全部一致；还曾用本机默认编码读取发布正文，造成哈希误差。明确 UTF-8 后，首次下载与官方重取内容相同，且与 W0 哈希一致。这些是审查脚本的问题，未列为 W0 缺陷。

**INFERENCE**：应复用的检查方法是分别验证来源覆盖、消费者适用性和探针触达性；数量正确不能代替后两项。既有 AGENTS §5.3 的回源验证与 §5.7 的事实分类已覆盖本轮教训，无需因一次文档审查增设新的永久规则。

**FACT**：收尾检查中，原报告 SHA-256 与审查前一致；排除本审查记录后，两仓库状态清单及 HEAD 均未变。本记录的 17 处本地文件/行号引用全部有效，检查退出 0。没有提交。

**FACT**：本轮创建的两个系统临时目录均已删除并复读 `Remaining=False`，最终两次清理均退出 0。首次跨执行权限清理遇访问拒绝，随后分别按创建时的权限清理成功；未更改目录权限或删除既有证据。
