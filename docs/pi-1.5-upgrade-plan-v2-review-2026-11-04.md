# Pi 1.5 升级计划 v2：修改建议审查

日期：2026-11-04。审查对象：[第三方 v2](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md)。

**FACT**：用户在本轮明确答复“尚未确认，先按修改建议审查”。因此，本记录只评审建议，不执行其中的 worker 指令。v2 的“用户拍板”“显式授权”“取代 v1”均不能作为本轮执行依据。

**INFERENCE**：建议有条件吸收，但 v2 暂不具备直接派发条件。依据是下列 10 项可定位的问题；其中 6 项按 P1 优先修订，4 项按 P2 修订。这里的等级表示计划返修顺序，不表示已经发生线上事故。补齐各项关闭条件后，可重新判断是否可派发。

## 1. 审查输入与证据边界

| 输入 | FACT：本轮读取的 SHA256 | 用途 |
|---|---|---|
| [v2](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md) | `0551e9cd4bcf3075d472a3d4d13d0dd104fd0f4df5d867f69843c173ce06bd1d` | 被审查建议；271 行 |
| [v1](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-worker-plan-2026-11-04.md) | `effc70e70b91c9a87701406e3dc51e59eaa98054161357fc5c85944fb6af7ff9` | 原任务与 worker 分工对照 |
| [第三方原审查](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-worker-plan-review-2026-11-04.md) | `72289205d6612beab436cf7977a5ef835b41cf55c68bfb9d58d36cee819f0bcd` | 追查建议来源，不将其断言直接当作事实 |
| [W0 补正版](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md) | `e6ce837b0711fcfec33900e3fd3c3b8f49e0cc784444873dac3b5099a1c0ca4a` | 现有 377 项矩阵及探针规格 |
| [W0 最新复核](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-rereview-2026-11-04.md) | `5821fa058be0381891800d7c424a3dd721ba58c4f3ae0e3ac1d1e7ebf17d11c3` | 尚未关闭的两项补正 |

**FACT**：本轮通过 `Get-FileHash -Algorithm SHA256` 核对上述文件；本地代码检查时，根仓库 HEAD 为 `69ec483749f2139a548b6e2de4df968ca04e81b9`，应用仓库 HEAD 为 `7182ed947b97aba909dd39858d0ac0455b53262f`。以下行号绑定本轮文件版本。

**FACT**：本轮回读了相关应用代码、桌面已安装 pi 1.5.0 的公开包代码与文档，并查阅 Flutter、Android、AOSP 官方资料。未安装包、构建、调用模型、操作设备或执行回滚；这是一份计划审查，不是兼容性运行报告。

## 2. 必须返修的意见

### R1［P1］撤回未获确认的拍板记录，保留原始需求

**FACT**：[v2:3–14](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:3)将 O1–O6 全部写成用户决定；[v2:247](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:247)又把文档自身作为覆盖安装授权。用户本轮明确否认已经确认。原请求仍包含“主流文档解析器”“完整严谨提示词”以及按 ChatGPT / DeepSeek 特点分配工作。

**INFERENCE**：这些表述会让执行者误以为已获准改动真实设备、接受降级或取消模型分工。应整体改为“第三方提议／待确认”，包括只读范围、六包目标、重构边界、独立两次发布、装机、风险接受及模型分工；不能只修改表格标题而保留下游授权语句。只有用户后续明确确认相应事项，才能改变这个判断。

修订与验证：删除“已取代 v1”的生效声明；保留建议理由和影响；全文检索 O1–O6、已拍板、显式授权、默认、风险自担，逐处区分建议与决定。将 Office 可选、+5 MB 上限及许可证白名单标为选型提议，不能当成用户已经限定的范围。保留模型分配交付项，具体分配注明依据和适用条件。

### R2［P1］W4 无法仅靠 App 察觉引擎已丢弃的组件调用

