# PiPocket 1.5 升级：DeepSeek Leader 完整交接

交接时点：2026-11-06，新加坡时间。项目根 `F:/workspace/pi-mobile`；App 为独立仓库 `F:/workspace/pi-mobile/pipocket`。本文件是接任的工作说明，不是发布通过证明。后续用户新指令优先；历史记录和本文件冲突时回源核验，不根据文件名或聊天摘要宣布通过。

## 1. 目标与用户决定

**FACT 事实**：项目分两期：一期升级移动端 pi 引擎及框架、跟进六个固定插件并完成手机和平板兼容；二期接入主流文档解析，支持软件内阅读文档内容和图片，并允许明确选择后送入模型。手机和平板均须可用。用户接受对六包进行必要适配或重构，接受覆盖安装并自担相关风险；用户要求全部 9 个已指定 schema 反例修复，不能以缩小范围跳过。原始计划和交接链位于 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/`，文档需求与探针见 `W2/W2-DOCS.md`。

**FACT 事实**：用户现将 Leader 职责暂时交给你。你负责统筹、审核、识别风险、直接修小问题、安排复杂工作、集成、证据对账、向用户报告和推进最终验收；不要把报告当作证据，不自行扩大授权。用户最新明确说 DS5/DS6 的问题由 Leader 直接修复，不再退回 DS5/DS6 返工。DS2 仍有工作等待交付，DS-R 可继续独立监督。派发给其他会话前应给完整任务、实际输入、每步判据、边界及建议模型/思考档位；不要假定对方知道本对话。

**ASSUMPTION 假设**：用户未再次改变项目目标和安全范围。若后来用户修改决定，以新指令为准，保留旧记录与证据，明确影响面。

## 2. 必读规则和行为

1. 先读 `F:/workspace/pi-mobile/AGENTS.md`、`PROJECT.md`、`TODO.md`，改 App 前读 `MEMORY.md` 的架构约定，必要时读 `DECISIONS.md`、`TROUBLESHOOTING.md`、源码及 issues。`PROJECT.md` 中当前版本、TODO 中历史条目可能滞后，必须按后续记录与实时证据核对。
2. 全部实质结论标 **FACT 事实 / INFERENCE 推断 / ASSUMPTION 假设 / UNKNOWN 未知**；FACT 给原始证据，UNKNOWN 给缺什么与下一步。哈希用完整 64 位。原始失败保留，不以注册、模拟器、宿主、旧包或服务端结果替代真机 App 主链结果。134 行覆盖表保留原编号、owner 和数量，不能删行或将 UNKNOWN 改成不适用凑数。
3. 每次新 shell/实际工具进程均通过 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`；核实新子进程的 `TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp`，唯一隔离根在 `D:/PiAndroidTemp/workspaces/`。SDK、证据和固定输入可只读使用原路径；不要改全局环境。复杂 argv 先写脚本再通过入口执行，避免 cmd 特殊字符误解析。
4. `pipocket` 是独立仓库且工作区有既存状态：不得重置、清理或覆盖他人改动。快照双仓 HEAD/status 和输入哈希，固定 ZIP 解压到本任务唯一 D 根。每步补丁先 `git -c core.autocrlf=false apply --check` 再 apply，核完整后像；不要重叠旧 cumulative 补丁，不忽略空白强合。`pi-agent-feature-book.md` 绝对只读；`_scratch` 只增不删；keystore、共享 Gradle/SDK 和其他 worker 目录不得擅动。
5. 任何用户真实 API key、`auth.json`/真实凭证不得读取、复制或打印；不发真实计费模型请求、不触发 OAuth、不开外网传用户文档。受控假配置和本地服务应进入仅属自己的独立调试包。需要真实账户/付费证据时按实际授权处理，不以假服务冒充。
6. 每次设备操作前实时确认设备、唯一操作者和包归属；用户已明确允许切到需要的应用，也明确允许点击本次新测试包 USB 安装提示。须每次按当前 UI 树定位点击、核前台与截图实际尺寸并目视，禁系统 BACK、盲点坐标、抢占其他 worker 设备、重启共享 ADB。正式包不卸载、不清数据；正式覆盖/恢复须先准备并核对具体的同签名、高版本恢复配对与设备状态。只清同轮新建且归属已证的设备配置/测试包/端口并复读。
7. 自己临时根归档、校验后，按已核归属的绝对路径原生清理并复读；禁止按前缀批删。审批拒绝或占用异常后停止对应清理，不换工具/壳绕过。对于 `D:/PiAndroidTemp/workspaces/leader-ds6-template-check-ae2dc9ffea874b8fa04d45f87bf51874`，既往 PowerShell 数字签名策略拒绝执行删除脚本，未删除、未绕过；见 `lead/ds6-r1-review-2026-11-06/independent/CLEANUP.json`。它不是自动审批拒绝，不要改写原因。
8. 多步先列步骤/验证；失败先记录原始错误并查根因，不能改 expected、超时、标志、真实样本或代码路径凑绿。按影响跑 `dart analyze`、原逻辑套件、实际入口和设备证据；测试超时、环境限制与产品缺陷分开。