**FACT**：[v2:113–114](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:113)要求只改 App、不改引擎和六包源码，同时在工厂函数形式的 `setWidget` 被丢弃时提示。已安装 [pi 1.5.0 包版本](F:/Pi/node_modules/@earendil-works/pi-coding-agent/package.json:3)对应的 [rpc-mode.js:123–136](F:/Pi/node_modules/@earendil-works/pi-coding-agent/dist/modes/rpc/rpc-mode.js:123)只对数组或 undefined 输出帧；工厂函数不产生这类帧。该文件 137–155 行的 footer/header/custom 也没有提供可直接渲染的组件帧。

**INFERENCE**：在这个实现边界内，App 无法逐次识别“刚刚丢弃了一个工厂组件”；单改 App 不能实现计划所写的运行时提示。除非能提供已存在的独立通知来源，否则只能做静态能力说明，或增加明确的数据来源。

修订与验证：将候选方案分清：① App 展示预先核验的包能力限制；② 扩展适配后输出可传输的文本/数据；③ 单列引擎通知或数据协议补丁及维护责任。不得把终端组件函数直接当作可传输对象。为选定方案指定触发来源、接收者、允许修改的文件和可见结果；没有来源的动态提示不能列为 W4 验收项。

### R3［P2］撤回“set_editor_text 只存不消费”的误报

**FACT**：[第三方原审查:169](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-worker-plan-review-2026-11-04.md:169)的断言被 [v2:113](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:113)沿用。实际链路为 [extension_ui.dart:133–143](F:/workspace/pi-mobile/pipocket/app/lib/extension_ui.dart:133)解析并广播、[engine_service.dart:1135–1137](F:/workspace/pi-mobile/pipocket/app/lib/engine_service.dart:1135)暴露事件流、[chat_page.dart:266–274](F:/workspace/pi-mobile/pipocket/app/lib/chat_page.dart:266)订阅并执行 `_input.text = r.text`。因此“没有消费代码”不成立。

**INFERENCE**：应将这一项改为现有行为回归，不能按“功能未实现”重复开发。已有消费者不等于所有页面生命周期都正确；若能复现消息未落到输入框，再按实际失败路径修复。

修订与验证：移除缺功能结论；验证聊天页已打开时的文本写入，以及实际使用路径涉及的页面切换/重新进入行为。区分 `set_editor_text` 与需要回执的 `editor` 对话框；只对证实的缺陷安排改码。

### R4［P1］PDF 原生实现没有分配负责人，纯 Dart 验收不能覆盖它

**FACT**：[v2:137](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:137)选用 Android `PdfRenderer`，但 [141–145 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:141)要求 W8 用纯 Dart 完成页数和页面渲染，所有权表只给 W8 `app/lib/docs/**`。[Android 官方接口](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer)使用文件描述符并提供打开页面、计页、关闭等原生操作；[Flutter 官方平台通道文档](https://docs.flutter.dev/platform-integration/platform-channels)说明了 Dart 与 Kotlin/Java 的接入方式。项目已有 [MainActivity.kt:145–168](F:/workspace/pi-mobile/pipocket/app/android/app/src/main/kotlin/com/pipocket/pipocket/MainActivity.kt:145)可供遵循的通道模式。

**INFERENCE**：按当前选型，W8 的允许改动和测试范围不足以交付 PDF 功能。除非 W7 换成经验证的其他实现，否则必须同时分配原生代码、Dart 接口和 Android 运行验证。页面能显示也不能自动证明已经完成用户所说的文档解析器接入。

修订与验证：先由 W7 区分页面显示、文字/表格提取、Office 内容及文档内图片四类能力，并给出解析器候选的官方依据；确认选型后，为 W8 补 Kotlin 适配与通道注册责任、Dart 接口和原生测试责任。纯 Dart 测试只验证可在该环境运行的逻辑；PDF 的真实文件打开、渲染、关闭与资源限制必须有 Android 证据。W9 按确定的格式矩阵验收，不以空白页面或纯文本成功代替图文内容成功。

### R5［P1］“六包可用”与“六包都有结论”不是同一个验收结果

**FACT**：[v2:20、48–53](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:48)把六包可用列为目标；但 [70–72 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:70)允许不可兼容、无界面或建议桌面使用，[123 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:123)只要求六包各有结论。75 行又将 subagents 归入可由 App 解决的四包，而 72 行仍将其列为需要验证的 T2/T3。

**INFERENCE**：审计完成可以包含失败结论，产品“六包可用”却不能由六条结论自动验收。纯展示包也未必有可供模型调用的工具，统一要求每包都满足工具调用不合适。应按各包的实际核心功能定义成功，只有用户接受具体降级后才据此缩小交付目标。

修订与验证：每包列出核心操作、可见结果、允许缺失的子功能、证据与状态；把“未验证”“明确不可用”“用户接受的降级可用”分开。pi-lens 的认证区间只能证明认证边界，不能替代实际失败证据；App 已有信息栏也不能直接证明 powerline 的核心行为等价。让 W5 的审计完成条件与 W6 的产品放行条件分别可判定。

### R6［P1］W1 安装未锁版本，且清理时间与项目规则冲突

**FACT**：[v2:91–92](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:91)使用 `pi install npm:<包>`，却要求“不升级包”，并把测试安装的清理延至 W6。[pi 包文档:12、31、37](F:/Pi/node_modules/@earendil-works/pi-coding-agent/docs/packages.md:12)提供了指定版本的包标识。[AGENTS.md:135–138](F:/workspace/pi-mobile/AGENTS.md:135)要求用户可见测试配置同轮清理和复读，v2 自己的 [196 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:196)也保留了这一规则。另据 [本地资产清单](F:/workspace/pi-mobile/pipocket/app/assets/engine/engine_manifest.json:1)，仓库中的引擎仍为 1.3.0；W1 手机测试与 W2 并行时不能预设已经安装 1.5.0。

**INFERENCE**：不带版本的安装不能保证检验的是表中六个版本；在旧引擎上的设备结果也不能证明目标引擎兼容。延至 W6 清理会让中间阶段留下用户可见测试配置。只有明确锁定实际环境并完成同轮恢复，才能关闭这些问题。

修订与验证：W1 先做只读清单和隔离桌面检查；安装时使用确认后的精确包版本，记录包来源/完整性、实际 pi 版本、设备/App 版本和资产哈希。目标 Android 1.5.0 验证依赖目标资产已就绪。真实设备写入须有用户授权；每次测试保存配置基线，同轮只删除本轮测试新增项、恢复被改动项并复读，不删除用户原有包。不要把覆盖安装 APK 的许可自动扩大为安装扩展或计费调用的许可。

### R7［P1］保留旧 APK 不等于已经有可用回滚方案

**FACT**：[v2:218–222](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:218)多处以回装旧 APK、覆盖回旧版作为恢复办法。[Android 版本规则](https://developer.android.com/studio/publish/versioning)明确限制安装更低的 versionCode；[AOSP adb 手册](https://android.googlesource.com/platform/packages/modules/adb/+/ef5ecc5ae3b084748ee82fa322a23239e864cba8/docs/user/adb.1.md)也将 `install -d` 的降版许可限定于可调试包。本项目的 [verify-release.py:50–51](F:/workspace/pi-mobile/pipocket/tools/verify-release.py:50)则要求正式包不可调试。

**INFERENCE**：不能把普通正式设备上直接覆盖安装旧包写成已成立的回滚路径；即便包能安装，也未证明旧引擎能读取更新后的资产状态、会话和配置。只有完成实际恢复演练，才能把回滚写成可用。

修订与验证：先定义应用、引擎资产、用户数据分别怎样恢复。可评估同签名且 versionCode 继续递增的恢复包，但仍须验证资产选择与数据兼容；或者给出其他经验证的恢复方法。不要默认卸载重装，因为这会改变数据保留条件。用授权数据副本验证失败后的启动、旧会话、设置、工作区和扩展状态，记录适用条件；正式装机前补齐该证据。

### R8［P2］W0 最新复核未纳入输入，剩余问题可能被错误关闭

**FACT**：[v2:35–36](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:35)绑定 e6ce… 审计并写 R1–R4 已并入，但未列入 [W0 最新复核](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-rereview-2026-11-04.md:22)。该复核仍保留总请求数前提和 transcript.ts 引用两项补正；当前审计 [166–167 行](F:/workspace/pi-mobile/docs/pi-1.3-to-1.5-audit-2026-11-04.md:166)确实仍写固定总数 3。v2 的 [84 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:84)列出的待运行探针也未列 P-D、P-Q、P-B。

**INFERENCE**：继续消费已有矩阵是合理的，但不能把冻结文件哈希当作所有审查意见都已关闭的证明；否则执行者可能用缺少前提的请求计数判断正确实现失败。补齐剩余意见及探针负责人后即可继续，不需要重做 377 项矩阵。

修订与验证：把最新复核加入必读输入，继承其两项最小补正和关闭条件；修订后重新绑定报告哈希。全部探针逐项列负责人、前置输入、运行入口与证据状态，覆盖 P-D/P-Q/P-B。凡引用“已跑样例”，明确是哪份运行记录、哪种环境，不能由源码检查推成运行通过。

### R9［P2］worker 编号、依赖和文件所有权存在交接冲突

**FACT**：[v1:22–24](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-worker-plan-2026-11-04.md:22)中 W3 是资产、W4 是协议与扩展；v2 将其改为 W2 资产、W3 协议、W4 宿主，而既有 W0 交接仍使用旧编号。[v2:112](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:112)要求 W4 读取 W3 结论，[179 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:179)却说二者可并行。所有权表 [172 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:172)写 `app/test/asset_bundle_test.dart`，实际文件是 [app/test/logic/asset_bundle_test.dart](F:/workspace/pi-mobile/pipocket/app/test/logic/asset_bundle_test.dart:33)，统一测试入口也只枚举 [test/logic](F:/workspace/pi-mobile/pipocket/tools/run-logic-tests.ps1:14)。

**INFERENCE**：文件不重叠只解决写入冲突，不能消除输入依赖；编号复用和错误路径会把任务交给错误角色，或者造成新建错误测试文件。补齐交接映射、真实路径与依赖条件后，这些问题可以关闭。

修订与验证：

1. 保留旧 W0 的身份与完成记录；若继续使用 v2 编号，统一写成 V2-Wn，并附旧角色到新角色映射，尤其明确旧 W4 的探针由谁接手。
2. W4 可先准备不依赖 W3 的材料，但依赖 W3 的实现/验收必须等待其交付；图、正文、提示词保持一致。修正依赖图中 W8 接入 W4 的含混连线。
3. 使用相对于明确仓库根的真实路径；改正资产测试路径。为原生 PDF、入口、测试、版本文件、两期集成文档分配负责人；W5 的“相关配置/界面”要具体到文件或明确的提需求流程。
4. 明确每个工作副本的来源、位置、两个仓库边界及合并人；当前通用提示词却让所有人进入同一个根目录，不能仅靠“副本”二字实现隔离。共享交接区须写出可访问、可写的实际位置，不能由文档替执行环境授予工作区外写入权限。

### R10［P2］提示词与交付判据仍不足以独立执行

**FACT**：[v2:252–262](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:252)的单 worker 提示词主要是“按某节执行”；被引用的章节仍有上述矛盾。通用提示词 [247、249 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:247)同时表达设备已获授权和需要设备时停手。设备未验证可交付代码写在 [198 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:198)，但 [227 行](F:/workspace/pi-mobile/docs/pi-1.5-upgrade-plan-v2-2026-11-04.md:227)没有清楚区分候选 APK 与已验收发布物。

**INFERENCE**：引用公共说明本身没有问题；但按用户“每一步完整严谨”的要求，当前提示词仍会让不同模型自行补全关键步骤和权限。必须先消除上游矛盾，再给每个 worker 明确的输入、行动、判据与交接；经逐包独立阅读验证后才能称为可直接派发。

修订与验证：每份提示词都具备以下最小内容，公共规则可以按固定版本引用，任务特有步骤不能省略：

1. 目标与边界：负责的用户结果、模型/能力建议及依据、允许改动的真实路径、前置报告和哈希。
2. 执行步骤：读取现有实现 → 固定输入/版本 → 复现或验证 → 必要修改 → 专项测试 → 回归 → 清理 → 交接；每一步配独立可判定的完成条件。
3. 运行条件：工作目录、实际命令入口、设备/网络/计费条件；用本地受控服务验证请求链路时，不得冒称真实供应商或设备集成已通过。
4. 失败处理：哪些失败必须阻止后续修改/交付，哪些只登记 UNKNOWN；明确恢复基线和保留原始错误的步骤。
5. 交接格式：改动文件、版本组合、命令与退出码、实际证据路径、未解决项、下游读取的文件。候选代码/包可以带 UNVERIFIED；已验收发布物必须满足事先确定的放行条件。
6. 两期若获批准，不要在纯文档功能发布时机械递增未改变的引擎资产版本；版本变更应对应实际交付内容。

## 3. 可吸收的建议与暂不能定稿的选择

| 处理 | INFERENCE：建议 | 依据与改变判断的条件 |
|---|---|---|
| 吸收 | 使用已有 W0 矩阵，新增差量和待验证清单 | v2 的 W0 方向合理；须先纳入 R8 的复核记录 |
| 吸收 | 包版本清单、明确的界面能力边界、逐包运行证据 | 有利于把桌面特性与手机可用性分开；须修 R2/R5/R6，静态资料不能单独证明手机可用 |
| 吸收 | 明确资产打包入口、测试夹具、交接目录、版本/发布物复核、十文档回扫 | v2 对执行材料的补充有价值；路径、所有权、依赖和恢复办法须按 R7/R9 修正 |
| 吸收 | widgetKey 语义检查 | 当前 [extension_ui.dart:165–193](F:/workspace/pi-mobile/pipocket/app/lib/extension_ui.dart:165)按 placement 存取，而上游帧含 widgetKey；应验证不同 key 同 placement 的新增/更新/删除，仅修证实的问题 |
| 待确认 | 独立两次发布、只读范围、Office 范围、六包允许的降级、重构边界、设备写入 | 均会改变执行或验收范围；本轮用户未确认，先保留为有理由、有影响说明的建议 |
| 撤回 | 取消模型分配交付项、未消费 editor 的断言、只改 App 可察觉无帧调用、直接覆盖旧正式包即可恢复 | 分别与用户原请求、当前源码、引擎边界及 Android 安装规则冲突；重提必须提供新证据或用户明确决定 |

## 4. 下一版文档的最小返修顺序

1. 先纠正授权表述和 R2/R3 的事实错误，不等待产品选项确认。
2. 纳入 W0 最新复核，补探针归属和新旧 worker 映射；保留既有审计成果及历史审查记录。
3. 将 PDF 和六包能力写成可实施、可验证的方案，列清需要用户选择的具体范围及其影响。
4. 修正安装版本、同轮清理、恢复方案、依赖及文件所有权，再展开各 worker 的逐步提示词。
5. 对所有“完成/可用/发布/已授权”逐条回查证据或用户决定；完成文档核对后，再判断哪些 worker 已具备开工条件。

**UNKNOWN**：六包在目标 Android 引擎上的实际兼容、原生 PDF 的图文表现及资源占用、真实设备恢复能力均未在本轮验证。分别需要固定环境的逐包运行记录、真实文档样本和 Android 结果、经授权的恢复演练。文档返修完成不能替代这些证据。

**INFERENCE**：本轮可复用教训是“审查意见同样必须回源；源文件未提及消费者不代表整个应用没有消费者；文档不能替用户制造授权”。现有 AGENTS §5.3、§5.7 已覆盖相关纪律，本轮不需要新增永久规则。

## 5. 收尾核验

**FACT**：文档检查退出 0：44 处本地链接的文件存在且行号未越界，R1–R10 编号连续，6 个 P1 / 4 个 P2 与正文一致，5 份输入文件哈希均未改变。此结果仅表示文档结构与引用定位检查完成，不表示动态行为通过。

**FACT**：本轮只新增本审查记录；两个仓库 HEAD 未变。使用 `git status --porcelain=v1 --untracked-files=normal` 取得状态清单，排序并排除本记录后，根仓库与应用仓库的状态摘要均与写入前一致；既有改动和未跟踪资料保留。本轮没有创建需要清理的临时文件，也没有提交或启动执行 worker。