## 3. 固定基线及字节身份

**FACT 事实**：当前已封存组合输入是 `lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip`，427334154 B、622 成员，SHA256 `7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`。内部 `pi.tgz` `0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505`；`npm.tgz` `cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866`；`engine_manifest.json` `31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2`，解析资产 16／pi 1.5.0。该基线已含前期组合与修正，不要再次机械叠加 W3/W4/C1/C3/DS1 的旧累计补丁。资产 15 无效，不得当基线。

**FACT 事实**：DS5 阶段 A 临时资产 17 的 `pi.tgz` 为 `74b423ee11749049bf69b7cfd92d21929557286077f16f4ac5010b2b1b48b749`，仅供预检。17 已对应该字节；不同引擎字节必须使用更高且未冲突的新 assetVersion，实际分配前重新盘点。源基线 16 不等于设备已安装资产：本地已记录的正式 APK `ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7` 内为 12／1.3.0，不能由本地文件推断当前设备实装。

**FACT 事实**：六包版本：pi-web-access 0.46.0、rpiv-ask 2.15.0、rpiv-todo 2.15.0、pi-lens 4.4.8、powerline 0.22.0、subagents 0.84.0；magpie 为第七实例，不混入六包计数。真实 npm CLI 11.19.0 与扩展树必须同时保留，不能拿 fixed-npm 扩展树替代 npm CLI。逐包功能未因加载或注册而通过，详见 `W1/W1-EXTENSIONS.md`、`W4/packages/W4-PACKAGES.md` 及 DS4 FEATURES。

## 4. 各线接收与开放项

| 工作 | 接收范围与下一步 |
|---|---|
| W0/W0-F | **FACT**：审计覆盖 377 条，W0-F 独立修正交接在 `W0-F/W0-F.md`；不能凭静态审计断言动态兼容。最终合并仍须核源及说明路径。 |
| W1/W3/W4 | **FACT**：分别提供六包清单、资产候选和协议宿主补丁；FINAL16 已含组合，禁止重复叠补。设备/完整功能、签名恢复不能继承早期宿主或模拟器结果。 |
| C1/schema | **FACT**：用户要求全部九反例。已存在包级九反例修复及 DS4 消费链增量；不同测试范围、动态 MCP 与 schema 机制须分列。C1 的最终设备、授权、外部平台等行依然开放；真实 OAuth 需明确授权。 |
| DS1 | **INFERENCE**：R4 仅按 host、Job 必需、安装类逐用例独立进程调度接收；使用 `D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/files/entry/Run-IsolatedHostCase.ps1`，SHA256 `7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80`。完整九文件、最终字节与 Android 性能仍待验证。见该包 REVIEW.md；DS-R-02 P2 宽泛杀进程风险已由 leader 修订，不使用旧清理脚本。 |
| DS2 | **UNKNOWN**：R4 目录存在，用户尚未正式交付且 Leader 未接收；先请求/等待其正式交付，快照封存再审查。当前 `DS2-after-lead16-R4/SHA256.json` 时点哈希 `c6c352ce24f3390ac777983cfa944922b6b6f47fda4019101754749de14c4ceb`，可能因工作继续改变。R4 报告首段称 P9 复测被阻、P10 未执行，后文及 OPEN-ITEMS 却记 P9/P10 后续样本；须按时间线、原始记录和哈希消解矛盾，不自行选更乐观的说法。midrun 激活、13 工具中的诊断标记、LSP 稳定性、设备资源等依旧需要逐项证据。R4 lens 候选 tgz `6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7` 与 manifest `7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d` 未接收，不得直接冻结；详见 `DS5-after-lead16/REPORT.md` §7 和 R4 原始证据。 |
| DS3 | **INFERENCE**：R3b 只接收宿主工具与受控请求合同；已接收 51 脚本树 SHA256 `c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5`，`D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106/` 有脚本身份及小修。设备 C/D/E、真实目视、旧代帧、512K 和真实 `status.json` 保持开放；旧 R1b/R2 的 C/D/E 停用。 |
| DS4 | **FACT**：宿主 SDK 测试范围条件接收，运行包 `DS4-after-lead16-R1/run2-20261106-0525/bundles/schema-documents-bundle-runtime.zip` SHA256 `ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87`，82 成员；完整 coding-agent tsc、typed SDK、部分 meta 机制、动态 MCP 与设备仍 UNKNOWN。仅将同字节既有证据作为继承，不谎称重新执行。 |
| DS5 | **FACT**：阶段 A 的 191 受清单项/193 实际文件、82 成员和预检 APK 已复核；并非最终包。[复核和直接小修](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds5-phase-a-review-2026-11-06/README.md)。恢复草案原有“卸载候选、装低版本”错误已另存更正。最终 checker 补齐 5 资产、3 native、签名与版本强制、前后哈希；不要用旧版本。最终 8 例与前一版 20 例属不同后像，不合并冒称一次执行。 |
| DS6 | **FACT**：R1 仅文档返工范围接收；平板新独立 probe 已实装/回读哈希，在 App 中安装资产、启动及停止 pi 1.5.0，并采集单个目标窗口 29 个节点、目视截图、另采 Dart 语义树；自有包已卸载、forward 已删。详见 `lead/ds6-r1-review-2026-11-06/DEVICE-RESULT.md`。窗口身份由同轮前后台焦点与窗口 frame 绑定推断，AndroidCLI 节点没有 package 字段。原生 XML dump 两次 137、help 0，根因 UNKNOWN。未配置模型、未执行 `/probe-state`，六包及最终包未通过。最新用户要求由 Leader 接手修复，不返工 DS5/DS6。 |
| DS-R | **FACT**：独立审查 DS-R-01～05 可供回源。DS-R-04 “无 P2”漏掉 DS5 危险恢复草案，已由 leader 发现并修正；DS-R-05 一项所谓缺少结构化清理字段实际已有 detail，argv 仍是占位。审查者的意见也须独立核实。 |
| W2/W5 文档二期 | **FACT**：`W2/W2-DOCS.md` 仅为研究和源码基线，未真实解析；原生非图片 64KB 闸口、Office 候选与 archive 4.x 依赖冲突是真实前置问题。待一期集成后先锁完整依赖和许可证、用真实样本验证 PDF/Office/图片提取、顺序、设备内存和 APK 体积，再实现本地预览、明确发送与缓存清理；预览不自动发送。加密、损坏、未知格式和截断需如实反馈，不伪称解析成功。 |

## 5. 最短接续顺序与验证门

1. **开工快照**：重新读上述规则与用户最新消息，记录双方仓库 HEAD/status、现有 D 根/空间、所有待引用交付的 manifest 和哈希；确认 DS2/DS-R 实际是否还在运行，避免碰它们的目录、模拟器或平板。不得把本文件时点状态当实时。
2. **DS2 正式接收**：获取完整最终交付及冻结清单，双读哈希、比对源码/资产与 APK kernel、license/NOTICE；逐条回源 P9/P10、LSP、midrun、堆及恢复，区分实测和未验证，解决报告时间线矛盾。可并行审查/修复独立小问题；复杂缺陷给具体 owner 的完整提示词，DS-R 复审关键缺陷。
3. **Leader 接管 DS5/DS6 已留工作**：修复文件与证据在 `D:/PiAndroidDispatch/pi-1.5-lead-ds56-fixes-20261106/`；全量源码和原始证据仍需 F 盘原位置，该包不是离线全集，也不是最终发布。继续自有独立包的假模型配置及 `/probe-state` 真实页面往返；查明 XML 137 或提供可证明窗口归属的替代采集，但不得降低原节点/锚点/真实页面判据。设备一时不可用时先做独立离线工作。
4. **最终组合与宿主门**：只有必要产品输入得到接收后，从 FINAL16 干净副本按窄增量合并；逐文件/每资产记前后哈希、依赖、冲突，注意 DS2 会动 engine_service/lens_assets/workspace、DS4 动 bundle/runtime。产出唯一 source、assets、APK、ABI、证书、版本与映射；不同引擎字节分配新 assetVersion。跑实际 `dart analyze`、原逻辑/相关 runtime、DS1 安装单例及原有 schema/六包关键入口，保留红例与未运行项。不得等所有设备项目先通过才冻结测试身份。
5. **恢复配对**：正式候选 versionCode 必须高于目标设备实际安装版本；恢复 APK 必须同包同证书、versionCode 高于候选、assetVersion 高于候选，包含明确批准的可恢复代码与资产。对两包实际验证签名/版本/ABI/内部资产/哈希，并准备可执行合成 canary、覆盖升级、失败后覆盖恢复与会话/配置保全步骤；禁止卸载候选后装低版本旧包。密钥只在受控构建中使用，绝不输出。真实覆盖与恢复按用户已有授权及实际证据范围进行；未有真正配对/测试不称可回滚。
6. **平板最终矩阵**：在唯一最终冻结身份与受控账户下重建 DS6 设备测试；完整记录 real App 页面、帧、会话/工作区、每包主功能、schema 消费、512K/取消/生命周期、subagent真实 `status.json`、冷启动/内存、恢复 canary；每项按其原始判据关闭。六包加载≠功能通过。手机当前用户称不可用，保持 UNKNOWN，后续重新确认并同包实测。
7. **二期文档**：一期满足实际集成门后推进 W5，先独立样本/许可证/依赖及资源探针，解决 64KB 原生闸口和 archive 冲突，再实现手机/平板阅读、图像预览和用户明确发送模型。不得把 W2 候选推荐当已选型或已验收。
8. **收尾**：独立回源 review 所有交付，核实清单、原始日志、APK 三处哈希（构建、交付、设备实装）、ZIP 完整、同签名版本、用户可见配置和临时文件。保留不能证明关闭的项并写缺失证据；复盘并按 AGENTS 更新进度文档，未经用户指令不提交/发布。

## 6. 直接可用入口和提示

- 旧整体派发：`D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/`；`pi-1.5-ds5-ds6-prep-20261106/` 是阶段 A 历史提示词，已被本文件及最近接收记录更新的顺序/职责覆盖，不能直接派 DS5/DS6 返工。
- DS1 入口：`D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/`；DS3：`D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106/`；独立审查员：`D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106/`。每包先验清单并复制带输出脚本到自有 D 根。
- DS5/DS6 leader 小修包 `D:/PiAndroidDispatch/pi-1.5-lead-ds56-fixes-20261106/`，manifest SHA256 `6efb6b497d41623a425562f58081a405d394c5eac6cb56ef0cddcb9eac1af162`；ZIP SHA256 `ef87c307b1eaf41055d66139fbca47d6fa43676eecbcc4455d9674721086ba4c`。
- 最新平板 probe APK `lead/ds6-r1-review-2026-11-06/ui-probe-build/pipocket-ui-probe-debug.apk` SHA256 `7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9`：只供阶段 A，**已经卸载**；若复用，重新确认设备与包归属、安装提示和实际哈希，不能冒充最终组合。
- 原始设备记录已存 `lead/ds6-r1-review-2026-11-06/device-evidence/`；其 SHA256.json 不包含后续另写的 `VISUAL-REVIEW.json` 和 `remove-own-probe.json`，需分别核，不可把 250 项当整个目录自包含封存。
- F 盘以 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/` 为前缀；文档中的相对路径如 `W2/`、`lead/`、`deepseek-workers/` 均以此为准。大附件、SDK、既有交付与设备状态不包含在本交接 ZIP。

## 7. 遗留与清理状态

**FACT 事实**：前会话 `lead-ui-probe-973396fcfbcb` 构建/缓存树及若干 `lead-tablet-*`、`lead-ui-action-*`、`lead-semantics-*`、`lead-install-*` 等本轮 D 临时目录仍留存；部分含设备 APK 回读副本。设备材料已归档并逐份比对，但不要仅凭前缀删除；须按 `device-evidence/SHA256.json`、各根 owner/argv、构建报告和当前使用状态逐个确认，再核唯一证据及 APK 后精确清理，记录逻辑量与空间差，不能归因并发卷变化。旧被策略拒绝的 `leader-ds6-template-check-ae2dc9ffea874b8fa04d45f87bf51874` 不得绕过重试。

**UNKNOWN 未知**：设备实时在线、前台、其他 worker 是否正在使用、DS2 正式交付状态、实际正式包版本/签名，以及最终工具/恢复和手机结果；分别需要实时查询、owner 确认、最终封存和对应真实实验。现在的交接仅固定过去的证据与责任。
