# CHANGELOG.md

## 2026-11-20 — takeover R10/R9/R12 本地修复、debug 构建与设备验证门

- **FACT**：在 `pipocket/fix/takeover-stabilization` 完成三项最小修复：R10 preparations 在剩余停止预算内等待并复查；R9 deadline 移入 lane、marker固定1秒/FGS固定3秒；R12 input controller 由 `_InputDialog` State 持有和释放。新增 ISSUE-100/101/102 与当前基线 RED/GREEN；reviewer 使用 PowerShell 7 独立验收累计 focused/extension、完整 runtime 138/138、逻辑58/58（1382断言）、analyze0。证据归档 `docs/pi-1.5-handoff/lead/takeover-stabilization-2026-11-20/`。
- **FACT**：Flutter `.home` 路线两次失败后，Gradle `:app:assembleDebug` 一次成功；独立候选 `com.pipocket.pipoc.debug / 1.4.4-debug /253`，141,823,075 B、SHA256 `C41C6BE780E5EF8F0B81D2F45E05947F2777B7AE12F163EA27C9C8B954147B26`，ZIP/ARM64/Android Debug证书通过，镜像 local.properties 已逐字节恢复。候选第二次安装成功并首启聊天页，无红白屏，正式包未覆盖。
- **FACT（2026-11-21 续）**：用户告知 Gradle 迁移至 `F:\Gradle`、Android Studio 迁移至 `D:\Android\Android Studio`；创建 `.home` 指针后 `flutter build apk --debug` 成功（sha256 `49C9B20B…`），`flutter run` VM service 正常发现。用户通过系统安装器手动安装后首启资产正常（7259 文件）。
- **FACT（设备验证 PASS）**：R10 三档（0.15/0.3/0.6s）start→stop 全部 canStart=true、cleanupError=null；R9 正常 start→running→stop→stopped；R12 四类弹窗 select=probe-opt-A、input=probe-typed-input、confirm=true、editor=probe-editor-edited，无 disposed 异常。DDS canary 写/读/删通过。
- **FACT（补测）**：R9 新增 marker 门控（独立 1s + 永不返回超时 forceReset）+ restart/forceReset lane 计时 4 条；R12 取消路径 1 条；全部 GREEN。最终 runtime **143/143**、逻辑 58/58、analyze 0。
- **FACT（收尾）**：引擎停止、probe 文件全删、engine_args 清除、空态复读 ext=false/log=false/args=false；Flutter 宿主已退出；镜像 local.properties 恢复 release。
- **FACT（v1.4.5+254 正式 release）**：`flutter build apk --release` 成功（76.5s）；APK 77,912,758 B、sha256 `62B76CD2FA8A10786CBF0A24544E23F2751F4505A7A3732F9C91ADCE1A243775`；正式证书 `450abf95…10b556`、arm64-v8a、non-debuggable。双机安装后引擎运行正常（平板 FGS 运行中 / 手机就绪），供应商 auth 数据保持。`releases/pipocket-v1.4.5-arm64-release.apk` 已覆盖。代码提交 `d066c8f`。
- **UNKNOWN**：回滚验证、原始"清理超时"根因、真实 PID/FGS/marker 系统级复核、设备 base.apk 回拉三方哈希仍缺证据。
- **FACT**：用户规定 Leader 与所有子 Agent 以后只使用 PowerShell 7（`pwsh.exe`），已写入根 AGENTS §5.8；本轮未提交、未推送、未调用真实模型或读取凭证。

## 2026-11-07 — DS2-R7 独立复审

- **FACT**：R7 清单56项/实际57文件、APK ZIP及五份资产独立复核一致；三补丁check/apply后四产品后像一致，另补测试专用补丁后八后像全部复现。见[复审](docs/pi-1.5-handoff/lead/ds2-r7-review-2026-11-07/REVIEW.md)。
- **FACT**：真实EngineService受控边界复现清理观察失败/kill拒绝仍成功停止，另有父代时序选择算法红例；新增孤儿清理暂不接收。既有四文件58/60，readiness单独复跑22/22，analyze零问题；首次失败保留。
- **FACT**：元数据纠正与测试缺补丁已另存；复杂修复按[DS2-R8指令](docs/pi-1.5-handoff/lead/ds2-r7-review-2026-11-07/DS2-R8.md)继续。原封存、共享App及设备未修改，最终设备/稳定性仍开放。

## 2026-11-06 — DS5/DS6阶段A复核与直接修正

- **FACT**：按[DS5复核](docs/pi-1.5-handoff/lead/ds5-phase-a-review-2026-11-06/README.md)接收宿主阶段A，另存恢复计划和APK检查器修正；正式候选、同签名高版本恢复配对及最终组合仍未完成。
- **FACT**：本会话在平板安装自有探针并目视验证29个目标窗口节点，实际启动和停止引擎，随后核对归属卸载探针；原生XML采集两次退出137、受控模型及本地状态往返仍缺证据。详见[实机记录](docs/pi-1.5-handoff/lead/ds6-r1-review-2026-11-06/DEVICE-RESULT.md)。
- **FACT**：D盘修复包为 `D:/PiAndroidDispatch/pi-1.5-lead-ds56-fixes-20261106/`；原DS5/DS6封存与共享App源码未修改。后续DS5/DS6问题由本会话直接处理；DS2产品输入仍待交付与审查。

## 2026-11-06 — DS2待交接期间DS5/DS6并行准备

- **FACT**：新增[DS5/DS6阶段A完整派发](docs/pi-1.5-handoff/lead/ds5-ds6-prep-2026-11-06/README.md)：DS5先做隔离集成、宿主/构建/恢复准备；DS6先做平板真实采集链与同包矩阵准备。旧完整任务和所有安全/验收门保留，DS2必要实现接收→DS5最终冻结→leader接收→DS6阶段B。DS2-R4目录报告仍列13工具未执行，尚无本轮正式交接/复审，不作为已接收输入。
- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106 共66列明文件/67 ZIP成员，两次F/D哈希及ZIP核验一致，两入口实际环境验证exit0；原R3b与DS1接收包均未改。本次只准备提示词，未执行设备/模型或改共享App。

## 2026-11-06 — DS3-R3b宿主工具接收

- **FACT**：R3b 128项/130实际、前身R3 118项/120实际完整双读匹配；leader独立封存后全重放130.770秒exit0、8/8门与九语义真，CLI78、元数据46、等价17、真实两请求10组18断言及37负例/20目标门/14红例均符合声明。51工具后像c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5与R3相同。[接收记录](docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06/README.md)。
- **FACT**：leader仅另存metadata负例意外异常不算成功拒绝的一文件窄修，check/apply/语法、精确helper三情形、实际非零1标记及新HTTP46/46通过；原八门与一文件overlay证据分层。旧“回收51.1MB”仅为并发卷差额，逻辑量单列；原封存不改，无需DS3-R3c。
- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106含100列明/101 ZIP成员，F/D双读及ZIP通过，DS5/DS6/DS-R三入口环境实跑通过。DS5不再等待DS3宿主返工，DS6阶段B仍等最终APK接收。设备、真实目视/运行中取消/晚帧/512K/subagent/正式恢复未关闭，134行状态不改；自有D根已归档校核后精确清理。

## 2026-11-06 — DS1-R4宿主调度范围接收

- **FACT**：DS1-R4 770项与DS-R-02 44项完整清单双读匹配；leader按宿主侧所有运行强制Job、一安装用例一进程范围接收。复跑脚本误杀风险、启动run-info写拒绝即时收尾及时间/expected/checks/路径小错已另存窄修，不改原封存或共享App。[接收与交接](docs/pi-1.5-handoff/lead/ds1-r4-acceptance-2026-11-06/README.md)。
- **FACT**：leader后像7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80定向验证：故障15/59、真实受控PartB 7/23、kill-on-close六断言、实际IO拒绝exit8/零业务帧/清理确认；完整PartA/资产单例/九文件未在新字节重跑，设备/性能未通过。过程失败保留，D自有根已核归属清理。
- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106含248列明文件/249 ZIP成员，双读及ZIP通过，两入口环境通过；DS5可使用已接收工具，DS-R只需定向复审小修，DS1无需为小错重跑整轮。ACL仅只读取证，事前授权/脚本来源需原会话证据，不自动回滚或追认，DS2/3/最终发布门不变。

## 2026-11-06 — 新增独立DS审核员派发

- **FACT**：按用户安排新增DS-R独立监督审查提示词，覆盖DS1–DS6及leader小修，限定只读审核/自有隔离复现/提出接收建议，不操作设备、不代作者改产品或批准发布；优先新DS1-R4/DS2-R4/DS3-R3，再审最终组合与设备证据。[完整提示词与入口](docs/pi-1.5-handoff/lead/independent-reviewer-dispatch-2026-11-06/README.md)。
- **FACT**：D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106含6列明文件/7个ZIP成员，F/D双读及ZIP核验通过，审核员入口环境实跑exit0；原六worker派发包未改。这是角色派发验证，不是审核员已执行审查。

## 2026-11-06 — DS1/2/3/4接收复核与D盘最终派发

- **FACT**：DS1-R3清单275、DS2-R3清单11、DS4-R2清单124及DS3-R2清单397逐项双读匹配。DS4同字节运行/已测SDK范围条件接收；DS1 Job启动/握手/终态门、DS2源码/解包/运行包缺口及DS3真实请求序号/等待与恢复假通过仍阻断。[完整审查](docs/pi-1.5-handoff/lead/ds3-r2-receipt-2026-11-06/REVIEW.md)。
- **FACT**：leader另存DS1出口、DS2 Dart语法/目录候选、DS4直接输入预检与SDK断言、DS3自有重跑目录小修，各自验证范围随报告；DS3目录修后实跑16项通过、原CLI41模拟复跑与失败恢复假通过反例已独立归档，不代表App/设备验收。共享App与原封存未写入，无设备/真实模型操作。
- **FACT**：D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2含176列明文件/177实际成员，F/D双读及ZIP成员一致，六入口环境实跑通过；ZIP SHA256=e460280253d1a2224d48f7525a0c6b4bbb98fec22864c5492da8f4143bdd1fb9。六会话提示词含完整规范；DS1-R4、DS2-R4、DS3-R3并行，DS4不再返工，DS5准备、DS6仅平板阶段A先行。[派发入口](docs/pi-1.5-handoff/lead/ds3-r2-receipt-2026-11-06/README.md)。

## 2026-11-06 — DS1/DS2 R2复核与R3派发

- **FACT**：DS1清单265项与DS2清单41项双读匹配，当前最终封存绑定有效；八类出口/真实资产单例及直接CLI搜索修改恢复按局部范围接收。DS1 PID首次归属/查询有效性仍有漏洞，DS2尚无消费者修复产品补丁，不作整体通过。[审查](docs/pi-1.5-handoff/lead/ds12-r2-review-2026-11-06/REVIEW.md)。
- **FACT**：leader另存根exit缺失/非零拒绝候选，Parser0，原尾部root99→0反例、修后99/null→6及0→0已测；没有真实CIM/kill/设备操作。DS1-R3补进程安全，DS2-R3获明确隔离实现授权并补NOTICE候选，DS5/6保留最终门。[完整续做](docs/pi-1.5-handoff/lead/ds12-r2-review-2026-11-06/README.md)。
- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106包25成员F/D双读匹配，ZIP26成员完整性通过，4个入口环境实跑exit0；完整哈希在DELIVERY.json。DS3/4本轮不重发，产品/发布验收状态不提升。

## 2026-11-06 — DS1–DS4新交付复审与R2续做

- **FACT**：四份新交付123/82/468/210个列明成员双读匹配；DS1与DS3入口/判据尚不接收，DS2局部真实RPC/诊断接收但五工具只有错误，DS4运行字节条件接入但SDK/类型/机制补证继续开放。[完整审查](docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md)。
- **FACT**：leader另存DS1退出/精确筛选候选（语法0、空筛选实际exit1）及DS2诊断severity更正投影，原封存不改；实际方法内存反例复现DS3断流未知转PASS及旧PID仍活却停止通过。没有设备或真实模型操作。
- **FACT**：六份完整续做提示词与新D包已封存，31成员F/D双读一致、ZIP32成员完整性通过，六入口exit0。[本轮派发](docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/README.md)；D:/PiAndroidDispatch/pi-1.5-r1-review-20261106，完整哈希见同目录DELIVERY.json。正式设备/发布门未解除。

## 2026-11-06 — D盘最终DS派发包与DS2交付复审

- **FACT**：按AGENTS §5.8生成DS1–DS6完整最终提示词、6个D盘启动入口及环境检查；耐久目录D:/PiAndroidDispatch/pi-1.5-final-20261106，ZIP同级。六入口实跑exit0，子进程临时路径为D盘，21成员F/D双读一致、ZIP22成员完整性和逐项hash通过。[最终派发入口](docs/pi-1.5-handoff/lead/ds-dispatch-final-2026-11-06/README.md)；完整ZIP哈希见同目录DELIVERY.json。
- **FACT**：保留历史封存，修正新旧输出目录、相对材料路径、DS3实际交付等待条件、旧脚本TEMP覆盖与cmd复杂参数规则。新增DS2接收勘误，74清单成员双读匹配；Android隐藏项/marker时间及语法归类/中间统计缺口交DS2-R1，最终同包设备仍归DS6。
- **UNKNOWN**：13工具/真实语言服务、schema实际消费者修复、最终组合、平板/手机与正式覆盖恢复等仍需worker对应证据；派发包完成不改变这些状态。

## 2026-11-06 — C 盘项目临时清理与 D 盘入口

- **FACT**：按用户明确授权，核验后分四批清理 28 个精确临时根，均复读不存在。C 盘实际删除前 10.70 GiB 可用，最终 63.03 GiB，期间净增 52.33 GiB；这是含后台活动影响的磁盘净变化。[清单、保全及原始证据](docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/README.md)。
- **FACT**：额外源码、脚本和证据已保全回读；C3-R4 两份与旧清单不符的文档保留现存副本与原清单。DS4 联接与两处取证根保留，DS2 原任务自行清理不计入 28 根。
- **FACT**：D 盘项目入口经 Python/Node/PowerShell 子进程与实际目录创建验证，规则见 AGENTS §5.8；不改全局环境。App HEAD 与已跟踪工作树状态不变，产品验收不升级。

## 2026-11-06 — DS1/DS3第二轮审核与完整提示词修订

- **FACT**：复现DS3两轮success编号冲突、错误工具/参数及外来FINAL漏检、E未知进程/重复卡仍通过；旧C/D/E继续停用，复杂修复交DS3，未当作设备或App产品缺陷通过。[报告](docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md)。
- **FACT**：leader更正测试候选补丁未证冷热缓存注释，并补封存验证门的输入实际哈希检查；错误期望哈希反例退出1，当前DS1/DS3及上一轮leader清单复核一致。240秒仍只是待复跑宿主预算，超时Future隔离继续开放。
- **FACT**：DS5/DS6恢复完整旧验收门并明确16到新冻结输入切换、实现接收与设备关闭的等待区别；四份完整新版任务见[派发索引](docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/DISPATCH.md)。DS2当前任务、DS4-R1实现继续，设备/正式恢复未关闭。

## 2026-11-06 — DS4-after-lead16回源复审与交接小修

- **FACT**：原DS4的101项清单双读匹配；发现原P2/P4/P7/P8用了未打包dist/cli.js，leader按原断言补实际dist/bundle/cli.js复跑：加载15、powerline21、web14、ask/todo/协议21项均通过；MCP6项和App新帧桥接通过。[复审与原始证据](docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md)。
- **FACT**：直接提供4份更正版/可应用文档补丁：schema-001单行与0–8反例分开、设备资产从APK取/支持目录读marker及实文件、包名精确比较、47→50/P7 13→14及TEMP未证归因；原封存不改，无产品补丁或设备操作，134表owner/status未改。
- **FACT**：实际bundle复现registry元数据未达、vocabulary工具执行0；leader选择逐工具schemaDocuments完整包装/校验链，显式registry先绕过旧缓存，保留既有formats策略。实现仍开放，完整[DS4-R1及DS5/DS6回交提示词](docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/DISPATCH.md)已写好，未自动发会话。
- **UNKNOWN**：schema新接口/新bundle、设备、13工具、异步终态及正式恢复等仍须对应worker补证；本次只接收宿主证据和调查，不作发布/设备通过。

## 2026-11-06 — leader资产16组合与DS续做交接

- **FACT**：已完成实际CLI重建、共同锁/首次建文件与helper修正、npm CLI和固定六包分树打包，冻结资产16及独立debug验证包；原无效15归档作废。[完整报告](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/REPORT.md)。共享App及原worker封存交付保持只读，未提交或正式覆盖。
- **FACT**：最终analyze零问题、原完整logic64/64（1098.3秒）、runtime163/163、实际CLI4/4和schema相关11/11；后者不覆盖外部meta注册表三项，原九项包级证据与消费者范围分列。最终host30成功/2失败/2错误，公开reset Windows1314，均保留未通过。
- **FACT**：平板独立包安装/拉回哈希一致、实际页面已目视；dump仅5外层节点，安全门阻止业务点按，未启动引擎或发送模型。自有包/夹具/转发/server已清理复读，正式与原debug包未覆盖。当前仅有平板条件。
- **UNKNOWN**：首次安装时限、真实reset/13工具、large取消与生命周期、六包/配置消费、schema注册表边界、正式恢复与手机仍按[开放条件](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/OPEN-ITEMS.json)补证；[DS1—DS6完整提示词](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS-RETURN/README.md)已按新共同源码和分工修订。文档第二期目标保留。

## 2026-11-05 — leader 复审 DS1-R1 / DS2-R1 / DS3-R1

- **FACT**：725项输入成员独立核验；DS1原修复保留，但实际piCli版本不匹配仍可在真实旧pi持锁时无锁写并丢字段；DS2/DS3脚本新增无设备误判通过与身份反例，三组仍须R2。[审查、证据与完整返工提示词](docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/README.md)。
- **FACT**：小修补丁保留lens原始错误栈，修DS3整数时间戳/随包样本/wrapper；实际入口红绿与analyze零问题、18项离线负例及9项归档断言已验。未修改共享App/原封存交付，未构建或操作设备；wrapper仅AST及相应Python动作验证。[小修](docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/small-fixes/README.md)。
- **UNKNOWN**：R2核心合同、最终组合和手机/平板未关闭；DS5只作隔离准备，DS6暂不执行当前DS2/DS3脚本，按[新验收门](docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/GATE-DS5-DS6.json)继续。旧TEMP保留，本轮清理/未归属残留范围见交付CLEANUP.json。

## 2026-11-05 — leader 回源C3最新交接并直接修复诊断保真

- **FACT**：主/诊断源码和APK、镜像/拉回归档及safe追踪独立回源；db5ff诊断仅接受生命周期观察，6条delta raw无效不能作完整协议重放；新81b593未上机。[复核报告](docs/pi-1.5-handoff/lead/C3-R4-latest-review/REVIEW.md)。
- **FACT**：直接修复诊断叶子反转义/重新编码及首稿正则回溯，唯一最终两文件补丁 `7c1d0e4b…e1cc4ab`；27项保真/遮盖断言、8项片段时限、实际诊断入口红绿通过。leader最终完整App检查analyze0/逻辑63/63/runtime70/70，源码稳定；[可集成补丁](docs/pi-1.5-handoff/lead/C3-R4-latest-review/structured/README.md)。未构建APK、未操作设备、未改共享App。
- **FACT**：实际固定CLI及真实Node→EngineService→SessionManager→ChatReducer宿主链路均约8秒完成large；权威tool_end全文匹配三卡、各图1、无串卡/残留running。原185秒设备失败保留，不能被宿主通过覆盖。
- **UNKNOWN**：手机large卡点、其余C3设备条件及新诊断设备结果仍待实证；现有C3包都是资产13，未混入schema14的设备验收。C1原四行仍部分；schema14候选122/10/2范围不变。

## 2026-11-05 — C1接收C3四行实证，large未完成保留

- **FACT**：[接收说明](docs/pi-1.5-handoff/C1-R5/c3-receipt-20261105/REVIEW.md)核对v2主包和安全诊断SKU；主包PID29844停止后快照无pi、重启PID334，新请求另有结果。诊断包SIGTERM sent=true、code143和writer close四时间戳仅归自身SKU。
- **FACT**：large实际参数512000字符，服务两请求分别记录641425B首段和263B followup响应，页面185.17秒未见终稿；原因未知，不沿用前代通过。平板实装同hash但语义入口受阻，关键用例未完成。
- **FACT**：002/030/039/ai-014原owner与部分状态保留，全表134行121／11／2不变。C1没有运行设备/模型/App检查/构建/GC/benchmark，没有改源码/资产或重加R2；现有规则足够，无需新增永久规则。

## 2026-11-05 — C3-R4 v2 设备与交接阶段记录

- **FACT**：[C3-R4 报告](docs/pi-1.5-handoff/C3-R4/REPORT.md)和[矩阵](docs/pi-1.5-handoff/C3-R4/MATRIX.md)记录 v2 源、补丁、独立审核、主包与脱敏诊断包绑定；冻结检查 analyze、logic 63/63、runtime 70 和旧回放通过。
- **FACT**：手机主包取消、成功、错误、interrupt 和停止重启有实际证据；large 185.17 秒未见终稿。诊断包单独记录 SIGTERM、退出码和 writer close，不能代替主包。平板主包实装哈希一致，入口无可点击语义节点而安全停止。
- **UNKNOWN**：large 原因、平板关键用例、子代理与后代退出、冷/热缓存像素及六包资源对照仍需实证；C3 未关闭。清理本轮临时目录被自动审批以 blocked by policy 拒绝，路径保留且不重试；详见报告。

## 2026-11-05 — leader 直接修复 schema 九项差异

- **FACT**：用户指定原0–8全修，已生成固定官方源码11文件补丁及实际pi1.5.0本地修订资产14；源码与精简运行包各4213项全符合原expected，check/errors分歧0；严格构建0，Vitest8732通过/17跳过，实际pi-ai与Agent循环11组通过。[交付与证据](docs/pi-1.5-handoff/lead/schema-nine-fix/REPORT.md)。
- **FACT**：真实Dart安装器完成13→14，合成pi-home内容不变、安装后schema包50文件一致；资产15,043,854B，SHA256 `b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801`，6421成员往返一致。包内明确本地patch身份；未覆盖共享App或操作设备。
- **FACT**：仅新候选schema-001部分→本地；134行122本地/10部分/2未知，owner及原文保留；原R5历史121/11/2不改。[状态更新](docs/pi-1.5-handoff/lead/schema-nine-fix/STATUS-UPDATE.json)。
- **UNKNOWN**：最终APK及手机/平板仍须绑定新资产；恢复包assetVersion须高于实际候选（本候选至少15），不沿用旧14恢复探针。完整2019、自定义vocabulary及真实浏览器未验；其他12行继续开放。
- **FACT**：补齐[C3-R4 v2既有独立审核报告](docs/pi-1.5-handoff/lead/C3-R4-v2-independent-audit/REVIEW.md)；固定重放重复终态14.417不翻倍、单文件runtime11通过。它不关闭C3，最新large/interrupt阶段结果仍待该任务回交。

## 2026-11-05 — C1接收C4冻结证据，098/115保持部分

- **FACT**：[接收说明](docs/pi-1.5-handoff/C1-R5/c4-receipt-20261105/REVIEW.md)核对C4冻结366项、实际JSON语言服务80个hover/142个completion与71实例及9对照；最新C3 v2的11消费者/25资产及APK字节绑定对应。没有重跑服务、App检查或构建。
- **INFERENCE**：098的81顶层文档行与特殊路径层级、115的71空说明属于已取得的真实消费结果；精确支持范围或具体字段修复仍待决定，原两行owner和部分状态保持，总表134行121／11／2不变，不计为44个App缺陷。
- **FACT**：旧正式平板只读页面不代替候选保存；候选安装拒绝及C4清理审批拒绝均保留且未绕过。跨进程丢更新留原C4任务，不新增C1编号、不自行改EngineService；本轮未提交git。

## 2026-11-05 — C1-R5接续：13类条件登记与范围待判

- **FACT**：134行121／11／2及原owner状态保持；13行按设备4、配置消费2、授权4、外部平台2、schema范围1核对。[分类及关闭材料](docs/pi-1.5-handoff/C1-R5/continuation-20261105/REMAINING-13.md)与原OPEN-ITEMS/完整表一致，不新增第135行。
- **FACT**：[schema决策说明](docs/pi-1.5-handoff/C1-R5/continuation-20261105/SCHEMA-DECISION.md)直接复用9反例/消费者材料并交leader，尚未接受范围；[新证据登记](docs/pi-1.5-handoff/C1-R5/continuation-20261105/NEW-EVIDENCE.md)回源C3手机主包和C4两份静态清单，未把阶段材料当对应行验收。
- **FACT**：原R5交付复用，无基线重建、产品修改、App检查、GC、9例或benchmark新执行；设备/账户/目标平台均未操作。原规则足够，不加永久规则；仅在后续真实结果或明确范围记录到位时更新状态。

## 2026-11-05 — C1-R5两行范围核准复核

- **FACT**：333项文件、331个ZIP成员及17份源码回源核对；仅ai-016/schema-007状态变动，原编号/owner保持，121本地/11部分/2未知。六阶段原始结果与退出码对应，规范仍4204/4213。依据：[leader复核](docs/pi-1.5-handoff/lead/C1-R5-review/REVIEW.md)。
- **INFERENCE**：接受两行限定本地范围，C1仍开放。下一步复用[R5后续交接](docs/pi-1.5-handoff/lead/C1-R5-review/NEXT.md)，收13行真实平台/账户/设备/消费者及schema范围证据，不重复已完成本地实验。
- **FACT**：本轮没有产品修改、构建、设备操作或新临时根；原清理拒绝保持，Linux删除归因未改写。


## 2026-11-05 — C1-R5原范围核准、官方基准与外部交接

- **FACT**：134行保留原编号/原owner，现121本地/11部分/2未知；原15行增量全保留，13行仍开放。[R5报告](docs/pi-1.5-handoff/C1-R5/REPORT.md)及清单可回源；R4 482/续做185/R3 736项匹配，已应用文档修正不重复叠加。
- **INFERENCE**：ai-016按四类有界片段独立性修订本地，完整诊断预算另项待定；schema-007按固定Linux官方六阶段实际退出0修订本地。Windows失败保留，9个规范差异和schema-001部分状态保留，不据采样推全局复杂度。
- **FACT**：ARM32/macOS任务、四行OAuth用例、C3四行及C4两行/44路径已交付；较新C3冻结600项和主包已回源，25资产中相对C1的2项既有CRLF差异单列。本轮C1产品修改/App检查/构建/设备/授权0，复用原C1 analyze零问题与63/63。
- **UNKNOWN**：真实平台、账户、最终设备/消费者及schema范围仍缺证据。归档复核后Windows临时根删除被自动审批拒绝且保留，Linux独立根复读不存在但删除归因未知；不重试拒绝目录。详见R5清理记录。

## 2026-11-05 — C1-R4续做复核与15行分派

- **FACT**：原482项和续做185项哈希匹配；leader独立6次本地HTTP/GC、9项schema已知差异复现通过，已查看CJK可见截图。状态维持119本地/12部分/3未知，不把预期失败当规范通过。依据：[复核](docs/pi-1.5-handoff/lead/C1-R4-review/REVIEW.md)。
- **FACT**：直接应用原REPRO路径修正并核验预期字节；去掉续做表无指令来源的benchmark禁止归因，清单同步，产品未改。已写[C1-R5提示词](docs/pi-1.5-handoff/lead/C1-R4-review/C1-CONTINUE.md)及[C3/C4交接](docs/pi-1.5-handoff/lead/C1-R4-review/CONSUMER-HANDOFF.md)。
- **UNKNOWN**：15行按真实平台/授权、设备/消费者及契约/基准继续关闭；完整诊断预算、固定上游限制与实际移动迁移缺陷须分别核准。

## 2026-11-05 — C2-R4宿主增量、环境与许可文本补证

- **FACT**：55项新增与1633项resume哈希匹配，9项宿主断言重算通过；两份Android CLI一致并核对ELF。leader原生及Desktop Commander实际ADB均列出一台手机、加速检查可用，本轮未操作设备或启动模拟器。依据：[复核](docs/pi-1.5-handoff/lead/C2-R4-review/REVIEW.md)。
- **FACT**：按15个crate的确切提交取回上游许可文本候选，补7工作区包根LICENSE映射；核对嵌套固定npm内有运行时及TypeScript WASM。已修历史报告入口及补证索引，产品未改。
- **UNKNOWN**：Android初始化/诊断、部署生命周期、13工具、实际分发闭包及两设备仍需运行和审核证据；[C2-R5完整提示词](docs/pi-1.5-handoff/lead/C2-R4-review/C2-CONTINUE.md)建议gpt-6.1-terra/xhigh。

## 2026-11-05 — C3-R3复核与取消真实帧反例

- **FACT**：2,159项交付哈希、最终599项源码、七个C1文件及主/诊断APK资产校验通过。输入区真实widget检查旧码失败、修后通过。依据：[leader复核](docs/pi-1.5-handoff/lead/C3-R3-review/REVIEW.md)。
- **FACT**：直接重放诊断设备原始帧，取消末条助手终稿将三张工具卡变为零；显式补入中止标记的反事实组保留三张，未冒充产品修复。已修报告未知项描述，新增[C3-R4完整提示词](docs/pi-1.5-handoff/lead/C3-R3-review/C3-CONTINUE.md)，建议gpt-6.1-terra/xhigh。
- **UNKNOWN**：实际页面取消接线、取消失败/超时及恢复、六包资源与平板仍须新候选证据。共享App未改，本轮未装机或操作设备。

## 2026-11-05 — C1-R4本地增量续做

- **FACT**：134编号不变，52行增量处置后为119本地/12部分/3未知；本轮37行新增本地满足，仍15行开放。真实运行、失败原始日志、补丁链及来源/依赖/资产hash见[C1-R4报告](docs/pi-1.5-handoff/C1-R4/REPORT.md)。
- **FACT**：共享App未改，七文件与R2一致；本轮未重跑App analyze/63逻辑，直接回源未变源码对应的R3检查。当前C3 final-ui新候选七文件已含R2，不能继续套用旧候选缺修复结论。
- **UNKNOWN**：设备/外部OAuth、C4消费、Pi完整diagnostics契约、官方9项规范失败及benchmark仍按[逐行剩余判据](docs/pi-1.5-handoff/C1-R4/OPEN-ITEMS.json)执行。本轮无设备和外部授权操作。

## 2026-11-05 — C1-R3证据复核与交接修正

- **FACT**：736项交付哈希匹配，覆盖82本地/23部分/29未知，七文件与R2一致；leader独立复跑三组新增探针退出0。修正17条历史前缀、4条输入描述及生成脚本，提供652字节等价README补丁。依据：[复核及原始证据](docs/pi-1.5-handoff/lead/C1-R3-review/REVIEW.md)。
- **FACT**：指定C3候选源码归并器仍为C1v1，缺R2 delta；已写[C1-R4提示词](docs/pi-1.5-handoff/lead/C1-R3-review/C1-CONTINUE.md)及[C3组合提示词](docs/pi-1.5-handoff/lead/C1-R3-review/C3-CONTINUE.md)，分别建议gpt-6-astra/xhigh、gpt-6.1-terra/xhigh。
- **UNKNOWN**：52行剩余断言、最终组合设备验收及外部OAuth仍需对应运行证据；本轮没有修改共享App或操作设备。

## 2026-11-05 — C1-R2归并修复独立复核

- **FACT**：2955项输入哈希匹配；独立同帧旧码255→新码0、新六案与旧304次重放通过，七文件与交付一致。找到并核对旧README字节，已纠正材料缺失结论。依据：[复核](docs/pi-1.5-handoff/lead/C1-R2-review/REVIEW.md)。
- **UNKNOWN**：最终C3组合与Android、外部授权及剩余逐行要求仍需补证；[C1-R3与C3集成提示词](docs/pi-1.5-handoff/lead/C1-R2-review/CONTINUE.md)已交接。未改共享App，未绕过原清理拒绝。


## 2026-11-05 — C3-R2独立环境与完整检查补证

- **FACT**：140项交付哈希核对；同Dart路径的exit17和WebSocket实测通过。重建W3→W4 v2→stable→C3状态补丁，analyze0、完整logic62/62退出0、两份Flutter runtime共33项通过退出0；未弱化资产断言。锁差异仅行尾，已更正旧说明。依据：[C3-R2复核](docs/pi-1.5-handoff/lead/C3-R2-review/REVIEW.md)。
- **UNKNOWN**：原worker环境根因、最终APK、Android取消恢复/startup/内存及两设备仍缺；[C3-R3完整派发](docs/pi-1.5-handoff/lead/C3-R2-review/C3-CONTINUE.md)已更新。原清理自动审批拒绝未绕过，共享App未改。


## 2026-11-05 — C2-R3复核、真实LSP修正与离线交付

- **FACT**：63项输入哈希匹配；leader取得固定官方LSP/TypeScript包，修复探针URI比较和诊断能力声明。真实stdio LSP及官方归档包离线重建复跑均退出0，定义/三处引用/TS2322均验证。依据：[复核](docs/pi-1.5-handoff/lead/C2-R3-review/REVIEW.md)。
- **UNKNOWN**：Android CLI、Android LSP/lens13工具与完整分发许可闭包仍缺证据；[新派发](docs/pi-1.5-handoff/lead/C2-R3-review/C2-CONTINUE.md)要求先核实执行环境并复用离线材料，避免重复准备轮次。共享App未改。


## 2026-11-05 — C1交接复核与轻度修补

- **FACT**：1894项交付哈希匹配，原始162条实验轨迹复核、304次归并重放独立通过；四案压缩计数与实际入口栈/发送记录一致。新增空重放拒绝补丁并验证红绿结果，补齐开放项遗漏。依据：[C1复核](docs/pi-1.5-handoff/lead/C1-review/REVIEW.md)。
- **UNKNOWN**：完整Android、SettingsManager写回、SDK类型与其余逐行要求未闭合；[C1-R2提示词](docs/pi-1.5-handoff/lead/C1-review/C1-CONTINUE.md)已整理。C1原临时目录删除自动审批拒绝未绕过；本轮未修改共享App。


## 2026-11-05 — C2-R2交接复核与C2-R3派发

- **FACT**：C2-R2的100项及C2的115项输入哈希全部一致；leader原生ADB查询双设备、Git官方tag、curl官方Rust入口、npm语言服务器元数据均成功。增加并实跑环境检查入口，修正README的历史脚本复跑边界。依据：[复核记录](docs/pi-1.5-handoff/lead/C2-R2-review/REVIEW.md)。
- **UNKNOWN**：原worker环境失败根因、实际Android构建/语言服务/13工具及资源测量仍未关闭。已整理[C2-R3提示词](docs/pi-1.5-handoff/lead/C2-R2-review/C2-CONTINUE.md)；C3状态不变。


## 2026-11-05 — C3阶段性交付复核

- **FACT**：293项输入哈希全部一致；状态补丁隔离check/apply退出0，两个文件与交付副本一致，状态专项和手机完成样本解析独立复跑退出0。已修合成凭证测试误阻塞及早期设备措辞；依据：[C3复核](docs/pi-1.5-handoff/lead/C3-review/REVIEW.md)。
- **UNKNOWN**：最终补丁设备回归、完整逻辑套件、取消恢复、六包慢启动/内存、平板安装和测试记录清理仍未关闭；[C3-R2完整续做提示词](docs/pi-1.5-handoff/lead/C3-review/C3-CONTINUE.md)已整理。旧临时目录删除审批拒绝保留，未绕过。


## 2026-11-05 — C2阶段性交付复核

- **FACT**：115项输入哈希核对一致、测试夹具补丁独立check退出0；接受Windows研究材料，Android产品适配未完成。lead复查ADB退出0、双真机在线；修复设备脚本覆盖日志/无条件启动前台服务的问题并实跑。依据：[C2复核](docs/pi-1.5-handoff/lead/C2-review/REVIEW.md)。
- **UNKNOWN**：原执行环境socketpair错误根因及Android13工具能力仍待C2-R2；[续做提示词](docs/pi-1.5-handoff/lead/C2-review/C2-CONTINUE.md)已交接。


## 2026-11-05 — W4 leader复核、局部修复与重新派发

- **FACT（历史分工，已被本节后续更正）**：用户曾取消外部派发，当前 lead 接手修复。校正报告验收边界、配置写入归属与证据哈希；隔离合并 W3 + W4 v2 并修非顶层对话框关闭，analyze 0 / 逻辑62/62。依据：[复核记录](docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md)。
- **UNKNOWN**：完整 Android 功能及正式包/双真机/恢复验证待实跑；目前不可称升级完成。


- **FACT（最新分工）**：按用户新指令，leader收口轻度修复，复杂工作按[六份完整提示词](docs/pi-1.5-handoff/lead/W4-fix-dispatch-2026-11-05.md)派发。已归档stable补丁、单独startup候选、三项运行测试和状态专项；当前完整logic补跑未收齐结束记录，不沿用历史62/62。双真机已连接并只读核验，未升级；用户允许主动切换应用。完整依据见[复核报告](docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md)。

## 2026-11-05 — pi 1.5 W4：协议/宿主适配 + 六包 + Android 受控验证

- **FACT**：W4 三份交接完成（[W4 索引](docs/pi-1.5-handoff/W4/README.md)）：W4-PROTOCOL（11 项探针+P-M、1.3→1.5 差异、宿主改动 file 级）、W4-PACKAGES+proposals（六包五格、A 路线、W6-A 清单）、W4-E3（API36 x86_64 模拟器 + ARM64 translation、debug 包、pi 1.5.0/assetVersion 13 实跑、六包装载注册与部分核心操作、宿主补丁行为）。补丁 v2 `ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282` 对 pipocket HEAD `7182ed9` `git apply --check` 退出 0；隔离副本 `dart analyze` 0、`tools/run-logic-tests.ps1` **62/62**；三任务均未改两仓库跟踪文件、未提交、无真实计费、无物理设备。
- **FACT**：独立复核（w4-review fresh 上下文回源；[REVIEW.md](docs/pi-1.5-handoff/W4-review/REVIEW.md)）无 BLOCKER；初版补丁 MAJOR-1（web-access Android 提示读错 `path`，应读 `sourceInfo.path`）/MAJOR-2（`/curator` 误判浏览器降级，源码仅切 workflow 配置）已修入 v2；MAJOR-3（用户 `.pi/agent/models.json`/`mcp.json` 在会话窗口内被改写（写入进程未确定），W1 十个 guard 内容仍 MATCH）归属 UNKNOWN，已在 [W4 验收记录](docs/pi-1.5-handoff/lead/W4-acceptance.md) 对账，不声称“未写用户配置”。ChatGPT 外部审核（Codex subagent）产品错误不可用，已如实替代为 fresh 上下文独立复核。
- **FACT（真实错误保留）**：模拟器 2G RAM node 堆 OOM（RAM 3G + `NODE_OPTIONS` 规避）；pi-subagents 在嵌入 Termux libnode 下 `os.tmpdir()` EACCES（`TMPDIR`/`PI_SUBAGENTS_TEMP_ROOT` 规避），正式包策略交 W6-A；Flutter launcher `.home` 失败改用 gradlew；首轮宿主夹具 select 未点击 cancelled 未归因。
- **UNKNOWN**：物理手机/平板、正式包/签名/覆盖升级/回滚与恢复包、lens Android 原生工具、subagents 真实委派/后台、web-access 真实联网、powerline 可见主功能、P-Q/P-Q-C/P-Q-S、P-I、P-A 500KiB/abort 等待验材料；W6-A 按 W4-E3 §10 回归，W5 第二期未开始。

## 2026-11-04 — W3 候选资产独立复核

- **FACT**：128项交接哈希、7项资产哈希、6,418个归档文件核对一致；123条依赖记录与121个归档包对应。独立模块入口、基础协议、调整副本cwd后的旧会话以及真实资产升级/故障恢复/旧包重装均退出0。依据：[W3复核](docs/pi-1.5-handoff/lead/W3-review.md)。
- **FACT**：直接修复run.py复跑路径及关键检查退出码处理，更新报告与哈希；候选资产未变。派发版已绑定W3，W4可在隔离副本继续。共享App状态清单未变，本轮临时目录已清理。
- **UNKNOWN**：Android、六包完整功能、真实服务和签名恢复APK仍待W4/W6-A；58/58与analyze是本轮核对过的W3原始记录，未独立重跑整套。

## 2026-11-04 — W1 交接复核与补正派发

- **FACT**：核对 W1 两份副本的10个文件、当前10个桌面 guard、六包版本及 lock integrity；读取临时原始日志与仓库摘要，未重跑引擎。证据见 [W1 复核](docs/pi-1.5-handoff/lead/W1-review.md)。
- **INFERENCE**：W1 作为研究输入接收；原复核发现 R1–R4：运行材料未归档、主功能验收边界、clear 帧判断和超时归因。随后按用户指示由 lead 直接修正 W1 报告/备份并归档原始材料，派发版已改为读取修订输入，不再派发 W1-F；App 未改。

## 2026-11-04 — pi 1.5 的 W0-F / W2 交接复核

- **FACT**：W0-F 9 份交接文件哈希一致，补丁5个区块可逐字节复现修订审计 `3f8c932cdf45a7a78f8fd15e2372a26e03ad89a50dfcfead911251e8d56205ee`；377条矩阵仅 ai-033 实现链接调整，三个相关官方源码哈希与行数复核一致。共享原审计仍为 e6ce… 版本，留待 W6 合并。
- **INFERENCE**：W0-F 两项文档补正可以关闭，W3 可直接以修订副本作为输入；动态兼容继续由 W1/W3/W4 验证。W2 接收为研究基线，尚未达到选型及设备验收条件；依据与边界见 [独立复核](docs/pi-1.5-handoff/lead/W0-F-W2-review.md)。
- **FACT**：W2 14个输入快照核验一致；四个精确版本解析器候选的官方归档、直接依赖与许可证文本匹配。原生非图片64KiB入口限制、两个 Office 候选与 archive 4.x 的约束冲突已回源；完整依赖、真实样本、体积及设备资源仍未验证。
- **FACT**：[派发版 v3](docs/pi-1.5-dispatch-v3-2026-11-04.md)已绑定 W0-F 修订副本与 W2 研究报告，补充 W3 在 W1 未交付时的验证边界，以及第二期 W5 先验证候选再接入的步骤；开放项登记 TODO。本轮仅更新协调文档与复核证据，没有修改应用、安装依赖、构建、操作设备或调用计费模型。

## 2026-11-04 — v1.4.4 / 253 审查修复正式发布闸门

- **FACT**：功能冻结 `pipocket` 提交 `defc5833a05aca41d87a93c0cf06318e4df797c1`；正式 APK 构建提交 `721544d558d359c8b3ec0d7746c75da0fbb8619c`。冻结后只改 release ABI/签名校验配置和文档。
- **FACT**：正式 APK `pipocket/releases/pipocket-v1.4.4-reviewed-arm64-release.apk`，78,463,858 B，SHA256 `ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7`。包名 com.pipocket.pipoc，1.4.4/253，debuggable=false，正式签名，仅 ARM64；verify-release、ZIP、16KB、备份/FGS、设备回拉一致均 PASS。
- **FACT**：修复并冻结：运行时代际/启停/退出末帧 Broken pipe 清理；会话/工作区串行与归属校验；run gate、ack/draining/watchdog 与停止切换；配置严格读取、原子写和路径/日志脱敏；SAF 路径/原子导入/配额/孤儿恢复；pi/npm 联合事务、重置逃生口和 quarantine 最近一份保留；大字体导航；后台崩溃延期至前台恢复及 FGS 失败清理。
- **FACT**：冻结前回归 runtime 134/134、logic 58/58、analyze 无问题。正式包在新建 API 36 phone AVD 完成首次资产安装、组合 marker、pi 启停、FGS isForeground/通知 1001、停止清理、会话/聊天/设置、1.5 倍字体导航冒烟；无模型调用、未覆盖正式平板数据。
- **FACT**：3D.2 ACCEPTED_RISK 已由使用者于 2026-11-04 接受：完整备份恢复/迁移、实际 SAF provider/真实磁盘满、手机 TalkBack 完整语义、系统级 FGS 拒绝补偿及 OEM 后台行为。缓解与已知限制见 [发布风险表](pipocket/releases/REVIEW-RISKS-v1.4.4.md)。AAB=N/A，仅 APK 侧载。
- **FACT**：版本与证据：[VERSIONS](pipocket/releases/VERSIONS-v1.4.4.md)、[正式闸门记录](pipocket/verification/release-gate-2026-11-04/README.md)。下方旧版「当前」口径属于历史时点，以本节为本轮发布记录。

> 本文件 = 做过哪些修改 / 版本回顾。**排序方向：按日期倒序（最新在上）**。
> **单一权威源声明**：**本文件是项目进度的唯一权威源**；进度只写本文件（+ `pipocket/docs/progress.md`
> 过程明细、`acceptance.md` 验收结论），**禁止**在根 `项目记忆.md`、`.workbuddy/memory/**` 等处并行维护
> （历史双源漂移，见 [LESSONS.md](LESSONS.md)）。根 `项目记忆.md` 已归档为
> `archive/项目记忆-2026-09-20_2026-09-29.md`，其内「唯一权威进度源」等反向声明作废（见 [archive/README.md](archive/README.md)）。
> 相关：[PROJECT.md](PROJECT.md) ｜ [MEMORY.md](MEMORY.md) ｜ [TODO.md](TODO.md)。
> 规范原文归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。

> 已更正（2026-10-09）：原「progress.md 当前基线 = **phase-84 / v1.1.7/119**」→ 曾改「**phase-86 / v1.1.10/122**」
> → **现以本文件代码基线节为准：phase-117 / v1.1.75 / 187，代码 HEAD `8b06297`**（`:16,32`）。
> ——该文件第 3-6 行表头落后于自身后文（`:2235` 已是 phase-86），属文件内自相矛盾。（progress.md:3-6,2235）

## 2026-11-03 第 2 轮审查补充：R04 / R05 / 退出末帧受控复现（未改生产代码）

- **FACT（独立 UI 实验）**：搭建临时 Flutter widget 环境，实际点击原 Shell 导航、启停按钮、会话 A/B，并从原 PiComposer 发送 `/cd B`；固定响应由真实本地 Dart 子进程提供。三组均取得按钮/输入状态、事件顺序和对应错配终态的成功断言；分组日志、成功/失败记录及夹具哈希见 [_scratch/runtime-widget-2026-11-03/README.md](_scratch/runtime-widget-2026-11-03/README.md)。
- **FACT（UI 实验边界）**：原宽屏 debug 标题 Row 有布局异常，临时副本仅移除标题 Spacer 才继续交互；按钮/状态方法未改，生产代码未改。最终 cross 暂停/释放原 stop 延迟后续，保留此前窗口未命中的运行；不能以测试时钟推断真实手势速度。**INFERENCE**：R04/R05 保持 P2，真实安卓及发生率仍 UNKNOWN；未动平板、未调用模型。

- **FACT（UI 调用链复核）**：检索 65 个 Dart 文件并核对与 ZIP 字节一致；审阅 18 个文件的入口/保护/调用链片段。引擎整页和侧栏分别持有局部 busy，Shell 导航不受其限制；普通会话点击不设切换锁；工作区卡片和聊天 `/cd` 不拦 starting。目录选择器是覆盖路由，但不停止既有启动 Future。完整 `file:line` 证据见 [_scratch/runtime-ui-callchains-2026-11-03/README.md](_scratch/runtime-ui-callchains-2026-11-03/README.md)。
- **INFERENCE（级别更新）**：R04 从前轮 P1 建议调整为 P2，R05/R05-start 维持 P2；代码可达性已补强，尚无高频证据，不能按受控 5/5 推定日常发生率。**UNKNOWN**：真实 UI 窗口命中率及安卓后果。本次未执行 UI/运行时测试、未改生产代码、未连接平板或调用模型；前轮 45+25 次结果只回源核验。

- **FACT（后续补测）**：新增 5 个用例 × 5 次 = 25 次有效断言；stop 的原始 300ms 等待中重启，旧 stop 直接 kill 新进程（R04-C），5/5；启动捕获 cwd=A 后进入 B，启动参数仍为 A、配置目录为 B（R05-start），5/5。顺序启停、启动前选 B、cwd 捕获前选 B 三组正常对照各 5/5。证据 [_scratch/runtime-races-2026-11-03-followup/README.md](_scratch/runtime-races-2026-11-03-followup/README.md)，原 45 次记录保留。
- **FACT（补测边界）**：本次用进程替身记录原方法传入的 kill/cwd，工作区读写校验使用真实临时目录；没有真实 Node/pi 或安卓界面证据。返回“下次启动生效”的文案已纳入结论，未误报为“已进入”。生产源码与 ZIP 一致，未连接平板、未调用模型；临时目录及测试进程残留均为 0。

- **FACT**：隔离运行原 ZIP 的核心方法体，9 个用例各 5 次，45 次有效断言完成；R04 两种启停交错各复现 5/5，R05 会话/工作区错配复现 5/5。证据与边界见 [_scratch/runtime-races-2026-11-03/README.md](_scratch/runtime-races-2026-11-03/README.md)、同目录 `results.json` / `trace.log` / `verification.json`。
- **FACT**：真实桌面 Dart 子进程的无换行尾帧正常时序 5/5 可收到；在 stdout 监听安装前退出的受控窗口，有/无换行各 5/5 被退出清理抢先撤销 RPC 关联。末帧结论收窄为清理顺序问题。
- **FACT**：生产目录未写入，复核 9 个源码与 ZIP 字节一致；不操作平板、不调用模型；测试进程及临时目录残留均为 0（`cleanup-verification.json`）。首轮无效替身/编译排错记录不计入最终结果。
- **UNKNOWN**：安卓端发生率、真实 UI 快速切换可达性及其他交错仍需独立测试环境验证；未宣称真机复现，未交付修复或 APK。

## 2026-10-28 v1.4.4 / 253：会话批量多选（删除 / 导出 ZIP / 克隆 / 加前缀重命名）——**平板已装**

> 交付记录 [pipocket/releases/VERSIONS-v1.4.4.md](pipocket/releases/VERSIONS-v1.4.4.md)；
> 证据 `_scratch/batch-select-2026-10-28/`（README + shots + uiautomator XML）；
> 用户需求（2026-10-28）：「会话和聊天窗口需要做会话批量选择多选操作功能，现在平板上操作」；
> 用户拍板：四项批量操作全要、**只改长按**进入、范围 = 聊天窗左侧会话列 + 会话页、构建并装机验证。

1. **多选状态机（TDD）**：新增纯 Dart `app/lib/session_selection.dart`（begin/toggle/selectAll/prune/clear）+
   `app/test/logic/session_selection_test.dart`（先 RED：模块不存在；后 12 条断言全绿）。
2. **列表交互**：`ui/sessions_page.dart`（同时服务「会话」页与平板聊天窗 272dp 会话列）——
   长按卡片进入多选并选中该项；多选态点按切换；卡片勾选圈 + 强调描边；顶栏「已选 N / 全选（全选后变取消全选）/ 取消」；
   底部操作条「删除 / 导出 / 克隆 / 重命名」；仅选中 1 个时追加「更多」，保留原单会话菜单（继续/重命名/克隆/分叉/导出 HTML/删除）。
   搜索或「只看当前工作区」过滤后自动裁掉不可见选中项。
3. **四项批量操作（真机全过）**：
   - **删除**：确认框列前 3 个标题 + 剩余数；逐个删；含当前会话时新建空会话重新锚定。
   - **导出**：逐个切过去导出 HTML，打包 ZIP 后走系统「另存为」（SAF 一次只能存一个文件）。
   - **克隆**：逐个切换克隆；**重命名**：填前缀后逐个 `set_session_name`；两者结束后切回原当前会话。
   - 操作期间显示「正在克隆 2/2…」等进度并禁用卡片/操作条。
4. **成功位修复**：`SessionManager.renameSession` 补 `_ensureRpcOk`（引擎拒绝不再假成功），`finally` 保证 `backTo` 切回。
5. **前缀尾空格修复（重建）**：`_askPrefix` 原来对输入 `trim()`，会把「归档 · 」的尾空格吃掉（变成「归档 ·标题」）；
   改为只拒绝空白输入、原样返回。首建已装后复测发现 ⇒ 修复并重建；最终产物 **77,876,582 B** / `60c6f7c4…7eca2c`
   （首建 `5586639f…f329d` 已被取代）。
6. **闸门/产物**：`dart analyze` 0；逻辑 **56/56**（新测试 +12 断言）；release APK **77,876,582 B** /
   sha256 `60c6f7c4…7eca2c`；`zipfile.testzip()` 通过；平板 **2026-10-29 00:09:58** 覆盖装（数据保留），
   设备回拉 `base.apk` = 镜像 = `releases/` 三处同哈希；**零模型调用**。
7. **未做/UNKNOWN**：手机未装 v1.4.4（仍 1.4.3/252）；AAB 未打；批量删除「含当前会话」分支与流式中途批量操作未实测。

## 2026-10-21 v1.4.3 / 252：Play 前台服务（FGS）合规修复（**双端已装**）

> 交付记录 `pipocket/releases/VERSIONS-v1.4.3.md`；证据 `_scratch/saf-2026-10-20/shots/130–137-*`；
> 审计报告 `.scratch/play_policy_insights_88202d87-aa01-45a4-8be8-c67cea737f62/compliance_report.md`。

1. **通知权限（FACT 缺口）**：Android 13+ 从未请求 `POST_NOTIFICATIONS`（手机实测 `granted=false`），前台服务通知不可见。
   新增纯判定 `shouldRequestNotificationPermission`（API 33+ 且未授权）+ `notificationState` / `requestNotificationPermission`
   两个原生方法；引擎启动后请求。**真机**：首次启动弹窗，点允许后 `granted=true`，通知栏出现「Pi 引擎运行中」。
2. **START_STICKY 空转（FACT 缺口）**：系统杀进程后 Service 自动重启、无引擎却 `startForeground`。
   改为 **START_NOT_STICKY** 并删除「已被系统停止」前台分支；`am force-stop` 后无 ServiceRecord，重开 App 由 `engine_active` 自动恢复。
3. **specialUse 说明扩写**：manifest `PROPERTY_SPECIAL_USE_FGS_SUBTYPE` 改为完整理由（本地子进程 / 长任务 / 无标准类型 / 通知可见）。
4. **TDD/闸门**：先写 `notification_permission_test`（RED：模块不存在）再实现；`dart analyze` 0 / 逻辑 **55/55**；
   APK 77,847,794 B / `0afc0fb5…d6da97`；AAB 88,411,790 B / `9e49e56f…3164d`；zip 均通过。
5. **装机**：手机 1.4.3/252（03:02:34，数据保留）；平板未连接，仍 1.4.2/251。
6. **未做**：Play Console 提审材料。~~平板补装~~ 已于 03:42:21 完成；~~AAB strip 警告~~ 根因 = SDK 缺 `cmdline-tools`（apkanalyzer 找不到 build-tools），补装后构建 **exit 0**，AAB 哈希不变。

## 2026-10-20 v1.4.2 / 251：SAF 上架合规 + 中止保留「半截 + 提示」+ A26 工具卡语义 + 主题-引擎结论（**双端已装 release；手机 2026-10-21 补装**）

> 交付记录 `pipocket/releases/VERSIONS-v1.4.2.md`；证据 `_scratch/saf-2026-10-20/`。用户四项：① SAF 上架；② 中止保留半截；③ 主题是否影响引擎；④ 清掉未做/未验证项。

1. **SAF 存储合规**：工作区根 = App 专属外部目录（免权限）；系统目录经 `ACTION_OPEN_DOCUMENT_TREE` + `DocumentsContract` 递归**一次性拷贝**进 `files/imported/<name>`（不改内容 URI 语义，复述 D24 判定）；旧 `/sdcard` 工作区启动校验，不可用则回退并留 `workspace.legacy` 提示。
2. **导出全走系统「另存为」**：`saveFileViaSaf`（`ACTION_CREATE_DOCUMENT`）覆盖诊断包 / 会话 HTML / 引擎 HTML；**补上最后遗漏** —— 引擎页「引擎日志」卡原仍直写 App 目录，已与诊断包按钮统一。真机保存诊断包 26,476 B（`sk-`/Bearer 0 命中）+ 聊天 HTML 345,010 B。
3. **中止「半截 + 提示」持久化**：`ChatReducer.absorbMessage(..., notifyFailure: true)`；历史回放（`get_entries`）按 `errorMessage` / `stopReason∈{error,aborted}` 补提示。修复前重启后只剩半截、提示消失（真机 16-persist-notice.png）；修复后 debug + release 各复验通过（`58-bottom.png` / `71-release-mid.png`）。
4. **A26 工具卡语义**：`PiToolCallCard` 标签 `工具 <tool>，<状态>[, 耗时]`；平板历史回放 dump 命中 `工具 bash，执行失败\nCommand aborted`（`51-toolcard.xml`）。手机窄屏「运行期卡片」语义仍为 **UNKNOWN**（手机已于 2026-10-21 装 v1.4.2，但未复测运行期）。
5. **主题是否影响聊天引擎**：**不影响**。22 套切换只改 UI token/重绘；引擎 PID、会话文件、RPC 帧不变（证据 `_scratch/theme-engine-2026-10-20/`）。
6. **闸门/产物**：`dart analyze` **0**；逻辑 **54/54**；release APK **77,846,722 B** / sha256 `50086eaa…a306`；AAB **123,818,556 B** / sha256 `f8b63a58…4901a`；APK/AAB zip 校验通过；`releases/` ↔ 镜像 ↔ 平板回拉 `base.apk` 三处哈希一致；平板 release 装机 **15:00:55**，`firstInstallTime=2026-09-26 12:41:19` 未变。
7. **清理/未做**：SAF 夹具、Termux 夹具、10-10 探针 `dlonly/defonly.jsonl`、4 个测试会话目录、设备 XML 全部删除并复读空态；`workspace.legacy` 黄条经 App 内重选同路径清除。**未做**：Play Console 上架材料（FGS specialUse 声明/演示视频、Data safety、商店页）；AAB 的 NDK strip 警告未复核；手机未更新（> 已更正（2026-10-21）：手机已于 02:10:31 补装 v1.4.2 / 251，数据保留）；DocumentsUI 在 HyperOS 3.0 禁止选内部存储根（用户侧限制）。

## 2026-10-20 v1.4.1 / 250：资产 12（pi 1.3.0 + docs）+ debug 包与双端装机 / 零成本回归（**release 候选；双端已装**）

> 交付记录 `pipocket/releases/VERSIONS-v1.4.1.md`；证据 `_scratch/release-2026-10-20/`。用户决策：保留 v1.4.1、scout 用 DeepSeek 官方 flash + 关思考。

1. **资产 11 → 12**：pi 仍 1.3.0，补入 docs（`pi-apk/docs`、`undici/docs`、`yaml/doc`、`bignumber.js/doc`）；解包 `diff -rq` 仅 docs 差异，无运行期代码差异；`pi.tgz` **14,712,812 B** / sha256 `8962943c…2b17`。
2. **闸门/产物**：`dart analyze` **0**；逻辑 **54/54**；release **77,854,290 B** / sha256 `0a5a0d5b…a6ba` / zip 通过；三处哈希一致（`releases/` ↔ 构建镜像 ↔ 平板回拉 `base.apk`，release 安装时 10:48）。
3. **平板**：release 装机 `1.4.1/250 @ 10:48:41`；debug 包（改用发布证书签名）`11:06:46` 覆盖安装，`firstInstallTime=2026-09-26` 未变（数据保留），`flags` 含 `DEBUGGABLE`、`run-as` 可用；VM service `127.0.0.1:36417`（端口每次启动变化）。
4. **资产 12 落盘**：`files/pi-apk/.installed` = `assetVersion 12 / files 6291`（本地 11:08:41）；停止/启动引擎后 `pi` PID 11722 的 PPID = App；页面过期黄条消失。
5. **真实 scout**：`deepseek · deepseek-flash` + 思考关 ⇒ `agent=scout` **执行成功 6.8s**，9.4k tok / 缓存 93.5%，未修改文件；先前同 provider 的 401 未复现（当时根因 **UNKNOWN**）。
6. **工程/文档**：`android/app/build.gradle.kts` 的 debug 构建类型改用发布证书；`HASH-LEDGER.tsv` 补齐 v1.2.37–v1.4.1 共 **21 行**（136 个产物；此前表头声称已补、实际缺行）；`pipocket` HEAD 仍 `edc2768`（未提交）。
7. **手机装机**：release `1.4.1/250` 覆盖安装 `11:21:15`（`firstInstallTime=2026-09-26 14:27:43` 未变 ⇒ 数据保留）；
   设备回拉 `base.apk` sha256 `0a5a…a6ba` 与 `releases/`、构建镜像一致。
8. **手机资产 10 → 12**：过期黄条（设备 10 / 内嵌 12）→「重装引擎资产」（「已解压 800 个文件」）→ 黄条消失；
   引擎页 = pi 1.3.0 / assetVersion 12 / Node 26.4.0；停止/启动正常（RPC 10.0ms）。
9. **手机零成本回归（全 `$0.00`）**：模型搜索 `fla` → 5 条 flash；`/tree` 回执 0 tok；`/import` 用法回执 0 tok（真实导入未测）；
   空会话 compact ×4 统计零增量（toast 原文未捕获 = UNKNOWN）；MCP 增删 `probe-regress` 同轮清理并复读空态；会话 A↔B 双向切换记录一致；
   logcat 无崩溃/ANR。MCP `resources` 徽标手机 = UNKNOWN（无 resources server；模拟器已覆盖）。
10. **残余**：平板当前为 debug（正式交付需恢复 release）；MCP OAuth 成功态；`/share` 路由（TODO §A28）。
    > 产品观察：`pi mcp list --json` 对每个 server 实际建连（默认 60s 超时）⇒ 新增连不上的 stdio server 后列表页会阻塞约 60s（`_busy` 期间添加/刷新不可点）。

## 2026-10-20 v1.4.0 / 249：内嵌引擎 pi 1.1.0 → 1.3.0 + Scope B（**构建完成，待真机装机**）

> ⚠️ **未计交付**：平板/手机当前未连接；产物已构建并本地核验，装机复核后转正式交付。
> 交付记录 `pipocket/releases/VERSIONS-v1.4.0.md`；证据 `_scratch/pi130-2026-10-20/`、`_scratch/emu-2026-10-20/`。

1. **引擎资产 1.1.0 → 1.3.0（assetVersion 10 → 11）**：干净安装取包（`npm install @earendil-works/pi-coding-agent@1.3.0`）+ 静态闭包
   **21 根包 / 113 包 / raw 84.1 MB**；装配 6,532 文件 / 65.8 MB；`pi.tgz` **12,136,487 B** / sha256 `f2fd463a…cec9`。
   PC 冒烟：`--version=1.3.0`；RPC `get_state` / `get_session_stats` / `get_available_models` 全 success；无缺模块；`pi mcp list --json` rc=0。
2. **兼容性回源**：RPC 仍 **33 条**；`CURRENT_SESSION_VERSION=3`；`agent_settled.aborted` / `tool_execution_end.durationMs` 保留；
   `DEFAULT_TOOL_NAMES` 仍 read/bash/edit/write（`settings-manager.js:35`）。
3. **`contextUsage` 空值修复**：pi 1.3.0 重新返回 `get_session_stats.contextUsage`；键存在即权威，压缩后
   `{tokens:null,percent:null}` 不再回落累计 `tokens.total`（旧引擎无该键时才回落）。新增 `lib/context_stats.dart` +
   `context_stats_test.dart`（19 断言）；聊天页/引擎页统一走该口径。
4. **Scope B**：MCP 解析 `resources:true` 并显示 `resources` 徽标；模型选择器新增搜索（id/provider/name，空格分词 AND）。
   **`/share` 无 App 落点**：仅 TUI `modes/interactive/session-share.js`，RPC/CLI 均无入口 ⇒ 登记 TODO §A28。
5. **Kimi For Coding**：1.3.0 端点改为 `https://api.kimi.com/coding/v1`（Chat Completions）；provider 提示已加上「自定义 baseUrl 必须带 /v1」。
6. **闸门/产物**：`dart analyze` **0**；逻辑 **54/54**；version **1.4.0+249**（pubspec/app_version 三处一致）；
   ARM64 release **75,269,154 B** / sha256 `cfd3bcd7…cda9f` / `zipfile.testzip()=None`；core ABI = arm64（armeabi/x86_64 仅插件 lib）；
   **平板/手机未连接，未装机**；工作树已升 v1.4.0，`pipocket` HEAD 仍 `edc2768`（未提交）。
7. **模拟器（仅测试变体，不是交付物）**：x86_64 AVD + Termux x86_64 Node 26.4.0/bash 5.3.20；平板参数 2136×3200@400 / API 36；
   引擎 pi 1.3.0 运行（RPC 35.2ms）；模型搜索 `fla` ⇒ 仅 flash；MCP resources 徽标端到端；pi-subagents 零成本 doctor
   （扩展命令 ×21 → `setWidget subagent-async` → 卸载恢复 ×2）；假 key/测试会话/MCP 配置全部清理并复读基线。

## 2026-10-12 v1.3.8 / 248：除 21/22 外每套主题加「主题对应装饰图案」+ 交互区安全遮罩（用户新需求）

> 用户原话：「所有主题除了 21 和 22，背景加上与主题对应的装饰图片，图案不要挡住界面大部分有交互按钮的地方」。
> 交付记录 `pipocket/releases/VERSIONS-v1.3.8.md`（含 22 套图案全表）。

1. **现状**：改前 22 套只有 8 套带图案，**01/03–08/10–13/15 共 12 套是纯色**。
2. **实现**（沿用既有 `PiThemeBackground` + `_PiMotifPainter`，零新资产）：`PiMotif` 新增 9 种（`bentoGrid / softBlobs / hardDiag / flatShapes / layeredBands / softWaves / heroRays / storyArcs / leaves`）+
   12 套主题接上对应图案（21/22 按要求保持无图案）；**新增交互区安全遮罩**：图案先入独立图层，再用 `dstIn` 两向渐隐 ——
   垂直（顶部 10% / 底部 26%）与水平（左侧 6%，平板轨道）⇒ 顶栏、输入区、统计条、底部导航均为纯底色。
3. **验证**：逻辑测试 **53/53**（新增 `theme_motif_test` 75 断言：1..20 全覆盖、21/22 为 none、9 种新图案无死值）；
   真机（手机 1.3.8/248）抽样 01 便当盒（分块网格）与 04 新野兽派（硬斜纹）：图案在中部可见、**顶/底交互区干净**；
   验证后已切回 **02 瑞士极简** 并复读。产物 `B7294F7E…5FD1`（75,224,930 B，三处同哈希：releases / 构建镜像 / 手机回拉）。**平板未装**：> 已更正（2026-10-12 收尾）：原「设备未连接」→ 现「设备在线，但前台为 `com.android.systemui`，前台安全门拒绝，零操作」（依据 `adb shell dumpsys window`）。

## 2026-10-12 v1.3.7 / 247：修「打字时输入框离键盘太高」（手机用户报障；空隙 114dp → 47dp）

> 用户 2026-10-12 手机实测报障。前置 v1.3.6/246；引擎资产未动。交付记录 `pipocket/releases/VERSIONS-v1.3.7.md`。

1. **根因（FACT）**：手机壳层 `Column(Expanded(页面), PiBottomNav)` 里 `PiBottomNav` 恒占 **66dp**（`main.dart:151-153`），
   而聊天页底部又按 `viewInsets.bottom` 上移「统计条 + 输入区」（`chat_page.dart:1674-1678`），壳层已关全局 IME 缩放（`main.dart:192`）
   ⇒ **IME inset 被消费两次**，多出一个导航条高度的空隙。
2. **修法**：键盘弹起时手机分支**不渲染** `PiBottomNav`（`if (MediaQuery.viewInsetsOf(context).bottom == 0) …`）；横屏走 `PiRail`（自消费 inset）不受影响。
3. **真机像素量化（手机 1.3.7/247）**：键盘顶−输入框底边 **438px(114.3dp) → 189px(47.2dp)**，净减 **≈67dp = 一个导航条高度**；
   语义树佐证：弹键盘后底部导航 4 项由 `['引擎','会话','聊天','设置']` 变为 `[]`。剩余 47dp = 统计条（设计上在输入框下方）。
4. 闸门 analyze 0 / 逻辑 **52/52**；产物 `EDFF9FCF…E09E8`（75,217,898 B，双处同哈希）。**手机已装**；平板未装（设备未连接，且该分支不影响宽屏）。

## 2026-10-12 v1.3.6 / 246：A25 收口 —— 中止后工具卡显示「已中止」（两条真机判据全 PASS）

> 承 v1.3.4/244（A25 首版：执行期「运行中」卡）。用户 2026-10-12「做」授权定案。
> ⚠️ **v1.3.5 / 245 = 中间构建**（修根因①后装机验证仍未过，产物被 v1.3.6 取代）。交付记录 `pipocket/releases/VERSIONS-v1.3.6.md`。

1. **根因（回源引擎源码）**：abort 时 `agent-loop.js:429-438` 先发 `tool_execution_end`（`Operation aborted` + durationMs）
   ⇒ 卡片已被填成「已中止 + 耗时」；随后 `agent.js:364-377` 的 `handleRunFailure` 发 `message_end`（content **不含** toolCall）
   ⇒ reducer 的 `removeLast()` 把卡所在消息删掉，靠搬运兜底。**根因①** 搬运条件带 `output.isEmpty`（此时已有输出）⇒ 搬运为空；
   **根因②** 搬运只取 `_curAssistant`（卡片常在**已吸收的普通消息**里，此时已置空）⇒ 仍为空。两条均修（`chat_reducer.dart`）。
2. **真机（平板 1.3.6/246）**：执行期 `bash · 运行中 · 2.0s → 7.0s` **PASS**；停止后 t=2.9s 捕获 `bash · 已中止` **PASS**，
   截图可见工具卡保留 + 徽标「已中止」+ 入参 + 输出 `Command aborted`。
3. 闸门 analyze 0 / 逻辑 **52/52**（`pi110_features_test` 29→**50**，含两条帧序回归）；产物 `1087EF93…A4E0`（75,217,470 B，双处同哈希）。

## 2026-10-12 v1.3.4 / 244：A25 工具执行期间显示「运行中」卡（修 L72 时序缺口）

> 用户 2026-10-12「补上」拍板。前置 v1.3.2/242；引擎资产未动。
> ⚠️ **v1.3.3 / 243 = 中间构建**（A25 首版，装过平板验证，产物已被 v1.3.4 取代，不作为交付物）。
> 交付记录 `pipocket/releases/VERSIONS-v1.3.4.md`；测试基线 52/52（`pi110_features_test` 29→43）。

1. **改动（`chat_reducer.dart`）**：① `tool_execution_start` 若不存在同 id 工具体就**补一张「运行中」卡**；
   ② 幂等（同 id/同名已存在则复用，不叠卡）+ `message_end` 权威重建时对**在飞工具**保持 `runningTool=true`（避免闪成「执行成功 · 0.0s ✓」）；
   ③ `message_end` 重建时**搬运**「在飞 / 已中止」工具体（同 id/同名不重复）。
2. **真机验证（平板 1.3.4/244）**：**执行期运行中卡 PASS** —— `bash · 运行中 · 2.0s → 9.0s`（截图 + 日志）；
   **「中止 ⇒ 卡片显示已中止」仍 UNKNOWN**：点停止后 **2s 内卡片消失、此后 54s 采样不再出现**（终态只剩中止收据卡）⇒
   已定位为**独立缺陷**（中止路径吞掉在跑的工具卡），下一步开 `diagCompactFrames` 抓帧序列定案（见 TODO §A25）。
3. 闸门 analyze 0 / 逻辑 **52/52**；产物 `1F4F7924…7744`（75,217,138 B，双处同哈希、testzip 通过）；平板已装、**手机未装**（设备未连接）。

## 2026-10-11 v1.3.2 / 242：UI 文案口径修正（App 内 3 处 pi 版本文案陈旧）

> 发现路径 = C2 探索的平板只读取证（读到扩展页 `MCP 协议生态 · NEW (1.0.4)`）⇒ 回源发现 App 内硬编码 pi 1.0.4。
> 纯口径改动、无行为变化；引擎资产未动（assetVersion 10 / pi 1.1.0）。交付记录 `pipocket/releases/VERSIONS-v1.3.2.md`。

1. `settings_page.dart:1128`「MCP 服务器（pi 1.0.4 内建）」→「MCP 服务器（pi 内建）」；
   `:1134`「MCP 由内嵌 pi 1.0.4 的 `pi mcp` 命令管理」→「由内嵌 pi 的 `pi mcp` 命令管理」；
   `:1402` MCP 组徽标 `(1.0.4)` → `自 1.0.4`（原义 = 该能力自 pi 1.0.4 起，原文易被读成「当前引擎版本」）。
2. **平板真机复核**（v1.3.2/242）：旧文案「pi 1.0.4 内建」与旧徽标 `(1.0.4)` **均已消失**、新文案在位；
   关于卡自证 `PiPocket v1.3.2 (242) · pi 1.1.0 · node 26.4.0`。闸门 analyze 0 / 逻辑 52/52；
   产物 `E0B26C6E…417A4`（75,215,110 B，双处同哈希、testzip 通过）。
3. **装机**：平板 `1.3.2/242` 复核通过（旧文案与旧徽标消失、关于卡自证 pi 1.1.0）；
   **手机 `1.3.2/242` 已补装**（2026-10-12 00:22:45，`1.3.1/241 → 1.3.2/242`）并复核：旧「pi 1.0.4 内建」不存在、新「（pi 内建）」在位、
   关于卡 `PiPocket v1.3.2 (242) · pi 1.1.0`（手机版设置页不渲染 `自 1.0.4` 组徽标，新旧均无 ⇒ 无回归）。

## 2026-10-11 v1.3.1 / 241：新功能落地（4B 工具开关纯增量 + 3B 新模型标记 + 2C-C1 分类器分区只读）

> 用户 2026-10-11 拍板：1 不做、2 C、3 B、4 B、5 A（大白话问询后）。本批不改引擎资产（assetVersion 仍 10）。
> 交付记录 `pipocket/releases/VERSIONS-v1.3.1.md`；测试基线 50/50 → **52/52**。

1. **4B 工具开关「纯增量」写入**（`settings_merge.dart`）：新增 `toolDeltaFrom`（基线 pi `DEFAULT_TOOL_NAMES`）；
   `toggleTool` 永远输出纯 `+/-`（plain/`null` 起步先算生效集再整体转增量）；`toolStatesFrom` 语义未动；
   设置页内置工具卡说明同步为增量口径。依据 pi `settings-manager.js:35/45-55/90-93`（**plain 与 `+/-` 混用非法**）。
   测试反证出两条硬约束：非基线已启用项必须写 `+name`（否则静默丢工具）、输出对同一生效集唯一（否则开关反复拨会膨胀）。
2. **3B 新模型标记**（新增 `model_picker.dart` + `chat_page.dart` 的 `_pickModel`）：`NEW` 胶囊命中 1.1.0 新增模型
   （`claude-haiku-5-5` / `gpt-6-luna`），颜色走主题令牌。
3. **2C-C1 分类器/决策模型分区只读 + 用途说明**：分区与只读渲染已实现；**反证**——本地 RPC 探针 462 条**全部 `type:"chat"`**，
   回源 `pi-ai/dist/models.js` 的 `provider.getModels()` 按 chat 过滤 ⇒ `get_available_models` 是 **chat-only**，
   该分区今天无数据源（代码作兜底保留）。**C2（分类器真正可选）转为未完成项**（`TODO.md` §A24）。
4. **闸门/产物**：`dart analyze` 0；逻辑测试 **52/52**（+`tool_delta_test` 42 断言、+`model_picker_test` 34 断言）；
   产物 `31FF6B4B…8652A1`（75,215,318 B）；**平板 + 手机**均覆盖装机 `1.3.1/241`（两端运行时引擎 = pi 1.1.0）。

## 2026-10-11 v1.3.0 / 240：内嵌引擎 pi 1.0.4 → 1.1.0 + 新能力接入（平板优先交付）

> 用户指令：检查本地升级后的 pi 与 pi.dev/changelog，立项并实现升级后的新功能，先平板端；需排版的留待回来。
> 证据 `_scratch/pi110-2026-10-11/`；交付记录 `pipocket/releases/VERSIONS-v1.3.0.md`。

1. **引擎资产 1.0.4 → 1.1.0（assetVersion 9 → 10）**：源 = `F:\Pi\node_modules\@earendil-works\pi-coding-agent`
   （本地升级的 1.1.0）。改 1.0.4 手工 ROOTS 为**静态扫描 dist + npm 生产树传递** ⇒ 21 根包 / 113 闭包包
   （`closure.txt` 带每根包 `file:line`；剔除理由 `TRIMS.md`）；装配 `pi.tgz` 12,080,320 B / sha256 `7CDD15D2…A1D3`；
   manifest `{"assetVersion": 10, "piVersion": "1.1.0"}`；旧资产 + 旧 manifest 已备份可回滚。
   本地冒烟：`--version` = 1.1.0、`--mode rpc` + `get_state` = `success:true`、无缺模块。
2. **新能力接入**（`chat_reducer.dart` / `settings_merge.dart`）：
   `agent_settled.aborted` 权威中止判定（缺字段回落旧行为）、`tool_execution_end.durationMs` 工具卡耗时、
   `defaultTools` 的 `+name/-name` 增量语义（基线 = pi `DEFAULT_TOOL_NAMES`，读写**不混用**——pi `getToolListError` 拒绝混用）。
   新模型（`claude-haiku-5-5` / 分类器 `gpt-6-luna`）由 pi 1.1.0 自带 catalog 提供，App 动态读取**无需改码**。
   闸门：`dart analyze` 0；逻辑测试 **50/50**（新增 `pi110_features_test` 27 断言）。
3. **平板真机交付**：覆盖安装 `1.3.0/240`（17:42:56）→ 点「重装引擎资产」（合并节点内按钮，扫描命中）→ 横幅消失、
   ready 布局切换 → 强重启后「关于·重新探测版本」= **pi 1.1.0**；模型选择器可见 `opencode-go/claude-haiku-5-5`；
   工具页 10 行开关读回与 plain 语义一致。会话/工作区数据保留。
4. **UNKNOWN（如实）**：`aborted` / `durationMs` 的**真机**取证未完成 —— 两条最小付费 prompt 经
   `adb shell input text` 被弄坏（模型收到乱码、未跑 bash），未产出工具卡；**不再追加付费调用**。
   逻辑层 27 断言与引擎字段回源已齐；补证路径见交付记录 §5。手机端本轮未动（用户要求先平板）。
5. **待用户拍板（不擅自实现）**：program status 指示器、分类器/决策模型面板、新模型展示形态、
   工具开关默认模式（plain 整体替换 vs 纯增量跟随 pi 默认）——清单与候选方案见 `TODO.md` §A23。

## 2026-10-11 v1.2.50 / 239：手机 02/03 顶部遥测条竖排修复 + 手机 MCP 黄字清理（本批）

> 用户报障两项；平板端经复核无回归、无同款黄字。证据 `_scratch/phone-fix-2026-10-11/`；交付记录 `pipocket/releases/VERSIONS-v1.2.50.md`。

1. **① 手机 02 swiss / 03 glass 顶部遥测条竖排（应横排）**：根因 = `app/lib/ui/theme_signature.dart` 两个专用构造器
   （`_telemetrySwiss:328` / `_telemetryGlass:419`）按 `maxWidth < 420` 竖排，手机内容宽 ≈332dp 被误判成「窄列」；
   其余 20 套走 `_renderSkin`，本就三格横排。修复：阈值 **420→260** + `compact` 字号/内边距降档（防省略）。
   真机判据：手机 02/03 三标签 top-y 极差 **0**（`pick_02restore_top.png` / `pick_03_top.png`）；
   平板 02/21 三格合并节点 1826×271 / 1826×285（宽>2×高，单行）不回归。手机主题还原 **02**、平板还原 **21**。
2. **② 手机底部黄字 `MCP servers need attention: probe-oauth-phone: failed: fetch failed`**：
   根因 = **测试残留**（`_scratch/phone-closeout-2026-10-10/tools/oauth_setup.py:16` 的临时 OAuth mock server
   `probe-oauth-phone` 遗留在手机 `pihome/mcp.json`，URL 指向已下线的 `127.0.0.1:8899/mcp-auth`）。
   处置：经 App 内入口删除（用户手动执行）⇒ 列表回 `未配置 MCP 服务器`；`force-stop` 冷启动 20s 高频采样
   **0 命中**黄字、**0 帧** `[ext-ui notify]`。登记为纪律问题（非产品缺陷）：AGENTS §5.3 ⑦ + LESSONS **L71**。
3. **平板端同款检查（用户要求）**：MCP 管理页 `未配置 MCP 服务器`（`tablet_mcp2.png`）、冷启动 15s **0 命中**（`tablet_banner.txt`）
   ⇒ 平板无此问题；平板 02 横排复核通过。
4. **装机 / 闸门**：平板 `1.2.50/239`（16:47:29）、手机 `1.2.50/239`（17:11:18，覆盖 `1.2.49/238`）；
   `dart analyze` **0**；逻辑测试 **49/49**；APK **75,170,402 B** / sha256 `22CF3BA188A33FC090D3BEEA69B4214EA296549E787411D1C0EA18E2113D9312`（releases 与构建镜像双处一致；`testzip()` None）。

## 2026-10-11 v1.2.49 / 238：模型选择固化 + 中止卡片保持现状（补记）

> 本批交付记录见 `pipocket/releases/VERSIONS-v1.2.49.md`；本节为 CHANGELOG 补记（此前漏登）。

1. **模型选择固化**（用户拍板「需要固化」）：RPC `set_model` 不带 `persist`（`pi-apk/dist/modes/rpc/rpc-mode.js:371`）
   ⇒ 默认模型从不落盘；改为 `_pickModel()` 成功后经 `SettingsManager.writeSettings()` 合并写 `defaultProvider` / `defaultModel`。
   真机：切换后 `am force-stop` 重启 ⇒ 仍为 `deepseek · deepseek-flash`。
2. **中止卡片保持现状**（用户拍板）：不改 reducer；`markRunningToolsAborted` 与其 4 条单测保留（入档 `DECISIONS.md` D29）。
3. **闸门 / 产物**：`dart analyze` 0；逻辑测试 49/49（新增 `model_default_test` 10 断言）；
   产物 75,170,262 B / `8DAD7FE5A3D994CC2F9B78A325F8BD7F94A41CB63FCDF8AD6F3490F0EA58FFAA`；平板 `1.2.49/238`；手机当轮未接入（后于 v1.2.50 补装）。

## 2026-10-11 v1.2.48 / 237：async 标注前置 + 两项真机补验

1. **async 标注前置**：副标题改 `async（后台运行） · 任务 · 时长` —— 任务文本长时标注放末尾**真机看不到**（v1.2.47 实测）。
2. **真机补验（模型 `deepseek · deepseek-flash`）**：
   - ✅ 标注可见：委派行 `scout / async（后台运行） · Run the bash command sleep 60 … / 成功`；
   - ✅ 后台完成通知：停止后台运行后 **+3s** 弹 `后台运行 b62663ae 已完成 · <$0.01 · 详情见「智能体团队」面板`；
   - ⚠️ 「已中止」工具卡标签：逻辑层 4 断言过（`chat_reducer_test`），真机 4 次未捕获——中止路径已跑通（屏幕出现中止提示），
     但每次点停止时该轮**尚无活工具卡**；且卡片头部在语义树里不是以工具名开头的文本节点。判据与下一步见交付记录 §4。
3. **新事实**：① UI 切换模型**不跨 App 重启保留**（重启回到 `deepseek · deepseek-v4-pro`）；② `opencode-go · deepseek-v4-flash` 持续 429。
4. 产物 `A9D5D07A…B7DD`（75,169,674 B）；平板 1.2.48/237；`dart analyze` 0；逻辑测试 48/48。

## 2026-10-11 平板端 pi-subagents TODO 残余收尾（**v1.2.47 / 236**）

> 本批 = 把上一批登记的平板端残余**逐项做完**（7 项，状态表见交付记录 §3）。

1. **per-run 费用拆分**：读 run 的子会话 JSONL（`subagent-log` 的 `Session:` 字段）⇒ 行内 `$0.03` / `<$0.01`，分区标题给**合计**
   （真机：`后台运行 · 15 已完成 · 1 状态未知 · 合计 $0.37`）。
2. **僵尸 run 清理入口**：已失效/状态未知的行给「清理」→ 二次确认 → 删该 run 目录（只动 App 私有 cache）。
3. **子代理设置（App 写扩展 config）**：团队页新增 `toolActivation`（工具常驻，`eager`）与 `maxActiveAsyncRunsPerSession`（1/2/4/不限），
   白名单合并写 `<support>/pihome/extensions/subagent/config.json`；真机开关 `false→true`，**引擎重启后诊断包无 config 报错**。
4. **跨会话历史委派**：读 `foreground-history.json` ⇒ `历史委派 · 跨会话（最近 9 次）` 区。
5. **后台完成主动通知**：聊天页 12s 定时器扫 run 目录（零 token），live→终态即 SnackBar 提示。
6. **「已中止」文案覆盖**（reducer）：用户按停止后，pi 上报的 `isError` 工具终态改写为**已中止**（真机曾显示「执行失败 ✗」）；
   轮次边界清 flag、正常终态清残留标记；`chat_reducer_test` +4 断言。
7. **陈旧标注**：`async（Android 不可用）` → `async（后台运行）`。
8. **闸门/产物**：`dart analyze` 0；逻辑测试 **48/48**（`async_runs_test` 51 断言）；产物
   `E30F11D91D93028B4A10105A0B47226FD5C5DCC130B54DAAFB1A7355D6C69DA4`；平板 1.2.47/236。
9. **阻塞/残余（UNKNOWN）**：`opencode-go · deepseek-v4-flash` **持续 429 限流**（3 次探活、$0.00）⇒ ④完成通知与⑤中止文案的
   **真机**验收暂停（实现与逻辑测试已完成）；通知仅 App 前台可见（系统通知需新依赖）；手机侧 v1.2.47 待补装。

## 2026-10-11 后台子代理收尾（**v1.2.46 / 235**；v1.2.44/233、v1.2.45/234 为中间构建）

> 本批 = 后台/异步子代理的**缺陷修正 + 停止/steer 效果物证验收**（承接同日「后台/异步子代理打通」批）。

1. **僵尸 run 修正（真缺陷）**：`process-terminal.json` 的 `state:"pending"` / `state:"unknown"` 曾被判成「运行中」⇒
   **从未启动起来的 run 永久显示「运行中」**，点停止毫无作用（没有进程可停；真机 `16e741c0` 停后 10 分钟仍 pending）。
   现判据：日志 `Ended/Duration` ⇒ 已完成 → 无 terminal 文件 ⇒ 运行中 → `observed` 按 `exitCode` → `pending` ⇒ 启动中
   （>5 分钟 ⇒ 已失效）→ 其它 ⇒ 状态未知；**仅 live 行**给停止/steer。
2. **live 行置顶**：运行中的 run 还没写日志（无 `Started`）⇒ 原先被排到列表末位、滚出可视区（连自动化都看不到）。
3. **停止效果（物证）**：目标 `a670fb77`（任务 `sleep 300`）——面板顶部 `启动中`、点停止 @12:58:12 ⇒
   **12.9s 就结束**（自然应 5m5s），`state=observed`、events 13→27（`effect4.txt`）。
4. **steer 送达（物证）**：目标 `09e40f5e`——steer @13:00:16 发 `STEER-TEST-9173` ⇒ 该 run **子会话 transcript 命中 2 次**、
   `events.jsonl` 命中 3 次（`live_steer2.json`）。
5. **附带**：两个 `sleep 120` 后台委派各跑满 **2m5s** 正常收尾（后台 runner 可持续数分钟）；团队页页脚文案更正（原文仍写「异步/steer 不可用」）。
6. **闸门/产物**：`dart analyze` 0；逻辑测试 **48/48**（`async_runs_test` 33 断言）；产物
   `3A7FF8B47B2C6C293B26F569EFFB50DCDE70F0B74713C0DD2DCD6D611E8A0BF7`；平板 1.2.46/235；中间构建 APK 已删。
7. **残余（UNKNOWN）**：后台完成**主动通知**未做；全局 spawn/并发上限仍在私有 config；per-run 费用拆分、僵尸 run 清理入口、手机侧补装未做。

## 2026-10-11 后台/异步子代理打通（**v1.2.43 / 232**；v1.2.42/231 为中间构建）

> **本批 = D26 的 L3「后台异步不做项」被解禁**：找到符号链接绕过 SELinux exec 的机制 → App 侧固化 → 团队页后台运行区（状态/结果/停止/steer）。

1. **机制（FACT，零成本探针在引擎进程内跑）**：① 直接 exec `libnode.so` = `A-OK`；② **符号链接 `node` → libnode.so 可 exec**
   （`B1-OK`/`B2-OK`/`B3-OK`，连 `node <script.js>` 也 `SCRIPT-OK`）；③ 拷贝进私有目录 = **`EACCES`**（SELinux 拦 `app_data_file`，
   符号链接因目标标签是 APK 原生库而放行）；④ 原失败根因 = `resolveNodeExecutable()` 回退字面量 `"node"` 走 PATH（`node-executable.js:16-20`），
   而 PATH 里没有任何 node ⇒ `spawn('node')` EACCES。
2. **不需要装 96MB npm 包（FACT）**：`piPackageRoot` 解析到 **App 自带的 `<support>/pi-apk`**（name 恰为 `@earendil-works/pi-coding-agent`），
   peer 别名 **resolved=12 / missing=0**，`isAsyncAvailable()=true`。
3. **App 固化**（`engine_service.dart`）：新增 `_ensureNodeShim` —— 建 `<support>/bin/{node,nodejs}` 符号链接 → `<nativeDir>/libnode.so`，
   **目标不一致自动重建**（App 升级换 lib 路径，真机验证 `~~Jt4mlODG…`→`~~U5sh-c3p…` 已跟上）；引擎与 CLI 通道 env 注入 `PATH=<support>/bin:…`。
   与既有 bash 函数垫片互补（函数只覆盖 shell，符号链接覆盖不经 shell 的 `spawn`）。
4. **团队页「后台运行」区**（`chat_page.dart` + 新纯逻辑 `async_runs.dart`）：直接读 App 私有 cache 的 run 目录
   （`<cache>/pi-subagents-uid-*/async-subagent-runs/<id>/` 的 log/terminal/output），显示 `后台运行 · 1 运行中 · 4 已完成`、
   短 id · mode · 状态 · 时长 · 任务；点行看输出；**运行中**的行有 **停止**（`/subagents-stop <id>`）与 **steer**（`/subagents-steer <id> <msg>`）
   —— 都是扩展命令，**零模型调用**。
5. **状态判定修正（v1.2.43 关键修复）**：`process-terminal.json` 在运行**早期**就写 `state:"unknown"`；首版判成「异常」⇒
   正在跑的运行永远不显示「运行中」行 ⇒ 停止/steer 不可达（真机两轮未命中）。改为：日志有 `Ended/Duration` ⇒ 已完成；
   `observed` ⇒ 按 `exitCode`；其余（缺失/unknown/半写入）⇒ **运行中**。
6. **真机验收（FACT，平板；本批计费 ≈ $0.10）**：零构建验证（$0.02）→ 固化自证（`/asynccheck` 零成本：PATH[0]、垫片、`spawn('node')` 均 OK）
   → **无脚手架真后台运行**（`Fx7` 两标记命中、`subagent`+`bg_wait` 成功、$0.02）→ 团队页后台区行 → **运行中行 + 停止/steer 已点击**（截图 `92/93`）。
7. **自伤一次（记入 LESSONS L65）**：自证扩展写成 `.js` 却带 TS 注解 `const out: any` ⇒ 扩展加载 ParseError ⇒ 引擎自愈 3 次后报
   「引擎异常」——被我误判为 App 回归，靠诊断包 `[stderr] Failed to load extension … ParseError` 定位。
8. **残余（UNKNOWN）**：停止/steer 的**效果**未按 runId 逐份取证（按钮可达 + 命令已发已验证）；App 未做后台完成主动通知（靠 `bg_wait`）；
   per-run 费用拆分未做；手机侧 v1.2.43 待补装。

## 2026-10-11 团队协作阶段 3：App 团队页（**v1.2.41 / 230**；v1.2.39/228 与 v1.2.40/229 为中间构建）

> **本批 = D26 阶段 3 完成**：把聊天页头部的「智能体团队」面板从**静态角色视图**升级为**真团队页**——委派运行 / 结果 / 成本 / **停止**（UI 冻结下的增量入口：复用既有胶囊与面板）。

1. **数据面决策（FACT）**：pi 1.0.4 的 RPC **不回吐扩展命令文本**、扩展 run artifacts 在 App 私有路径且格式随版本变
   ⇒ 采用 **`subagent` 工具卡**（`args`/`output`/`seconds`/`runningTool`/`isError`/`aborted`）作为唯一稳定帧源。
2. **纯逻辑（D10 口径）**：新增 `app/lib/team_runs.dart`（**不 import flutter**）——`teamRuns()` 提取运行 + 四态投影
   （运行中/成功/失败/已中止）、`teamRunSummary()` 计数、`teamRunTitle()` 兜底、任务 80 字截断；坏 `args` 不抛异常。
3. **测试**：新增 `app/test/logic/team_runs_test.dart`（23 断言：四态/async 标注/坏 args 兜底/非 subagent 忽略/顺序/截断/归纳）
   ⇒ 逻辑测试 **47/47**（46 + 新文件）；`dart analyze` 0。
4. **UI**：`chat_page.dart::_showTeamSheet` 增加 `委派运行 · <摘要>` 列表（点行 ⇒ 结果弹窗显示该次委派完整输出）、
   页脚 `本会话花费 $0.01 · 上下文 x%` 与移动端边界说明；角色视图**保留不动**；面板可滚动、最高 78% 屏高；空态给触发说法提示。
   **停止（v1.2.41 修正）**：首形态（v1.2.40）把「停止」按钮放在**仅运行中的行**，真机两轮**均不可达**——
   pi 的事件顺序是先 `message_end`（重建块、`runningTool` 归 false）再 `tool_execution_end`（`app/lib/chat_reducer.dart:347-349`），
   子代理真正执行期间卡片已非「运行中」。现形态 = **面板级「停止本轮生成」**（判据 = 页面 `_streaming`，真实可达）+ 状态字 `本轮进行中（可停止）`，
   点击 = 关面板 + 既有 `_stop()`（`abort`，不新增 RPC）。
5. **真机验收（FACT，平板；唯一计费步骤 $0.01）**：`/fx3` 夹具 ⇒ 工具卡 `subagent 执行成功`，
   入参 `{"agent":"scout","task":"Recon ./fx3 …","async":false}`（协议生效），结果两标记命中，
   成本 `$0.01 · 2 步 · 8.9k tok`；团队页显示 **`委派运行 · 成功 1`** + 行 `scout … 成功` + 结果弹窗 + 成本页脚（截图 `51/52`）。
   **停止终验（FACT）**：streaming 中开面板 ⇒ `本轮进行中` + 按钮可点 ⇒ 点击后 **streaming 结束**（`停止后仍在 streaming = False`），
   工具卡转终态（`subagent 执行失败 ✗`，pi 侧把中止上报为失败）。
6. **产物**：`pipocket-v1.2.41-arm64-release.apk`（75,149,118 B）sha256 **`66288FC76935AA5DD57616CE3142E1E35D3AE19C1F17086DCF3A3329FA21CE30`**；
   **三处同哈希**（镜像 = releases = 平板拉回 `base.apk`）；`√ Built (71.7MB)`；平板实装 1.2.41/230。
   中间构建：v1.2.39/228（`7914E850…`，首版团队页）、v1.2.40/229（停止按钮首形态，**APK 已删**）。
7. **残余（UNKNOWN）**：steer 未做（前台同步运行下无意义；异步在 Android 不可用 = L3 不做项，面板已写明）；
   中止后卡片显示「失败」而非「已中止」（pi 上报口径；要改需 reducer 按「用户主动 abort」覆盖 —— 候选）；
   跨会话运行聚合与 per-run 费用拆分未做；手机侧 v1.2.41 待补装。

## 2026-10-11 团队协作阶段 2：移动端口径固化（**无版本变更**；v1.2.38 / assetVersion 9）

> **本批 = D26 阶段 2 完成**：让「用 scout 看看…」这类普通说法**默认走前台委派**，并给成本设边界——**不改 APK**，只落工作区项目作用域文件。

1. **机制回源（FACT）**：`async` 只能来自 **agent frontmatter**（`agents.js:1961-1967` → `defaultAsync`）或调用方入参；
   `subagents.agentOverrides` 解析器**不接受 `async`**（`agents.js:760-889` 字段清单）；扩展 config
   （`asyncByDefault`/`toolActivation`/spawn caps）落 `<agentDir>/extensions/subagent/config.json` = **App 私有目录**（adb 不可写）。
   ⇒ 设备侧唯一可行杠杆 = **工作区项目作用域文件**（`.pi/agents/`、`AGENTS.md`、`.pi/settings.json`）。
2. **交付物（已推到平板工作区）**：`.pi/agents/{scout,reviewer,oracle,worker,researcher,evidence-auditor}.md`（builtin 原文 + `async: false`）、
   `AGENTS.md`（硬约束 + 委派纪律 + **激活步骤** + 成本护栏）、`.pi/settings.json`（`thinking=false` + `modelScope.agents.<name>.allow=["inherit"]`）；
   生成脚本 `_scratch/pi-subagents-stage2-2026-10-11/tools/gen_project_files.mjs`（可复现）。
3. **首轮失败与止损（FACT，代价 $0.06 —— 值得记住的反例）**：只说「Use the scout agent…」时，模型**跳过装载器**、自己用 bash/read 做完侦察，
   `31 步 · 377.5k tok · $0.06` 且**零委派**。根因：pi-subagents 对新会话先暴露**装载器 `subagents_enable`**（缓存友好设计），不调用它就没有 `subagent` 工具。
   ⇒ 在 `AGENTS.md` 写死「先激活 → 再 `subagent({async:false})`」，并加「自调侦察工具 ≤2 次 / 单轮 >40k tok 停下来请示」的护栏。
4. **修正后验收（FACT，唯一计费步骤 $0.01）**：提示词**未提 async** ⇒ 模型原文「I'll activate the subagent tool and launch a read-only scout.」，
   工具卡 **`subagent 执行成功`**，`one.txt → FX2-MARKER-ONE-1122` / `two.txt → FX2-MARKER-TWO-3344`，
   成本 `$0.01 · 1 轮 · 3 步 · 13.7k tok · 缓存 69.7%`（模型自调侦察工具 1 次）。
5. **我引入并修掉的配置错误（零成本核验）**：`.pi/settings.json` 的 `modelScope.agents.<name>` 必须是**对象**（`{allow:[…]}`）；
   首版写成数组 ⇒ 诊断包 `Failed to refresh advertised agents: … invalid 'modelScope.agents.scout'; expected an object`。
   按 `model-scope.js:130-137,158-163` 修正后重启，**新时间段无 stderr 报错**。
6. **设备还原**：探针会话全删、`fx2/` 删除、工作区 = 用户文件 + 本轮交付文件、引擎 `运行中`。
7. **残余（UNKNOWN）**：全局 spawn/fan-out 上限与 `toolActivation=eager` 受限于私有 config（当前靠指令 + 成本护栏）；
   多样本依从性未做（判据 = 重复 3 次普通说法均出现 `subagent` 卡）；手机侧项目文件待补推。

## 2026-10-11 团队协作 L1 打通轮（**v1.2.38 / 227**；资产 assetVersion 9）

> **本批 = D26 阶段 1 完成**：设备端装 `pi-subagents` + 零成本体检 + **1 次真实 scout 委派成功**。同时新立项并修掉 **ISSUE-099**（资产依赖闭包漏项）。

1. **装包（FACT）**：App 内「安装」流程（对话框 1 `安装扩展 / 技能包` → 字面输入 `npm:pi-subagents` → 对话框 2 回显
   `install npm:pi-subagents` + 4 条安全提示 → `我已了解，安装`）⇒ `added 7 packages, and audited 10 packages in 3s`、
   `found 0 vulnerabilities`；`pi list` = `User packages: npm:pi-subagents`（落 `<pihome>/npm/node_modules/pi-subagents`，退出码 0）。
2. **扩展加载（FACT）**：重启引擎 ⇒ `运行中`、**扩展命令 ×21**、`技能 ×2`、`工具 ×10`。
3. **零成本体检 + 一个产品缺口（FACT）**：`/subagents-doctor` **确实执行**（诊断包 `setStatus subagent-slash running…` → 同秒清除、
   `setWidget subagent-async`），但 **pi 1.0.4 的 RPC 通道不把扩展命令的报告作为聊天消息回吐**（本机 pi 1.1.0 探针有
   `message_start/end`，设备无）⇒ App 只弹「该输入已由扩展处理」SnackBar，**报告文本不上屏** ⇒ L2 团队页需自建展示面（已登记）。
4. **异步路径 = 预期不可用（FACT）**：默认 `async:true` ⇒ `[pi-subagents] async spawn failed: spawn node EACCES`
   （Android 无 `node` 可执行 + 私有目录 SELinux 拒 exec）⇒ 与 D26「L3 不做」一致。
5. **第二层缺包 → ISSUE-099（FACT）**：显式 `async:false`（前台同进程）原报 `Cannot find module 'chalk'`
   （来自 pi **未打包**的 `dist/cli/args.js`）——资产 `node_modules` 是裁剪闭包（58 包/31.3MB），dist 代码仍 import 裸模块。
   修法（脚本化、可复用 `_scratch/pi-subagents-stage1-2026-10-11/tools/repack_pi_asset.mjs`）：严格形状静态扫描求引用集 + npm 完整闭包求传递闭包
   → 补 **17 个可运行包**（`chalk`/`diff`/`ignore`/`minimatch`/`semver`/`yaml`/`undici`/`highlight.js`/`grok-mermaid`/`hosted-git-info`/
   `lru-cache`/`proper-lockfile`/`brace-expansion`/`balanced-match`/`graceful-fs`/`signal-exit`/`undici-types`；跳过 `@types/*` 与可选原生）
   ⇒ `pi.tgz` 9.21 → **11.48 MB**（sha256 `49762580…91B`）、**assetVersion 8 → 9**、pi 仍 1.0.4；**未改 Dart 逻辑**。
   本地预验证：6 个 dist 入口逐个 `import` **全 OK**；扩展加载复验 `uidemo2`=1、`pi-subagents`=19（stderr 空）。
6. **真机验收（平板，唯一计费步骤已授权）**：重装资产（横幅消失、marker=9）→ 引擎 `运行中` →
   提示词 `Call the subagent tool now. Use agent scout and set async to false…`（193 字符面）⇒
   **工具卡 `subagent 执行成功 · 0.0s ✓`**（修复前为 `执行失败 ✗`）、**子会话物证
   `subagent-scout-5133c329-39d8-46f0-836e-e8dabf03bd74-1`（今天 08:39 · 11 条 · <$0.01）**、
   父会话原文「The scout agent reported the following MARKER strings:」+ 三标记全部命中
   （`a.js: SCOUT-MARKER-ALPHA-4711` / `b.md: …BRAVO-5822` / `c.py: …CHARLIE-6933`）；成本 `1 轮 · 2 步 · 7.4k tok · 缓存 94.6% · $0.01`。
7. **闸门与产物**：`dart analyze` **0**；逻辑测试 **46/46**；`√ Built …app-release.apk (71.7MB)`；
   产物 `pipocket-v1.2.38-arm64-release.apk`（75,143,826 B）sha256 **`E5570375E734015E0B9F25C0669F1D7D43D329673C405D6CEB536608B3F845B1`**
   （双读一致 + `testzip()` = None + 与 v1.2.37 不同）；平板实装 1.2.38/227。
8. **经验（LESSONS L63）**：① `adb shell input text` 遇 **`(`/`)`/`'` 整体失败**（0 字符）——长度/`.`/`/`/`:` 正常；
   ② IME 反复开关会让 **Flutter 输入连接失效**（keyevent 与 input text 都不落字）⇒ 必须 `force-stop` 重拉后再注入；
   ③ 只禁「当前」IME 不够（回退到其它中文 IME 仍合成拼音）⇒ 用「重拉 + 禁当前 IME」配方并**复读校验**；
   ④ `adb shell` 里**含空格的路径必须显式加引号**（否则 `rm -rf` 静默失败——本轮夹具残留由此而来，已补删）。
9. **残余（UNKNOWN）**：手机侧 v1.2.38 待接入补装；`async:false` 目前靠提示词显式要求（阶段 2 需固化为项目指令）；
   扩展命令报告文本在 pi 1.0.4 不上屏（L2 团队页待建）；依赖对账脚本尚未纳入常规流程。

## 2026-10-11 ISSUE-098 修复轮（**v1.2.37 / 226**；资产 assetVersion 8）

> **本批 = 修 ISSUE-098（pi 资产缺 `jiti`）+ 团队协作（pi-subagents）前置打通**。用户拍板 **B**（放开 L1 前台委派 + L2 团队页；L3 后台/worktree 不做）⇒ **D24**。

1. **根因回源（FACT）**：`pi-apk/package.json` 声明 `"jiti": "2.7.0"`，而扩展 loader
   `pi-apk/dist/bundle/chunks/jiti-static-loader-E6ANQD5T.js` 从 **pi 包自身目录**解析 `jiti` ⇒ 旧资产（无 `node_modules`）
   必然 `Cannot find module 'jiti'`；扩展加载失败对 pi 是**致命**的（进程退出 → App 自愈 3 次判异常）。
   本机 pi 的 jiti 实际布局 = `@earendil-works/pi-coding-agent/node_modules/jiti`（**依赖嵌套在 pi 包内**）。
2. **修法 A（本批）**：`pi.tgz` 重打包补 `pi-apk/node_modules/jiti@2.7.0`（新 sha256 `6069A859…4EF2A`，9,652,448 B；
   8.80 → 9.21 MB）；`engine_manifest.json` **assetVersion 7 → 8**（pi 仍 1.0.4）；**未改任何 Dart 逻辑**
   （仅 `pubspec.yaml` / `app_version.dart` 版本号三处同步）。备选修法 B'（注入 `NODE_PATH`）亦经本机 A/B 验证可用，本轮未采用。
3. **本机 A/B（零 token，`_scratch/pi-subagents-recon-2026-10-11/probe_pi104_jiti.mjs`）**：同一 pi 1.0.4 bundle
   原样 ⇒ 逐字复现设备故障（require stack 与手机端**同哈希** chunk）；补 jiti ⇒ 扩展加载 `get_commands success=true`。
4. **真机验证（平板 `02888C1205441540`，v1.2.37，零 token）**：点「重装引擎资产」⇒ 横幅消失、hero 由
   「引擎未就绪（先安装资产）」变 **`引擎已停止`**（marker=8）→ 登记 `uidemo2.ts`（回读 1 项）→ 启动 ⇒ **`引擎运行中`、无崩溃**、
   `扩展命令 ×3` → `/uidemo2` ⇒ 引擎卡 **`标题：TITLE-MARKER-7788`** + confirm 弹层（**是/否**）→ 点「否」走 cancelled →
   清理（登记 0 项 / 删夹具 / 清 composer / 停引擎 / IME 恢复）。**零计费核对**：`上下文 0% · $0.00 · 0 条`。
5. **团队协作前置实证（FACT）**：同一新资产**直接**加载 `pi-subagents@0.77.0` ⇒ `--mode rpc` 下 `get_commands`
   **19 条命令（17 subagent）**、stderr 空 ⇒ **不必先升引擎**；`/subagents-doctor` 经 RPC 执行成功（零模型调用）。
   机制/边界全文：**R18**；可行性报告 `_scratch/pi-subagents-recon-2026-10-11/README.md`（L1 可行 / L2 新功能 / L3 不可行：
   Android 无 `node`、私有目录 SELinux 拒 exec、宿主 peer 包缺 `node_modules`、无 git worktree）。
6. **闸门与产物**：`dart analyze` **0**；逻辑测试 **46/46**；镜像构建 `√ Built …app-release.apk (69.4MB)`；
   产物 `pipocket-v1.2.37-arm64-release.apk`（72,760,962 B）sha256 **`23334D3ADE3CB43DF9B69145C975A67760C12A8FDFE850348C457B3CDF0FE231`**；
   **三处同哈希** = 构建镜像 = `releases/` 副本（双读 + `zipfile.testzip()` = None）= 平板 `pm path` 拉回 `base.apk`；
   与上一版 `7CA6D310…` 不同。交付记录 `pipocket/releases/VERSIONS-v1.2.37.md`；验收 §56。
7. **经验（LESSONS L62）**：① 资产更新判据**不能**用 KPI 卡的内嵌 `assetVersion`（那是 APK 内 manifest）——必须看
   **「设备已装 assetVersion N」横幅**是否消失（本轮因此出过一次假 PASS）；② 平板 IME（讯飞/Sogou）会把 `adb input text`
   **与**逐字符 `input keyevent` 都合成拼音 ⇒ 先 `ime disable <id>` 再输入、事后 `ime enable/set` 恢复；
   ③ 语义合并的卡片节点 bounds 覆盖整卡 ⇒ 点中心无效，要按**按钮实际区域**点；④ Flutter confirm 弹层按钮是 **是/否**，
   且弹层会挡住 rail（导航前必须先关弹层）。
8. **残余（UNKNOWN）**：手机侧 v1.2.37 待接入补装（`3B1647011PA00000` 本轮未接入）；ISSUE-065 的
   `setStatus/setWidget` 卡片行未观测到（标题行正常）；「依赖清单 ↔ tgz 成员」对账脚本未落地。

## 2026-10-11 手机侧收尾轮（**无版本变更**；手机 = v1.2.36 / 225）

> **触发（FACT）**：用户「完成所有手机端 TODO list」。手机 `3B1647011PA00000` 已接入（PMA110 / Android 16 / 1440×3168 / font_scale 1.0）。
> 本轮接续 10-10 夜间会话已采集的素材（22×7 sweep、B7 首轮、B8 首跑），独立复核关键锚点并补齐
> B7 判据④、B8、A8、§7 冒烟、设备还原与文档回填；**无代码改动、无新版本**。
>
> **完成（FACT）**：① 三重哈希 `7CA6D310…F57EB200`（releases / 设备拉回 / 构建镜像，72,330,910 B）；
> ② A11 残余：升级 + 5 页冒烟（非白 0.1773–0.3483）+ about 卡逐字 `PiPocket v1.2.36 (225)`；
> ③ **A13③ 手机 7 视图 × 22 套 = 154 张 + `COMPARE.md` 154 行**；身份色正确管线复核 **22/22 Δ0**（vaporwave pane Δ4），
> 渐变套（03/17/18/20）低覆盖定性为表现层差异（非令牌缺陷）；
> ④ A17：hub 标题 `MCP 服务器管理` + 右上 `添加 Server` 与稿一致；⑤ B7：判据①②③ PASS，④ 横屏面板无该展示面（N/A 有证据）；
> ⑥ §7 手机侧装机冒烟：F1 工具开关行 / F3 `/tree`+`/import`（跨工作区同步）/ F4 资源页 / F5 图片渲染 / F6 安装确认框（4 条安全提示）
> + A9 过滤开关（当前工作区 8/8）/ B16 诊断开关（false→true→false）；F2 由 22 套 sweep hub/drawer 取证；
> ⑦ 设备还原：主题 21（canvas Δ0）、工作区 `pi agent/workspace`、扩展 0 项、代理空、探针会话/夹具已删、旋转/息屏复原。
>
> **新立项（FACT）**：**ISSUE-098** —— pi 1.0.4（assetVersion 7）资产缺 `jiti`
> （`pi-apk/package.json` 声明 `jiti@2.7.0`，但 `pi.tgz`/`npm.tgz` 均未打包；0.87.1 时代在资产里）⇒
> **任何扩展（.ts/.js 同）加载失败并让引擎崩溃循环**（`Cannot find module 'jiti'`，自愈 3 次后判「引擎异常」）；移除登记可恢复。
>
> **明确放弃 / 阻塞（FACT）**：A8 手机侧 SAF E2E 自动化 —— 入口仅未授权时渲染，而本机 `appops set`/`pm revoke` 均 `SecurityException`
> （ColorOS shell 无权限）⇒ 无法构造未授权态（人工 30 秒路径保留）；ISSUE-065 手机清除语义 —— 阻塞于 ISSUE-098。
>
> **证据**：`_scratch/phone-closeout-2026-10-10/README.md`（总报告 + §1–§12 索引）、`COMPARE.md`、`IDENTITY-RECHECK.md`、
> `diag/`、`jiti-probe/`、`spots1.txt`、`spots2.txt`、`f6b.txt`、`restore.txt`、`tools/*.py`。

## 代码基线（代码 HEAD ≠ 交付产物，必读）

- **代码 HEAD = `94c8dcc`**（2026-10-29：**v1.4.4 / 253 会话批量多选**；提交 `feat(v1.4.4): 会话批量多选（删除/导出ZIP/克隆/加前缀重命名）` + `fix(v1.4.4): 批量重命名保留前缀尾空格 + 重建产物`）；
  上一基线 `5dd0632`（2026-10-28：**补交 v1.4.0→v1.4.3 交付工作树 + 修文档漂移**；此前 v1.4.x 长期「已构建交付但未提交」）；
  上一基线 `edc2768`（2026-10-12：**v1.3.8 / 248** 主题装饰图案 + 交互区安全遮罩）；
  上一里程碑 = `b665962`（**v1.3.0 / 240** pi 1.0.4→1.1.0 + 新能力接入）、`7a82ad4`（v1.2.50/239 手机遥测条横排）、`d1924a2`（v1.2.49/238 模型选择固化）、`8ff2ff3`（2026-10-10：**A13 bento 日志块按稿 + A3 压缩停止键**，**v1.2.36 / 225**）；
  更早里程碑 = `4a49c02`（v1.2.35 收尾文档）、`dbb879c`（A13 色彩管线复核更正 + skeuo VU，**v1.2.34→v1.2.35 / 224**）
  上一里程碑 = `4453f7b`（A8 进度反馈最终版 + `EXTRA_INITIAL_URI` 证伪回退，**v1.2.33 / 222**）、`531d766`（A13 按稿补绘三套 + 设备侧色彩空间更正，**v1.2.31 / 220**）、`f874849`（A8 SAF 导入，**v1.2.30 / 219**）、`d66b1c4`（A7 语义全补，**v1.2.29 / 218**）、`00abf38`（18 极光发光 + 04/15 徽标套内专色，**v1.2.25→v1.2.28 / 217**）、`014a9c1`（ISSUE-096/097 npm，**v1.2.23 / 212 → v1.2.24 / 213**）、`3eba5cd`（A9 余项 + B16，**v1.2.22 / 211**）、`9f7880c`（**A9 会话列表「只看当前工作区」开关（默认关）**，**v1.2.20 / 209**）、`861a728`（**ISSUE-094 冷启动导出报 Bad state** + **ISSUE-095 重命名可见化**，**v1.2.19 / 208**）、`7618609`（**B4 中止不落兜底** + 批次 C 端到端，**v1.2.17 / 206**）、`93f3db9`（**ISSUE-093 修复——文本模型附图提示 + 一键切视觉模型**，**v1.2.16 / 205**）、`2d1dc6a`（**ISSUE-092 修复——切换会话即同步工作区**，**v1.2.15 / 204**）、`52368e5`（**平板端全量交付闭环**——三处「实底强调块」按稿整改 + A19 残余收口，**v1.2.14 / 203**）、`c3b76e2`（ISSUE-090 收口（手机短副串 + 步口径自述）+ A10 横屏补测）、`33ddb3e`（ISSUE-090 会话统计状态条 + 面板）、`675c859`（ISSUE-089 诊断包脱敏漏口）、`c439849`（ISSUE-088 重复气泡 + B12 图片附件）、`1c43d82`（ISSUE-087 工具卡失败态徽标）、`309a4a8`（A5 会话类 RPC 成功位 + A1 真机收尾）、`a2d2a26`（F6 Pi Packages 选型 + 安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、
  `4f5290d`（F2 工具暴露管理）、`50ee57b`（**PiPoC/PiPoG 合并为单 App**（删双 flavor + 资源并入 main）+ F1 工具开关真机验证）、
  `8b06297`（v1.1.75 手机线首轮 P-1）；
  **当前交付 = v1.4.4 / 253**（2026-10-28；release `pipocket-v1.4.4-arm64-release.apk` · 77,876,582 B · sha256 `60C6F7C4…7ECA2C`；
  **平板已装并核验**（00:09:58，数据保留）；**手机仍 v1.4.3 / 252**；本版 AAB 未打；
  见 [pipocket/releases/VERSIONS-v1.4.4.md](pipocket/releases/VERSIONS-v1.4.4.md)）。
  **上一交付 = v1.4.3 / 252**（release 77,847,794 B · sha256 `0AFC0FB5…D6DA97`；AAB 88,411,790 B · `9E49E56F…23164D`；
  手机 03:02:34、平板 03:42:21 曾装；见 [pipocket/releases/VERSIONS-v1.4.3.md](pipocket/releases/VERSIONS-v1.4.3.md)）。
  **更早交付 = v1.4.2 / 251**（release 77,846,722 B · sha256 `50086EAA…A306`；双端曾装并核验；
  见 [pipocket/releases/VERSIONS-v1.4.2.md](pipocket/releases/VERSIONS-v1.4.2.md)；此前 v1.4.1 / 250 等见各 `VERSIONS-v*.md`）。
  **v1.4.x 代码已于 2026-10-28 补交**：`pipocket` 上一基线 HEAD = `5dd0632`（v1.4.0→v1.4.3 全部代码 + 文档漂移修正，50 文件）。
  > 已更正（2026-10-28）：原文「构建于 `edc2768` 之上的工作区 `app/lib`（v1.4.x 未提交）」已不成立；补交后 HEAD 与产物对应。
  ⚠️ **产物复核按 [AGENTS.md](AGENTS.md) §5.2 执行**：`releases/` 副本 **双次读取 sha256 一致 + `zipfile.testzip()` 通过**，
  且**与构建镜像、与设备拉回的 `base.apk` 三处同哈希**。
  （历史：v1.2.4 曾出现副本损坏事故 ⇒ [LESSONS.md](LESSONS.md) L35；v1.2.3/192 为中间构建，产物已删除。）
- **更早的交付里程碑**（倒序）：`0e3ef273`（v1.1.16）、`21d99843`（v1.1.15）、`e006aa44`（v1.1.13）、`7d8b787`（v1.1.12 引擎 1.0.4 + MCP UI）、`375fee63`（v1.1.11 主题+字体）、`d01afaa`（A1/A2）。
- **v1.1.16/128 构建于工作区状态 = `0e3ef273`**（其后仅文档/验证改动，未触碰 `app/lib`）⇒ 产物与交付里程碑一致；
  产物 sha256 见 [pipocket/releases/VERSIONS-v1.1.16.md](pipocket/releases/VERSIONS-v1.1.16.md)。
- **v1.1.15/127 构建于 `21d99843`** ⇒ 一致；sha256 见 [pipocket/releases/VERSIONS-v1.1.15.md](pipocket/releases/VERSIONS-v1.1.15.md)。
- **v1.1.13/125 构建于 `e006aa44`** ⇒ 一致；sha256 见 [pipocket/releases/VERSIONS-v1.1.13.md](pipocket/releases/VERSIONS-v1.1.13.md)。
  （v1.1.14/126 为同批中间构建，因发现渲染缺陷已升版重建，产物已删除。）
- **v1.1.12/124 构建于 `7d8b787`** ⇒ 一致；sha256 见 [pipocket/releases/VERSIONS-v1.1.12.md](pipocket/releases/VERSIONS-v1.1.12.md)。
- **v1.1.11/123 构建于 `375fee63`**（主题+字体）⇒ 与其代码里程碑一致；sha256 见
  [pipocket/releases/VERSIONS-v1.1.11.md](pipocket/releases/VERSIONS-v1.1.11.md)。
- **v1.1.10/122 构建于 `9539fde` 之前**（`9539fde` 含 `app/lib/engine_setup.dart` 改动）⇒ HEAD 与旧交付产物
  有已知差异：旧 APK 内仍是 `extractNpm` 旧写法，该修正**随下一版交付**（包内 `npm.tgz` 存在时该路径不可达）。
  **2026-10-09 更正：该修正已随 v1.1.11+ 交付**（`engine_setup.dart:211-242` 存于 HEAD `8b06297`）⇒「随下一版」已兑现。
  登记见 [FAILURES.md](FAILURES.md) F-020 与 [TODO.md](TODO.md) B9。
- **口径区分**：当前交付 = **v1.4.4 / 253**（平板已装；手机仍 v1.4.3/252）；上一交付 = v1.4.3 / 252；**代码基线 = HEAD `94c8dcc`**
  （历史口径：phase-148 / v1.2.36 / 225 / `8ff2ff3`；phase-147 / v1.2.35 / 224 / `dbb879c`（文档 `4a49c02`）；phase-146 / v1.2.33 / 222 / `4453f7b`；phase-145 / v1.2.32 / 221 / `29dc69b`；phase-144 / v1.2.31 / 220 / `531d766`；phase-143 / v1.2.30 / 219 / `f874849`；phase-142 / v1.2.29 / 218 / `d66b1c4`；phase-141 / v1.2.25~28 / 217 / `00abf38`；phase-140 / v1.2.24 / 213 / `014a9c1`；phase-139 / v1.2.22 / 211 / `3eba5cd`；phase-138 / v1.2.20 / 209 / `9f7880c`；phase-137 / v1.2.19 / 208 / `861a728`；phase-136 / v1.2.18 / 207 / `861a728`；phase-135 / v1.2.17 / 206 / `7618609`；phase-134 / v1.2.16 / 205 / `93f3db9`；phase-132 / v1.2.15 / 204 / `2d1dc6a`；phase-131 / v1.2.14 / 203 / `52368e5`；phase-130 / v1.2.13 / 202 / `c3b76e2`；phase-129 / v1.2.12 / 201 / `33ddb3e`；phase-128 / v1.2.11 / 200 / `675c859`；phase-127 / v1.2.10 / 199 / `64138d3`；phase-126 / v1.2.9 / 198 / `c439849`；phase-125 / v1.2.8 / 197 / `1c43d82`；phase-124 / v1.2.7 / 196 / `309a4a8`；phase-123 / v1.2.6 / 195 / `a2d2a26`；phase-122 / v1.2.5 / 194 / `a4bd3b8`；phase-121 / v1.2.4 / 193 / `dbf2e19`；phase-120 / v1.2.2 / 191 / `dbee316`；phase-119 / v1.2.1 / 190 / `4f5290d`；phase-118 / v1.2.0 / 189 / `50ee57b`）。
  引用「代码到哪了」用 HEAD，引用「用户拿到哪一版」用交付版本——两者不可互相替代。
  > 已更正（2026-10-20）：本节原停在「代码 HEAD `8ff2ff3` / 当前交付 v1.2.36 / 225」→ 现回填「**HEAD `edc2768` / v1.3.8 / 248**」（依据 `pipocket` HEAD、`pipocket/app/pubspec.yaml:19`、`pipocket/app/lib/app_version.dart:11,14`、`pipocket/releases/VERSIONS-v1.3.8.md` §1）。

## 版本总表（当前交付 = **v1.4.4 / 253**；上一交付 = v1.4.3 / 252）

| 版本 | phase | 日期 | 要点 |
|---|---|---|---|
| **v1.4.4 / 253** | — | 2026-10-28 | **会话批量多选**：长按进入多选 + 全选/取消全选 + 底部操作条（删除 / 导出 ZIP / 克隆 / 加前缀重命名）；仅选中 1 个时「更多」保留原单会话菜单；批量切换后切回原当前会话；`renameSession` 补成功位；重命名前缀保留尾空格（首建后修复重建）。TDD 先红后绿；analyze 0 / 逻辑 **56/56**；最终 APK `60C6F7C4…7ECA2C`（77,876,582 B，首建 `5586639f…` 已取代）；平板 2026-10-29 00:09:58 复装（数据保留、三处哈希一致、零模型调用）；**手机仍 1.4.3/252**；AAB 未打 |
| **v1.4.3 / 252** | — | 2026-10-21 | **Play FGS 合规修复**：① Android 13+ 请求 `POST_NOTIFICATIONS`（引擎启动后，纯判定 + 原生两方法；手机实测弹窗→允许→通知可见）；② `START_STICKY → START_NOT_STICKY`，消除「无引擎仍前台」空转；③ `specialUse` 说明扩写。TDD 先红后绿；analyze 0 / 逻辑 **55/55**；APK `0AFC0FB5…D6DA97`（77,847,794 B）/ AAB `9E49E56F…23164D`（88,411,790 B）；手机 03:02:34、平板 03:42:21 装机（均数据保留）；手机 force-stop 后无 ServiceRecord、重开自动恢复，平板通知可见；AAB strip 告警已定位（SDK 缺 cmdline-tools ⇒ apkanalyzer 找不到 build-tools），补装后构建 exit 0、AAB 哈希不变 |
| **v1.4.2 / 251** | — | 2026-10-20 | **SAF 上架合规 + 中止保留「半截 + 提示」+ A26 工具卡语义**：① 导出统一 `ACTION_CREATE_DOCUMENT`（诊断包 / 聊天 HTML）；工作区固定 App 专属外部目录，系统文件夹经 `ACTION_OPEN_DOCUMENT_TREE` 单向导入 `files/imported/`（上限 5000 文件）；② 中止实时与历史回放两条路径都保留半截内容并追加「已中止」提示（修订 D29 → D31）；③ 工具卡补 `工具 <tool>，<状态>，耗时 <n>` 语义标签（平板 dump 取证）；④ 主题-引擎对照结论 = 无影响。闸门 analyze 0 / 逻辑 **54/54**；APK `50086EAA…7AA306`（77,846,722 B）/ AAB `F8B63A58…A4901A`（123,818,556 B）；平板 release 三处哈希一致 + 两个导出「另存为」实测 + 中止重启复核；**手机 2026-10-21 02:10:31 补装 v1.4.2/251（数据保留、base.apk 哈希一致、引擎 pi 1.3.0 / asset 12、工作区已迁至 App 目录）**。AAB NDK strip 告警 = UNKNOWN |
| **v1.4.1 / 250** | — | 2026-10-20 | **引擎资产 12（pi 1.3.0 + docs 闭包）**：`pi.tgz` 14,712,812 B / sha256 `8962943c…2b17`，解包 diff 仅 docs、无运行期代码差异；`dart analyze` 0 / 逻辑 **54/54**；release `0A5A0D5B…8CA6BA`（77,854,290 B）/ debug `0C87EB02…F7A2C`（122,310,082 B，发布证书签名、覆盖装保留数据）；平板 release 三处哈希一致 + 资产 12 落盘 6,291 文件 + 真实 scout 成功（DeepSeek 官方 flash / 关思考，6.8s，9.4k tok）；**手机 release 已装并核验（11:21:15，数据保留）+ 资产 12 + 零成本回归；平板 debug 覆盖装** |
| v1.4.0 / 249 | — | 2026-10-20 | **内嵌引擎 pi 1.1.0 → 1.3.0（assetVersion 10 → 11）+ Scope B**（`contextUsage` 空值修复 / MCP `resources` 徽标 / 模型搜索）；`dart analyze` 0 / 逻辑 **54/54**；产物 `CFD3BCD7…CDA9F`（75,269,154 B）；平板 09:58:49 装机、10:48 被 v1.4.1 覆盖（**历史**，非当前交付） |
| **v1.3.8 / 248** | — | 2026-10-12 | **除 21/22 外每套主题加装饰图案 + 交互区安全遮罩**（用户新需求）：`PiMotif` 新增 9 种、12 套主题接图案（21/22 保持无）；图案先入独立图层再 `dstIn` 两向渐隐（顶 10% / 底 26% / 左 6%）⇒ 顶栏、输入区、统计条、底部导航为纯底色。逻辑测试 **53/53**（新增 `theme_motif_test` 75 断言）/ 产物 `B7294F7E…5FD1`（75,224,930 B）/ 手机曾装并抽样目视 01+04，验证后切回 02（**已被 v1.4.1 覆盖**） |
| **v1.3.7 / 247** | — | 2026-10-12 | **修「打字时输入框离键盘太高」**（手机用户报障）：根因 = 壳层 `PiBottomNav`（66dp）与聊天页 `viewInsets` **双计 IME inset**；修法 = 键盘弹起时不渲染底部导航。**像素量化**：空隙 438px(114.3dp) → 189px(47.2dp)，净减 ≈67dp = 一个导航条高度。闸门 analyze 0 / 逻辑 **52/52** / 产物 `EDFF9FCF…E09E8` / 手机已装 |
| **v1.3.6 / 246** | — | 2026-10-12 | **A25 收口**：中止后工具卡显示「已中止」。根因两条（搬运条件带 `output.isEmpty`；搬运只取 `_curAssistant` 而卡片在已吸收消息里）——依据 abort 帧序 `agent-loop.js:429-438`（先 `tool_execution_end`）+ `agent.js:364-377`（后 `message_end`，content 不含 toolCall）。闸门 analyze 0 / 逻辑 **52/52**（`pi110_features_test` 29→50，含两条帧序回归）/ 产物 `1087EF93…A4E0`。**真机两条判据全 PASS**：执行期 `运行中 · 2.0s→7.0s`；停止后 `bash · 已中止`（截图保留卡 + 输出 `Command aborted`） |
| v1.3.5 / 245 | — | 2026-10-12 | ⚠️ **中间构建**（修根因①后装机验证仍未过；产物被 v1.3.6 取代，**非交付物**） |
| **v1.3.4 / 244** | — | 2026-10-12 | **A25 工具执行期显示「运行中」卡**（修 LESSONS L72）：`tool_execution_start` 补建运行中卡 + 幂等 + 在飞保持 + `message_end` 搬运。闸门 analyze 0 / 逻辑 **52/52**（`pi110_features_test` 29→43）/ 产物 `1F4F7924…7744`（75,217,138 B）。真机：执行期卡 PASS；中止卡当时 UNKNOWN（v1.3.6 已修） |
| **v1.3.2 / 242** | — | 2026-10-11 | **UI 文案口径修正**（C2 探索的平板只读取证发现 App 内硬编码 pi 1.0.4）：`settings_page.dart:1128/1134/1402` 三处 →「（pi 内建）」「内嵌 pi 的…」「自 1.0.4」；纯口径、无行为变化。闸门 analyze 0 / 逻辑 **52/52** / 产物 `E0B26C6E…417A4`（75,215,110 B）/ 双端装机 + 文案复核 |
| **v1.3.1 / 241** | — | 2026-10-11 | **新功能落地**：4B 工具开关纯增量（`toolDeltaFrom`/`toggleTool` 永远输出 `+/-`，基线 pi `DEFAULT_TOOL_NAMES`；真机诊断包实证 `defaultTools = ["+powershell"]` 由 plain 基线迁移而来）+ 3B 新模型 `NEW` 标记（haiku-5-5 / gpt-6-luna）+ 2C-C1 分类器分区只读。测试 **50/50 → 52/52**（+`tool_delta_test` 42、+`model_picker_test` 34）；产物 `31FF6B4B…8652A1`（75,215,318 B）；平板+手机均装 |
| **v1.3.0 / 240** | — | 2026-10-11 | **内嵌引擎 pi 1.0.4 → 1.1.0（assetVersion 10）+ 新能力接入**（平板优先交付）：闭包改为**静态扫描 dist + npm 生产树传递**（21 根包 / 113 包；`_scratch/pi110-2026-10-11/closure.txt` 带 `file:line`；旧资产已备份）；`agent_settled.aborted` 权威中止判定 / `tool_execution_end.durationMs` 工具卡耗时 / `defaultTools` 的 `+name,-name` 增量语义；新模型 `claude-haiku-5-5` 真机可见。闸门 analyze 0 / 逻辑 **50/50**（+`pi110_features_test` 27 断言）/ 产物 `CB6D5B60…6136A3`（75,213,914 B）/ 平板 `1.3.0/240`（运行时「关于·重新探测版本」= pi 1.1.0）。**UNKNOWN**：工具卡「已中止」真机路径（视口未捕到）、分类器模型可见性 |
| **v1.2.50 / 239** | — | 2026-10-11 | **手机 02/03 顶部遥测条竖排修复 + 手机 MCP 黄字清理**：swiss(02)/glass(03) 专用遥测条窄宽阈值 420→260（手机内容宽 ≈332dp 走紧凑横排；平板不回归）；删除上一轮 OAuth 测试残留的 `probe-oauth-phone`（pi MCP 探活黄字消失）。闸门 analyze 0 / 逻辑 **49/49** / 产物 `22CF3BA1…9312`（75,170,402 B）/ 手机+平板覆盖装机 |
| **v1.2.49 / 238** | — | 2026-10-11 | **模型选择固化**（RPC set_model 后经 SettingsManager 合并写 `defaultProvider`/`defaultModel`）+ **中止卡片保持现状**（DECISIONS D29）；逻辑 **49/49**（+`model_default_test` 10 断言）；产物 `8DAD7FE5…FFAA`（75,170,262 B）；平板装机 |
| **v1.2.36 / 225** | phase-148 | 2026-10-10 | **A13 bento 日志块按稿 + A3 压缩停止键**（用户拍板）——① bento `codeBg: #1E56D0` / `codeHead: #1C4FC0`（稿逐点采样；文字亮度自适应），真机日志卡众数 `#1C54D0`（Δ2.8）；② 手动压缩期间输入区显示**停止键**（`_compacting` + `PiComposer.stopSemanticLabel`，走既有 `abort` → pi `abortCompaction()`），点后回执「已取消压缩（上下文未改动）」；真机零计费（黑洞代理）t=2.3s 命中停止键 → 取消 → 复位；新增 `compact_stop_test` ⇒ 测试 **46/46**；三处同哈希 `7CA6D310…F57EB200`（72,330,910 B） |
| **v1.2.35 / 224** | phase-147 | 2026-10-10 | **A13 色彩管线复核更正（最终交付）** —— 回退 v1.2.31「稿也做 P3→sRGB」的六处过度饱和误读（bento accent →`#1E56D0`；neubrutalism 三格 →`#FFDE59`/`#5CE1E6`/`#FF66C4`；04 徽标 →`#FFDE59`；15 徽标 →`#606C38`；aurora 主键晕 →`#00F5A0`；skeuo 面板渐变 →`#5A3821→#3A2312→#341F10`）+ **skeuomorphic VU 表盘按稿**（表盘 `#F7F3E8`、指针 `spec.error` 赤红 `#D01414`、刻度/小字 `#3A2312`）；**设备量化（P3→sRGB vs 稿直读）Δ≤5**；覆盖率正确口径 = **中位 100%、最低 86%、无三布局 <90% 的主题** ⇒ 原「候选收敛」作废；闸门 analyze 0 / 45/45 / 三处同哈希 `118D02C9…CF9D6FD` / 装机 1.2.35；教训 **L56**、规则 AGENTS §5.3 |
| v1.2.34 / 223 | phase-147 | 2026-10-10 | ⚠️ **中间构建**（只含 `theme_specs.dart`/`tokens.dart` 部分更正，设备复核后升版重建；产物被覆盖、非交付物） |
| **v1.2.24 / 213** | phase-140 | 2026-10-10 | **ISSUE-097 修复：`<support>/npm` 丢失后不会自愈** —— 根因 = `extractNpm()` 只在 `extractPi()`（用户点「安装引擎资产」）里跑，而 `start()` 只调 `_injectNpmCommand()` ⇒ 已装机后 npm 目录丢失**永不自愈**（引擎照跑、npm 能力静默消失、UI 无提示）；修法 = `start()` 在注入前补一次**幂等** `extractNpm()`（健康时仅一次 `existsSync`）；**真机** = 设备 npm 目录缺失状态下装 1.2.24 重开 ⇒ `npm 命令（npmCommand）` 由「默认」恢复为 `…/npm/bin/npm-cli.js`；测试 40/40 |
| **v1.2.23 / 212** | phase-140 | 2026-10-10 | **ISSUE-096 修复：npm 入口缺失时留下指向不存在文件的陈旧 `npmCommand`** —— 现象 = 删 `<support>/npm` 后 `npm-cli.js` 不存在但 `settings.json` 的 `npmCommand` 仍指向它，且「删目录+重启」前后 sha256 逐字节相同；根因 = `_injectNpmCommand()` 入口缺失时**直接 return**；修法 = 只清「本 App 写过的那条」（末项 `npm-cli.js`），用户自定义不动；**真机** = 路径 → None、引擎照常启动（pid 8829）。同批 **B5/B6/B14 设备级取证**（debug+release 签名试验包 + `run-as`）：B5 = marker 启动写入/用户停止删除/再启动重写/**冷启动自动拉起**（force-stop 后重开自动出现引擎 pid）；B6 = `kill -9` 后 **+8s 新 pid**、引擎卡 `已自愈 1 次`（0→1）、marker 保留；B14 = 无 npm 入口时**引擎可启动** + `settings.json` 前后**逐字节相同**（未注入/未改动） |
| **v1.2.22 / 211** | phase-139 | 2026-10-10 | **A9 组头连续化 + 过滤空态/一键出口** + **B16 诊断面扩到对话级失败（方案 A）**：① 代码 —— 纯函数 `orderSessionsByWorkspace`（簇顺序=簇内最新、簇内 mtime 降序）⇒ 组头连续化（真机 **7 卡/2 组头**，此前 default/Download/default 三段）；`_emptyText()` 三分支 + 空态 **「显示全部工作区」**（真机点后开关回 `全部工作区`）；B16 = `prompt` 只记时刻不落「→」行，入帧落 `success:false` 的 response / `message_end` 失败 / `error` 事件，判据固化为纯函数 **`messageEndFailed`**（读 `message.stopReason` / `message.errorMessage`，与 `chat_reducer` UI 口径一致）；② **首版踩坑（v1.2.21，同日中间版）** —— 门控误读**顶层** `stopReason` ⇒ 真机造出的对话级失败**一条帧都没落**，同日修正出 v1.2.22；③ **真机（FACT，零计费）** —— `httpProxy=127.0.0.1:9` 造真失败 ⇒ 诊断包含 **4 条 `message_end`**（`stopReason:"error"` + `errorMessage:"Connection error."`，usage 全 0）；正常对话**零新增帧**（新包 429 行中 `[diag]` 40 = 历史 36 + 本轮 4）；脱敏沿用（`org-***`/`ak-fcqu***`）；④ 测试 39/39（+`diag_failure_frames_test` 19 条、filter 测试增至 25 条）；闸门全绿；装机 1.2.21 → 1.2.22。方法论（判据字段位置 / IME 遮挡下点不到控件 / `input text` 空格截断）回写 LESSONS L49 |
| **v1.2.20 / 209** | phase-138 | 2026-10-10 | **A9 补齐：会话列表「只看当前工作区」开关（默认关，不改变既有行为）** —— 核对结论：分组早已实现（`sessions_page.dart:141,245,323` 渲染「工作区 · <cwd>」组头 + 当前会话强调条），过滤未实现；实现 = 纯函数 `filterSessionsByWorkspace`（关时**原样返回同一 List 实例**；开时只留 cwd 与当前工作区逐字相同者；当前工作区空/未知⇒**不过滤**）+ `_onlyCurrentWs`（默认 false，SP key `sessionsOnlyCurrentWorkspace`）+ 搜索行右侧开关（`全部工作区` / `当前工作区 N/M`）；测试 +14 条（9 纯函数 + 5 接线契约）⇒ **38/38**；**真机** = 默认 7 条/3 组头 → 开 `当前工作区 6/7` 6 条/1 组头 → 关回 7 条 → **开+重启仍为开（持久化）** → 复原默认关。残余：组头可能不连续（mtime 排序 + 相邻分组，与本次改动无关）；搜索∧过滤语义未与用户确认 |
| **v1.2.19 / 208** | phase-137 | 2026-10-10 | **ISSUE-095 修复：重命名会话在 UI 上完全不可见** —— 根因 = `listSessions()` 与聊天页 `_sessionTitle` **只取首条用户消息**，而 pi 真的落盘 `session_info.name`（`getSessionName()` 取最后一条）且 `get_state` 本就回 `sessionName`；修复 = 纯函数 `sessionNameFromLines`/`sessionNameFromTail` + `title` 名字优先（头部 60 行扫不到只读尾部 16KB）+ `_sessionName` 顶栏显示 + 改名后立刻回读；**真机** = 旧版改的名 `PD-RENAMED3` 在新版**列表与顶栏**均可见 ⇒ 反证 rename RPC 一直成功。测试 37/37。残余：⋮ 菜单改名当场回读、搜索口径取舍、克隆/分叉结果 |
| **v1.2.18 / 207** | phase-136 | 2026-10-10 | **ISSUE-094 修复：冷启动后引擎栏「导出 HTML」报 `Bad state: 当前没有会话文件`** —— 根因 = `currentSessionFile` 只有 switch/new 会写，冷启动后无人写（会话列表同时失去「当前会话」高亮）；修复 = `syncSessionFile()` + `applyState(data)`（用已有 `get_state` 回执、非空才写），聊天页零额外 RPC、引擎页 refresh 主动同步；**真机** = 冷启动直点导出从 App 侧 `Bad state:` 变为引擎侧 `Nothing to export yet…`，**有消息时不切会话导出成功**（`已导出 …html`）。测试 36/36 |
| **v1.2.17 / 206** | phase-135 | 2026-10-10 | **B4 修复：中止类错误不再落兜底**（用户拍板「现在就修」）+ **批次 C 端到端（codemode / tool_search）**：① 代码 —— `chat_reducer.friendlyError()` 加 abort/取消类分支（`aborted`/`cancelled`/`canceled`/`terminated`/`已中止`/`已取消`），正文改「已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。」；`friendly_error_test` **+16 断言**；② **真机（FACT）** —— 中止后错误卡 = `⚠ 已中止` + 上述可执行正文 + `原始错误：Request was aborted`，**不再出现 `请求失败。`**；③ **批次 C（FACT，<$0.01）** —— 内置工具按行主序开 `codemode`/`tool_search` + 重启引擎：**codemode** 工具卡入参 `{ "code": "return await tools.bash({ command: \"echo CODEOK\" … })" }` → 输出 **`CODEOK`**（**模型发起 → 脚本内真调 bash**，F1/U9 缺的端到端证据）；**tool_search** 真实回执「No matching tools found. The bash tool is already loaded…」；开关已还原 + 引擎重启；④ 闸门：analyze 0 / 测试 35/35 / 单包构建 `√ Built 68.9MB` / 产物双读 + zip + 镜像一致 / 装机 1.2.17。**残余**：`httpIdleTimeoutMs` 超时样本（两次定位失败，第二次误触桌面图标已恢复）、steer/followUp 抽样、中止正文「已中断」标记。交付记录 `pipocket/releases/VERSIONS-v1.2.17.md` |
| **v1.2.16 / 205** | phase-134 | 2026-10-10 | **ISSUE-093 修复：文本模型附图提示 + 一键切视觉模型**（用户拍板方案 A）+ **批次 B 真实失败态/中止取证**：① 代码 —— `attach.dart` 新增纯函数 `modelSupportsImages`（读 pi 目录 `input` 含 `image`；**缺字段保守判不支持**）/`findModel`/`visionModels`（同 provider 优先），`composePrompt(..., imagesSupported:)` 文案如实（不再无条件写「已作为视觉输入」）；`chat_page._pickAndAttach` 对**图片**附件在体积/类型闸口后弹三选一（**切换到支持图像的模型** / 仍然添加 / 取消），切换走 `set_model` + 回读 `get_state`；② 测试 —— `attach_test` +21 断言 + 新增 `vision_fallback_test`（20 条接线契约）⇒ 逻辑测试 **35/35**；③ **真机（FACT）** —— v4-pro + 附图 ⇒ 弹窗 ✓；取消 ⇒ 不添加 ✓；一键切换 ⇒ 模型键变 `deepseek-flash` 且附件保留 ✓；发送 ⇒ 回复图内唯一串 `PA3VISIONOK` ✓；④ **批次 B（真实付费 ≈$0.003）** —— `moonshotai-cn/kimi-k3` 真实 **402 余额不足** ⇒ 错误卡 `⚠ 402 · 余额不足` + 「前往供应商设置 →」✓（未计费）；**真中止**（长输出流式中点停止）⇒ 标题 `⚠ 已中止` ✓ 但**正文仍落兜底 `请求失败。`**（明细 `原始错误：Request was aborted`）⇒ **B4 判据未达成**（新证据，待拍板）；引擎被停 ⇒ 聊天页 `引擎未运行 · 点击前往引擎页启动` ✓；`httpIdleTimeoutMs` 超时样本**未跑**；⑤ 闸门：analyze 0 / 测试 35/35 / 单包构建 `√ Built 68.9MB` / 产物双读 + zip + 镜像一致 / 装机 1.2.16。**残余**：中止正文兜底、超时样本、中断标记、目录取不到时的提示策略。交付记录 `pipocket/releases/VERSIONS-v1.2.16.md` |
| **v1.2.15 / 204** | phase-132 | 2026-10-10 | **ISSUE-092 修复：切换会话即同步工作区**（用户拍板「解决现有，问题切换会话应同步工作区」）+ 引擎栏「工作区」卡随之刷新：① 问题（FACT）—— 跨工作区操作后引擎卡保留启动时旧值（重启才正确）；且 `sessions_page._continue → switchSession` 只发 RPC、不同步工作区，而 pi 的 `switch_session` 采用**目标会话头行 `cwd`** 重建 runtime ⇒ 页头与引擎实际 cwd 可能不一致；② 修复（4 文件）—— `session_files.dart` 新增纯函数 `workspaceToSync`（缺失/空白/同值 ⇒ null）；`switchSession` 在**成功位校验后、`sessionChanged++` 前**调 `_syncWorkspaceForSession`（写 `setCurrentPath`+`cwdOverride`+`_enteredPath`，单点覆盖点选/克隆分叉前切换/重命名）；`importSessionFile` 回执判据改用**切换前**的工作区 + 幂等兜底；`ui/engine_page.dart` 订阅 `sessionChanged` 并新增 `refreshWorkspace()`；③ **真机 A/B（零成本，四阶段 PASS）** —— `/cd` default ⇒ 两处 `pi agent/default`；`/cd` Download ⇒ 两处 `0/Download`；**工作区=Download 时切到 `pi agent/default` 组会话 ⇒ 两处同变 `pi agent/default`**（修复判据）；还原。闸门：analyze 0 / 逻辑测试 **34/34**（+`session_workspace_sync_test`：9 纯函数 + 23 接线契约）/ 单包构建 `√ Built 68.9MB` / 产物三处同哈希 `383DBD30…0F84` / 装机 1.2.15。**残余（未计 PASS）**：引擎进程实际 cwd 无零成本回读、`renameSession` 跨工作区瞬时双切样本、手机侧装机。交付记录 `pipocket/releases/VERSIONS-v1.2.15.md` |
| **v1.2.14 / 203** | phase-131 | 2026-10-10 | **平板端全量交付闭环**（用户拍板 C：UI 残余 + 功能面复测 + 重打包 + 十文档同步；有改动才升版；零成本）：① **A19 残余四笔**——18 aurora 结案为 motif/glow 表现差异（不改码）、**19「页头底 Δ40」定性 = `PiMotif.hazard` 顶部 56dp 警示斜纹带**（`theme_effects.dart:141-146`，机有/稿无 = chrome 差异）/ 20 Δ6 公差内、**22 pipog 暗变体**全元素比对（5 项 Δ0 + 3 项不符）、**平板选择器标定表**（22 卡 + 分段控件 438–478px；更正旧口径：坐标恒定，非官方主题时该控件被禁用）；② **新发现并修复：三处「实底强调块」+ PiPoG 暗单色胶囊**——稿里 π logo/模型键/状态徽标（引擎栏『运行中』、工具卡『执行成功』）是同一套「该套 accent 实底 + 对比字」语义（官方 PiPoG = 白底黑字；稿侧 22 套扫描 **19 套命中 accent**、工具卡 4/4 抽检命中），实现却分走 `accent`/`okSoft`/`okSoft` ⇒ 统一到 `brandBg/brandFg`，并新增 `chipBg`（`pipog && dark ⇒ #383838`）；非 pipog 主题三值等价 ⇒ 其余 20 套逐字节不变；③ **真机复验（FACT，P3→sRGB）**：19 Δ213→**0**、20 Δ140→**3**、21 Δ127→**0**、22 徽标 Δ223→**2** / 模型键 Δ207→**0** / 胶囊 Δ25→**0**，21·19 其余 **Δ0 无回归**，21 工具卡徽标 → accent **Δ0**；④ **功能面零成本回归**：`/tree`、`/import`×2（含**跨工作区同步**）、工具卡 + **入参条**、失败态徽标、**ISSUE-090 统计条**、会话七项菜单 + 删除会话、MCP hub、**B15 诊断开关读写**（`false→true→false`，还原关）、资源页；⑤ **整页走查**：横/竖 × 主要页面 **24 张非白比全部 > 0**；⑥ **新立项 ISSUE-092**（引擎栏「工作区」卡跨工作区操作后不刷新 = 显示陈旧，重启自证；+「切换会话是否应同步工作区」的 UNKNOWN）**待拍板**；⑦ **设备还原**：探针会话/文件清零、工作区 `pi agent/default`、主题 21 PiPoC、开关回默认、自动旋转恢复。闸门：analyze 0 / 逻辑测试 **33/33** / 单包构建 `√ Built 68.9MB` / 产物**三处同哈希** `55278AE7…BA75` + 双次读取 + zip / 装机 **1.2.14**。**花费**：1 次意外真实调用（探针 `%2Ftree`，<$0.01；会话已删，如实登记）。交付记录 `pipocket/releases/VERSIONS-v1.2.14.md` |
| **v1.2.13 / 202** | phase-130 | 2026-10-10 | **ISSUE-090 收口** + **A10 横屏补测**（用户「continue」后）：① 手机窄屏也显示统计副串 —— 改为**短副串** `1.6M tok · 95.2%`（省标签不省数值，新纯逻辑 `stripSecondaryShort` +1 断言）；② 面板标签改「**轮次 · 步数（模型推进）**」把口径写进 UI；③ **A10（无代码改动）**：横屏视口 **2014 px**、折叠内层 280 px(112 dp) ⇒ 死区 **13.9%**；**展开**态内层可见 **424 px**（内容 950 px = 380 dp，被视口截断）⇒ **可见 21.1% / 内容 47.2%**（横屏特有，两口径并列）；行为判据：卡外起点回顶 ⇒ 4 锚点精确回到顶态（1050/1545），**两次复现** ⇒ 「可正常回顶」成立（折叠态）。**踩坑回写**：横屏屏高仅 2136，沿用竖屏 `y=2400` 的 swipe 终点会**越界触发 home 手势**把 App 滑到桌面 ⇒ 制造「一直回不到顶」的假象（与 ISSUE-076 方法学①同源）。**未验证**：展开态行为判据（本轮展开动作未生效）、Test A 起点在卡内（两次落卡外）、步口径与 pi TUI 逐字对齐。闸门：analyze 0 / 逻辑测试 33 文件 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.13；**零真实调用**。交付记录 `pipocket/releases/VERSIONS-v1.2.13.md` |
| **v1.2.12 / 201** | phase-129 | 2026-10-10 | **ISSUE-090 底栏会话统计状态条 + 统计面板**（**用户需求**，附三张截图：「聊天界面加入图中功能，点开统计数据如图，放在聊天输入框底部，和『Enter发送 Shift+Enter换行……』那一行」）：输入框底部**同一行**加可点状态条 `N 轮 · M 步 · K tok/s` + `X tok · 缓存命中 Y%`，点开面板显示「会话统计」（轮次·步数/工具调用/模型用时/工具调用用时/TTFT/TPS）与「Token 用量」（总量/缓存命中/未缓存输入/缓存读取/缓存写入/输出/费用）。**口径回源 pi TUI**（`dist/modes/interactive/components/footer.js`）：用量按 `usage` 累加、命中率 = `cacheRead/(input+cacheRead+cacheWrite)`；**时延类只能实时观测**（pi 不落时长）⇒ 历史/导入会话显 `—`（不猜）。需求截图自带算术已独立复核（`1,296,748+401,350,400+688,483=403,335,631`、`99.7%`）。实现：新纯模块 `usage_metrics.dart`（36 断言）+ reducer 用量/计时（**新增 `tool_execution_start` 处理**）+ `PiComposer.statsBar` + 面板。真机：历史会话 `4 轮·52 步·—`/`1.6M tok·95.2%`（面板 1,621,621 tok 自洽）；实时会话（1 次真实调用）`1 轮·1 步·4 tok/s`、模型用时 1 秒、TTFT 802 毫秒、TPS 4 tok/s；空会话全 0/—。闸门：analyze 0 / 逻辑测试 **33 文件** / 单包构建 / 产物双次哈希 + zip / 装机 1.2.12；花费 **$0.0002**。交付记录 `pipocket/releases/VERSIONS-v1.2.12.md` |
| **v1.2.11 / 200** | phase-128 | 2026-10-10 | **ISSUE-089 诊断包脱敏漏口**（安全向）+ **A3 跨供应商/中止样本**：旧脱敏只认 `sk-`/`Bearer`/JSON 凭据字段，而 provider 的 429 错误文本会**原样回显**账号/密钥/工作区标识（真机实测 `org-038d…`、`<ak-fcqugx…>`、`wrk_01M2…`）⇒ 它们既进引擎日志也进**导出的诊断包**。修复 = token 前缀族扩至 `sk\|ak\|pk\|rk\|api\|key\|tok\|token`、新增平台标识符规则（只留前缀 `org-***`/`wrk-***`）、`<id>`⇒`<***>`；测试 +11 断言（含 3 条负例）⇒ 32/32；**真机**导出诊断包 36,574 字节三处标识 **0 泄露**。**A3 另一半**：同一 30.6k 会话跨供应商压缩 —— deepseek **成功 7,206 ms**、moonshotai-kimi **807 ms 429 余额不足**、opencode-go-qwen **1,039 ms 429 月度上限**；**中止样本** `aborted:true`/`Compaction cancelled`/`elapsedMs=7078` ⇒ **客户端中止第一次有痕**（解释历史「abort 无痕」＝诊断面未开）。**两条自我更正**：诊断帧**有** RPC response 行且**带 elapsedMs**；qwen 那次**确实发过请求**（此前读的是滞后视图）。闸门：analyze 0 / 32-32 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.11。花费 ≈$0.005。交付记录 `pipocket/releases/VERSIONS-v1.2.11.md` |
| **v1.2.10 / 199** | phase-127 | 2026-10-10 | **B15 compact 诊断开关 UI 化** + 过时文案更正 + **A3 收尾**：`diagCompactFrames` 此前只是 `engine_args.json` 的自定义键（`engine_service.dart:268`），`SettingsManager` 只能写 `args/namedArgs/extensions` ⇒ 用户在 App 内**无法开启诊断面**（release 私有目录 adb 也不可写）⇒ A3 卡死；本轮做成「设置 → 压缩与重试」开关（写顶层键、关删除、注明重启生效）+ `diag_switch_test`（13 条契约断言 ⇒ 逻辑测试 **32 文件**）。**A3 收尾（FACT）**：合成 30.6k token 会话经 F3 `/import` 导入 → 手动压缩 → 引擎日志诊断帧给出 **请求→首帧 12.68 ms、请求→完成 7,206 ms（7.2 s）**，**未复现 stall**；对照 v1.2.9 无诊断面时 App 侧**完全无痕** ⇒ 解释 ISSUE-061「abort 无痕」。顺带更正设置页过时文案（「附件输入批次3后排期」→ 如实说明，附件早已可用，上限 2000×2000/4.5 MB）。闸门：analyze 0 / 32-32 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.10。花费：2 次真实调用 ≈ **$0.004**。交付记录 `pipocket/releases/VERSIONS-v1.2.10.md` |
| **v1.2.9 / 198** | phase-126 | 2026-10-10 | **ISSUE-088 带附图消息重复气泡**（回显去重失配）+ **B12 图片附件真机** + **F5 图像生成能力判定**（用户授权花费轮，**真实调用 2 次**）：带附件时 pi 会在用户消息文本后追加图片归一化注记 `[Image: original 2136x3200, displayed at 1335x2000 …]`，而 App 的回显去重是**精确文本比对** ⇒ 失配 ⇒ 引擎那条被当新消息吸收 ⇒ **同一条消息两条气泡**；修复 = `_matchPendingEcho()`（精确优先；**仅当**追加段以 `[Image: …]` 开头才认作同一条，避免误吞「hi」后真发的「hi there」）+7 条断言（含 2 条负例）⇒ 31/31。**A/B**：v1.2.8 双气泡 ⇒ v1.2.9 单气泡。同批 **B12**：`+` 附图 → 视觉模型 `deepseek-flash` 回复**图内文字**（`MCP mcpmock · echo_text`、`0:54 10月10日 周六`，均只存在于附图内）；**FACT（零成本 RPC）**：三家凭证 **35 个模型 `type` 全为 `chat`**（无 `image`/`classifier`）⇒ F5 的 codemode 图像生成/分类器**受能力阻塞而非预算**；并拿到视觉模型清单与 `inputLimits`（max 2000×2000 / 4.5 MB）。闸门：analyze 0 / 31-31 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.9。交付记录 `pipocket/releases/VERSIONS-v1.2.9.md` |
| **v1.2.8 / 197** | phase-125 | 2026-10-10 | **ISSUE-087 工具卡失败态徽标**（渲染层假成功）+ **A12 残余/B11 引擎级验证**：`ChatBlock.isError` 一直被 reducer 正确记录，但 **UI 从不读它**（`_badge()` 硬编码成功分支、页面未传参）⇒ MCP `Tool … not found` 等失败回执全顶着绿色「执行成功 · 0.0s ✓」；修复 = `PiToolCallCard` 增 `isError`、失败分支在成功分支**之前**渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）、页面传 `isError: b.isError`、新增 `tool_error_badge_test`（11 条契约断言 ⇒ 逻辑测试 **30 → 31 文件**）。真机 A/B（同一 hidden 会话）：v1.2.7「执行成功 ✓」⇒ v1.2.8「**执行失败 ✗**」，direct 仍成功（无回归）。同批零成本验 **B11 进程级启停**（`direct` ⇒ initialize+list+call；`hidden` ⇒ 仅 initialize、调用 `not found`+`isError:true`）与**入参条**（真实 MCP 名 → `[MCP] × · ×` + `入参: {…}`）。闸门：analyze 0 / 31-31 / 单包构建 / 产物双次哈希 + zip / 装机 1.2.8。交付记录 `pipocket/releases/VERSIONS-v1.2.8.md` |
| **v1.2.7 / 196** | phase-124 | 2026-10-10 | **A5 会话类 RPC 补成功位校验**（ISSUE-075 同族）+ **A1 空会话首条实跑收尾**：`exportHtml`/`forkPoints`/`forkFrom`/`cloneSession`/`renameCurrent` 五处补 `_ensureRpcOk` 且**先校验后副作用**，消掉「导出/克隆/分叉/改名失败仍弹成功」「forkPoints 失败被说成没有可分叉消息」五类假成功（调用点本来就有 toast ⇒ 未改 UI）；真机（停引擎）克隆「克隆失败：引擎未运行」、导出「导出失败：引擎未运行」。A1：空会话首条回复 `A1CHECKOK`、无 410，出厂默认留空生效，根因复核 `model-resolver.js:40` = `kimi-k3`（旧值即被 410 的 kimi-k2.6）⇒ 根因随换代消除；**仅 1 次真实调用 <$0.01**。闸门：analyze 0 / 逻辑测试 30/30（`rpc_result_guard_test` +19 断言）/ 单包构建 / 产物双次哈希 + zip / 平板装机。交付记录 `pipocket/releases/VERSIONS-v1.2.7.md` |
| **v1.2.6 / 195** | phase-123 | 2026-10-09 | **F6 Pi Packages 选型 + 安全评估**（ISSUE-086，[TODO.md](TODO.md) §7 F6）：**安全评估**（回源 pi 1.0.4）—— 落点 `<agentDir>/npm`（与 `auth.json` 同处私有目录）、npm 参数**无 `--ignore-scripts`**（安装即执行依赖包脚本）、扩展**在 pi 进程内**加载（与引擎同权限）；**选型结论 = 本批不预装任何第三方包**（五判据逐条：与内置 MCP 重复 / pi 已内置 compaction / D16 ③ / D8 隐私 / 沙盒不具备 git·LSP·外部 CLI），三项列「待评」（RESEARCH **R17** + **U14**）；**唯一代码改动** = 安装确认框加四行安全提示 + 按钮「我已了解，安装」。闸门：`dart analyze` 0 / 逻辑测试 **30/30 文件** / 单包构建 / **产物双次哈希 + zip 校验** / 平板覆盖安装 / 截图非白 0.9997；真机**点取消退出、未执行安装**（`packages` 仍 0 项、无残留 node 进程）。交付记录 `pipocket/releases/VERSIONS-v1.2.6.md` |
| **v1.2.5 / 194** | phase-122 | 2026-10-09 | **F5 输出侧图片渲染**（ISSUE-085，[TODO.md](TODO.md) §7 F5）：`read` 读图片文件 / 工具结果 / 消息 content 里的 `{type:"image",data,mimeType}` 块 ⇒ 工具卡与消息流**渲染出图**（此前被 `chat_reducer` 静默丢弃），带 caption 与点图放大（`InteractiveViewer`），>8 MB 只说明不解码。**范围定案**：分类器 = codemode `models.classify()`、图像 = codemode `models.generateImages()`、虚拟模型 = 扩展 API `registerVirtualModel()` ⇒ App 侧均不可直接做，只消费结果（功能书 §6.1:588-592）。**零真实调用 A/B**：假 key + 设备本地 mock 让 pi 真调 `read` 读 PNG ⇒ 真实 image 块会话 ⇒ 用 F3 的 `/import` 导入：v1.2.4 无图 / v1.2.5 有图。闸门：`dart analyze` 0 / 逻辑测试 **30/30 文件**（`chat_reducer_test` +16 断言）/ 单包构建 / 产物双次哈希 + zip 校验 / 平板覆盖安装 / 截图非白 0.8383–0.9985。交付记录 `pipocket/releases/VERSIONS-v1.2.5.md` |
| **v1.2.4 / 193** | phase-121 | 2026-10-09 | **F4 资源管理 UI**（ISSUE-084，[TODO.md](TODO.md) §7 F4）：设置页「扩展与技能」组新增**只读**资源页 —— 技能 / 提示模板 / 主题三节清单（名称 + 来源徽标 + 描述 + 路径）+ 点击看**原文**（读 `sourceInfo.path` 真实文件）+ 空态给出目录与命名规则；主题节标注「TUI 专用、App 不消费、对 RPC 宿主是否生效**未验证**」。**清单直接取 pi 的 `get_commands`**（不重做扫描/校验，避免 D19 类漂移）。**只读 v1 定案**（写入=重做 pi 扫描校验 + 写后需重启引擎 + App 无文件选择器；用户等价通道 = `skills`/`prompts`/`themes` 路径列表指向 `/sdcard`）。⚠️ **v1.2.3/192 为中间构建**（主题跨目录回落假路径缺陷）⇒ 修 + 重建。闸门：`dart analyze` 0 / 逻辑测试 **30/30 文件**（新增 `resource_catalog_test`，39 断言）/ 单包构建 / 平板覆盖安装（数据保留）/ 截图非白 0.6845–0.9986。真机：经路径列表注入 `/sdcard` 样例 ⇒ 资源页 1/1/1 逐条对应、原文可读、空态正确；验完设备还原。交付记录 `pipocket/releases/VERSIONS-v1.2.4.md` |
| **v1.2.2 / 191** | phase-120 | 2026-10-09 | **F3 会话命令面补齐**（ISSUE-083，[TODO.md](TODO.md) §7 F3）：新增两条**零模型调用**的本地命令 —— `/import <会话文件.jsonl>`（校验头行 → 按 `slug(cwd)` 落位 `pihome/sessions/` → `switch_session` → 工作区链路同步）与 `/tree`（`get_tree` 只读概览：条目/分支端点/分叉点/当前分支长度/旁支）。**回源结论**：RPC 无 import 命令（用 `switch_session` 拼）、`navigateTree` 只给扩展（`rpc-mode.js:240-248`）⇒ 就地切分支不可达，已如实登记。闸门：`dart analyze` 0 / 逻辑测试 **29/29 文件**（新增 `session_files_test`，46 断言）/ 单包构建 `√ Built 68.9MB` / 平板覆盖安装（数据保留）/ 截图非白 0.7755–0.9995。真机：`/tree` 空会话 `2/1/0/2`、含分叉 fixture `4/2/1/3/1`；`/import` 成功（`3 条`、`$0.00`）与失败闭合、跨工作区同步；探针会话与 fixture 已清理。交付记录 `pipocket/releases/VERSIONS-v1.2.2.md` |
| **v1.2.1 / 190** | phase-119 | 2026-10-09 | **F2 工具暴露管理**（ISSUE-082，[TODO.md](TODO.md) §7 F2）：MCP **4 级** `exposure`（第五级 `model-only` 真机拒绝）+ 服务器级/工具级 `toolExposure`，读写**直读/直写** `<pihome>/mcp.json`（`pi mcp` 无 `--tool-exposure` 且 `mcp add` 同名整体替换条目 ⇒ 走 CLI 会丢配置）+ 设置页「暴露策略」抽屉（服务器级下拉 + 覆盖增改删）。闸门：`dart analyze` 0 / 逻辑测试 **28/28 文件**（`mcp_config_test` +44 断言）/ 单包构建 `√ Built 68.9MB` / 平板覆盖安装（数据保留）/ 截图非白 0.8556–0.9995。真机：改 `deferred` + 覆盖 `special_tool=hidden` ⇒ **`pi mcp list --json` 回显 `"exposure":"deferred"`、`"errors":[]`**（pi 自身加载器独立判据）+ 重启后持久。交付记录 `pipocket/releases/VERSIONS-v1.2.1.md` |
| **v1.2.0 / 189** | phase-118 | 2026-10-09 | **PiPoC / PiPoG 合并为单 App**（用户拍板，[DECISIONS.md](DECISIONS.md) D22）：删 Gradle 双 flavor，`applicationId` 固定 `com.pipocket.pipoc`、标签 **PiPocket**；默认主题固定 **21 PiPoC**（22 套仍可运行时切换）；旧数据不迁移。**同时交付 F1**：设置页「内置工具」新增 `codemode` / `tool_search` 开关（**默认关**，用户拍板 (a)）。闸门：`dart analyze` 0 / 逻辑测试 **28/28** / **单包**构建（不再带 `--flavor`）`√ Built 68.9MB` / 平板覆盖安装（**数据保留**：引擎就绪 `deepseek-v4-pro`）/ 截图验页非白 0.9995。交付记录 `pipocket/releases/VERSIONS-v1.2.0.md` |
| **v1.1.75 / 187** | phase-117 | 2026-10-09 | **手机线（PMA110）首轮修复**：composer pill **52 dp → 47 dp**（稿 37 dp）—— dense 路径 `minHeight 42→32`、`padding 5→2.5`、`contentPadding.vertical 10→6`；`dart analyze` 0 / 27 测试 / 双 flavor 构建 / **双端装机**（平板+手机）均 ✅。**确立口径**：手机稿无状态栏、无底部导航 ⇒ 与真机布局**非线性压缩**（页头 +56 dp、composer −112 dp）⇒ 禁止整页 1:1，只做逐元素锚定 + 令牌比对。残余 10 dp 属「保真 vs 触控目标」取舍，**2026-10-09 已拍板选 (a) 接受**（[DECISIONS.md](DECISIONS.md) D21）。交付记录 `pipocket/releases/VERSIONS-v1.1.75.md` |
| **v1.1.74 / 186** | phase-116 | 2026-10-09 | **收尾轮**：新增两个**套级机制** ——`PiThemeSpec.workdirBg`（null ⇒ `paneAlt`；**15 = `#D8E0D0`**）与 `PiThemeSpec.pillBg`（null ⇒ 画布色；**05 = `#FFFFFF`、17 = `#41144B`**），使用点各一处、**默认行为不变**；真机复验：15 工作区框 `paneAlt #E4ECE0 → #D8E0D0`（竖屏 36 行带 ≈30dp ✓）、05 pill `#F5F4F0 → #FFFFFF`、17 pill `#28124D → #41144B`、**22 暗变体全元素 Δ0**；并核验 **21/22 官方双变体接线**（21 亮 = 稿 Δ0 / 暗 = `_pipocDark` 逐字节；22 亮 = `_pipogLight` 逐字节 / 暗 = 稿 Δ0）。切档要点：`pick.select` 滚动后分段坐标失效 ⇒ **重开选择器再点 `(900,458)`/`(1032,458)` + rail 色校验**。交付记录 `pipocket/releases/VERSIONS-v1.1.74.md` |
| **v1.1.73 / 185** | phase-115 | 2026-10-09 | **逐套过第二轮 · 15 organic（有机亲自然）**：**F-34** canvas/pane 取值偏暖 —— 稿是**冷绿白**（canvas `#F4F7F2`、pane `#F0F5EF`），spec 是暖奶油（`#FAF7F0`/`#F2EEE4`）⇒ 改这两枚令牌；真机 rail/pane **Δ11→Δ0**、页头（canvas）**Δ7→Δ1**。另**纠正**：遥测格底色经竖列扫描定位后 **稿 `#E4E9C7` vs 机 `#E9EDC8` Δ5 = 匹配**（先前「三格三色/Δ20」是取样框落错 y 的假缺陷）。交付记录 `pipocket/releases/VERSIONS-v1.1.73.md` |
| **v1.1.72 / 184** | phase-114 | 2026-10-09 | **遗留收口四项**（用户「先收口再15」）：① **聊天栏 pane 底 → 结案非缺陷**：跨 18 套稿审计（取页头下方空处）**13 套 = 画布色 Δ0**、无一套是 pane 独有值 ⇒ 实现（画布色）符合多数派；v1.1.68–71 记的「Δ7/Δ10/Δ12」是**取到稿内消息气泡**的假缺陷（LESSONS L28 同族）⇒ 不改代码。② **F-32 按稿删除**（12 story 章节块的「章节进行中」标题稿中不存在；状态在运行卡 + rail 徽章已可见）——同时把左竖条改为**贯通整块**（稿实测 56dp），用 `IntrinsicHeight + Row(stretch)`（AGENTS §5.2 认可写法）；真机复验标题消失、竖条贯通、整页完整（横 0.4979 / 竖 0.4094 非白）。③ **13 文案变体 → 维持统一文案**（多数派 + 不为单套做 26 份特例）。④ **浅色 codeBg 语法预设修正 5 套**（04/08/11/13 走默认 vsDark、16 显式 vsDark ⇒ 补/改 `vsLight`，与既有约定 05/12 一致）；**量化**：最差语法色对比度 1.83–2.41 → **3.56–4.69**。交付记录 `pipocket/releases/VERSIONS-v1.1.72.md` |
| **v1.1.71 / 183** | phase-113 | 2026-10-09 | **逐套过第二轮 · 14 dense（数据高密）**：**F-33** 终端矩阵（`TELEMETRY/VALUE/STATUS`）容器用 `t.codeBg`，而 14 的 `codeBg` = `#0D1117` = **本套画布色** ⇒ 面板与画布同色（Δ12）；稿的矩阵面板 = **卡色 `#161B22`** ⇒ 改 `t.bgRaised`。真机复验矩阵值列空处 `#0D1116` → **`#161B22`**（Δ0）。**反向于 F-15 的一例**：不是「稿有实底、实现没有」，而是「实现用 codeBg、稿用 card」⇒ 判据始终是按稿采样。另复验：canvas/card/rail/pane/会话卡/引擎栏页头 Δ0–1、日志块 = 本套 codeBg ✓、工作区框 = `paneAlt` `#090D12` ✓（F-24）、模型键 `#00D2FF` Δ0、输入 pill = 画布色 Δ0（决定 1 在本套成立）。交付记录 `pipocket/releases/VERSIONS-v1.1.71.md`；台账 §14 第二轮 |
| **v1.1.70 / 182** | phase-112 | 2026-10-09 | **逐套过第二轮 · 12 story（叙事驱动）**：**F-31** 章节块三指标前缀 —— 真机是 `t.accent` 圆点（`●601ms`/`●362MB`/`●—`），稿里是**表情图标** `⚡/🧠/📦`（引擎稿 + 竖屏稿一致）；根因 12 走专用 `_telStory()` 且硬编码圆点（通用渲染器本有 `iconChars` 支持）⇒ 改为「表情 + 值」行，并把默认图标提为文件级 `_kTriadIcons` 供两处共用（无新字段）。真机复验 `●601ms → ⚡657ms`、`●362MB → 🧠409MB`（**🧠 的粉色正是曾让 p3cmp 报「模型键 Δ136」的假缺陷来源**）。另复验：canvas/card/pane/rail/会话卡 Δ0、输入 pill Δ1、模型键底 Δ0、章节块底 Δ6、工作区框 `paneAlt` 一致。**遗留待拍板**：章节块「章节进行中」标题稿中不存在（信息在别处已可见）⇒ 删/留请你定。交付记录 `pipocket/releases/VERSIONS-v1.1.70.md`；台账 §12 第二轮 |
| **v1.1.69 / 181** | phase-111 | 2026-10-09 | **逐套过第二轮 · 11 feature（功能矩阵）**：**F-30** 遥测条**中格高亮缺失** —— 实现三格同色 `t.accent@12%`（真机 `#FEF1CF`），稿里中格（APP 内存）= **amber-200 `#FDE68A`**、左右格 = amber-100 `#FEF3C7`（引擎稿与竖屏稿一致 ⇒ 是设计高亮）；改用 `blockColors` 逐格给色（无新字段）⇒ 真机三格 **Δ0/0/0**（改前 Δ8/69/8）。另复验：canvas/card/pane/rail/会话卡 Δ0、遥测容器底 Δ1、模型键 Δ1、日志块与稿一致（F-15/F-20 家族）。交付记录 `pipocket/releases/VERSIONS-v1.1.69.md`；台账 §11 第二轮 |
| **v1.1.68 / 180** | phase-110 | 2026-10-09 | **逐套过第二轮 · 10 hero（主角中心）**：**F-29** Hero 渐变卡三格**叠加方向反了** —— 实现用白叠加 `.14`（格比卡面**亮**，`#344161/#3D5496/#4169C9`），稿是**黑叠加**（格比卡面**深**，`#0D162B/#162961/#193C8E`），Δ54/53/59；逐格反推稿的 α ≈ 0.31/0.22/0.21（均值 .25）⇒ 改 `Colors.black.withValues(alpha: .25)`。真机复验三格 **Δ3/6/3**，对照点（卡顶带）保持不变。另复验通过：canvas/card/pane Δ0、heroGradient/accent/模型键 Δ0、**输入 pill = 画布色 ✓（决定 1 在本套成立）**、**工作区框 = `paneAlt` 逐字节 ✓（F-24）**。交付记录 `pipocket/releases/VERSIONS-v1.1.68.md`；台账 §10 第二轮 |
| **v1.1.67 / 179** | phase-109 | 2026-10-09 | **用户对 4 项遗留的拍板落地**：① composer 底色**按多数派**改画布色（稿 12 套：canvas Δ0 于 7 套、input 3 套、card 1 套）——真机 6 套抽检 5 命中，**05 为少数派 Δ15 的已知代价**；② 会话栏分组表头**保留**（不改代码，标注为已决策）；③ 工具卡「入参」条**按稿实现**：全主题 `codeBg` 实底 + 亮度自适应（稿 8 套审计 06/07/08/09/21 逐字节 = 各套 codeBg）——**未产出 MCP 工具卡 ⇒ 未验证**（判据与路径见交付记录 §5）；④ **F-24 跨主题复测结案**：竖列扫描显示 paneAlt 逐字节命中 7/10 套 ⇒ 原「12/17/21 不符」是**取错行的假缺陷**，方法教训升级为 LESSONS **L28**。交付记录 `pipocket/releases/VERSIONS-v1.1.67.md` |
| **v1.1.66 / 178** | phase-108 | 2026-10-09 | **逐套过第二轮 · 09 oled（纯黑 OLED）**：① **F-26** 卡片表面值错 —— 09 `card` = `#05080A`（与纯黑画布几乎同色 ⇒ 面板看不见），稿逐点采样全部 **`#101014`** ⇒ 改 `card: #101014`；② **F-28（跨主题）** 深色主题的会话栏搜索框被映射成**画布色**（09 = 纯黑，框消失）—— `fieldBg => dark ? bg : bgRaised`，而稿 **10 套审计 8 套 = `card`（Δ0）**、无一套是 canvas ⇒ 统一 `bgRaised`。真机复验：09 卡片/搜索框 → `#101014`；**跨主题抽检 22 `#1E1E1E` / 14 `#161B22` / 17 `#201035` 三套与稿逐字节相同**。交付记录 `pipocket/releases/VERSIONS-v1.1.66.md`；台账 §09 第二轮 |
| **v1.1.65 / 177** | phase-107 | 2026-10-09 | **逐套过第二轮 · 08 softui（新拟态进化）**：三处中性面令牌误用 —— ① **F-23** 遥测三块用了 `bgRaised`，而本套 `card == canvas == #EDF1F7` ⇒ 与画布同色（稿实底 `#E2E8F0` ≈ `pane`）⇒ 改 `t.bgSide`；② **F-24** 工作区路径框用 `bgSoft`（本套 = 暖粉 `#FDE2E4`）⇒ 稿 `#DBE1EC` = `paneAlt` ⇒ 改 `t.bgPanel`；③ **F-25** 输入区「＋」附件圆钮同样用了 `bgSoft` ⇒ 稿 9 套审计该圆为**中性面**（canvas/card，从不是 accent-soft）⇒ 中性态改 `t.bg`。三处真机逐项复验通过（#FEE2E4→#DBE1EC、#EDF1F7→#E4E9F2、#FEE2E4→#EDF1F7）。交付记录 `pipocket/releases/VERSIONS-v1.1.65.md`；台账 §08 第二轮 |
| **v1.1.64 / 176** | phase-106 | 2026-10-09 | **逐套过第二轮 · 07 dimensional（多维分层）**：**F-22** 引擎页「内嵌引擎自检」提示行在**空态**被画成 `codeBg` 实底块（07 下是蓝块），而稿（06/07/21 三套逐行采样）此处**无填充无边框、纯文本**（彩色实底只在引擎日志块）⇒ 空态改纯文本（`text2`），有输出时仍用 codeBg 容器 + 亮度自适应。真机复验：该区主色 **#2463EB 56% → #FFFFFF 47%**。同时复验通过 F-19/F-21（危险色 / 页头指标贴右框 19.2dp，稿 19.0dp）；首轮的「输入区 Δ32 / 模型键 Δ39」经 **P3 纠正** + 换点确认为**取色假缺陷**（真实 Δ0–1）。交付记录 `pipocket/releases/VERSIONS-v1.1.64.md`；台账 §07 第二轮 |
| **v1.1.63 / 175** | phase-105 | 2026-10-09 | **页头三项指标贴紧聊天框最右侧（F-21，用户报修 + 要求作用于全部主题）**：改前「上下文 % / 金额 / 条数」浮在栏中（距右框 **127.2dp**，稿 19.0dp）。根因两层 —— ① `Row(mainAxisSize.min)` 下 `MainAxisAlignment.end` 是空操作；② `Flexible(loose)` 的**份额余量留在行尾** ⇒ 后一组永远贴不到右框。修复：两组都改 **`Expanded`（tight）** + 指标组 `Align(centerRight)`（`app/lib/ui/chat.dart` 页头，共享组件 ⇒ 天然覆盖 22 套主题）。真机复验：**19.2dp**（稿 19.0dp），06 与 21 两套一致。交付记录 `pipocket/releases/VERSIONS-v1.1.63.md`；台账 §F-21 |
| **v1.1.61 / 173** | phase-104 | 2026-10-08 | **逐套过第二轮 · 06 flat（现代纯平）**：① **F-18** 引擎日志块/自检块值不符（真机深板岩 `#1E293B` vs 稿强调蓝 `#1E88E5`）⇒ `codeBg`/`codeHead` 按稿写回（`#1E88E5`/`#1D4ED8`，与 07 同模式）；② **F-19** 危险色挂错按钮（引擎页「强制重启」误标红、右栏「停止引擎」该红未红；跨 6 套稿一致）⇒ 位置对调；③ **F-20** 彩色 `codeBg` 实底文字不随亮度自适应（F-18 后工具卡展开输出深字压蓝底不可读）⇒ 同一条 `computeLuminance` 规则推广到工具输出/markdown 代码块/自检块/MCP CLI 块。**方法学新事实**：真机截图是 **Display P3**（sRGB→P3 换算逐字节命中）——首轮「遥测块 Δ36/26/18」是假缺陷。交付记录 `pipocket/releases/VERSIONS-v1.1.61.md`；台账 §06 第二轮 |
| **v1.1.59 / 171** | phase-103 | 2026-10-08 | **05 巨型 RPC 值「字体还是扁的」修正（F-17）**：F-12 只治了字距，字形本身仍宽 —— 真机数字宽高比 **1.32–1.79**（Syne 800）vs 稿 **0.61–0.72**（≈2.5 倍宽），且稿的 `ms` 是**小号单位**（x 高 = 数字高 ×0.389）而实现里与数字同号。处置：巨型值改 `Text.rich` = **数字（05 body 族 Inter w800）+ 单位 ×0.53**，删掉 Syne 等比字距 hack；真机复验数字宽高比 **0.75–0.83**、等高 47px、单位比 **0.404**。**双 flavor 同批**（v1.1.58 的 pipog 欠账还清）—— `pipocket/releases/VERSIONS-v1.1.59.md`；台账 §F-17 |
| **v1.1.58 / 170** | phase-102 | 2026-10-08 | **逐套过（05 起）第二轮：用户报修三件套 + 一整类连带缺陷** —— ① 05 巨型 RPC 值**字距按字号等比**（原把 72–96pt 的 `-2.5` 套到 26dp，`132ms` 挤成一团）；② 页头第 2 行三项指标**紧贴右框**（页头内边距 24→14dp）；③ 07 签名格**文字居中**；④ **按稿修正 7 套 `codeBg`**（引擎日志/代码块底色：04/07/08/10/11/13 原落到深色兜底 `#262624`、16 值不符 ⇒ 逐套按稿采样写回）+ 日志文字**按底色亮度自适应**；⑤ 模型键改 `FittedBox(scaleDown)`：放不下**缩字号不丢字**。⚠️ pipog 欠账已由 v1.1.59 还清（台账 `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md` §F-12…F-17） |
| v1.1.57 / 169 | phase-102 | 2026-10-08 | ⚠️ 中间产物（页头 `topPadV` 10→5、两行间距 7→3 收敛） |
| v1.1.56 / 168 | phase-102 | 2026-10-08 | ⚠️ 中间产物（**比对基线纠正**：平板 `font_scale=1.25` 与设计稿 1.0 不可比 ⇒ 钉 1.0；回退上一版误改的页头/键内字号） |
| v1.1.55 / 167 | phase-102 | 2026-10-08 | ⚠️ 中间产物（chips : 指标 = 4:3，给模型键留够稿所需宽度） |
| v1.1.54 / 166 | phase-102 | 2026-10-08 | ⚠️ 中间产物（模型键高 25→21dp、限宽 200→220dp） |
| **v1.1.53 / 165** | phase-101 | 2026-10-08 | **逐套对齐 05–22（平板，18 套 × 5 轮）**：签名组件按稿重写（`_TelSkin` 参数化 + 05 巨型/12 章节/14 终端矩阵/17 Win95/20 VU 五个专用 builder）、**字号按稿量测校准**（值 17→13dp）、**窄槽自适应**（去表情 + 缩字号，修真实值被省略）、**帧率语义修复**（`totalSpan` → vsync 间隔，`1299.4`→`90.1 帧/s`）、平板模型键限宽 150→200、18 极光压暗、20 VU 改横向刻度条（`pipocket/releases/VERSIONS-v1.1.53.md`；台账 `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md`） |
| v1.1.52 / 164 | phase-101 | 2026-10-08 | ⚠️ **中间产物**（签名已按稿、窄槽未自适应；被 v1.1.53 取代，产物与台账已删） |
| v1.1.51 / 163 | phase-101 | 2026-10-08 | ⚠️ **中间产物**（签名结构已按稿、字号未校准；被 v1.1.53 取代，产物已删） |
| **v1.1.50 / 162** | phase-100 | 2026-10-08 | 遥测按用户精确要求：副行改**实测帧率**（`xx 帧/秒` / `xx FPS`，新增 `PiFps`）、APP 图标改 `🧠`、**聊天页去表情 + 三卡同行 + 极限压缩字号**（`pipocket/releases/VERSIONS-v1.1.50.md`） |
| **v1.1.49 / 161** | phase-100 | 2026-10-08 | 04 neubrutalism 遥测**按稿采样改色**（黄 `#FFDE59` / 青 `#5CE1E6` / 洋红 `#FF66C4`）+ 表情图标（`pipocket/releases/VERSIONS-v1.1.49.md`） |
| **v1.1.48 / 160** | phase-99 | 2026-10-08 | swiss 遥测三列**宽度自适应**（窄列纵向堆叠 + 横线分隔），承接 v1.1.47 同因（pipocket/releases/VERSIONS-v1.1.48.md） |
| **v1.1.47 / 159** | phase-99 | 2026-10-08 | 遥测卡**宽度自适应**：聊天右栏窄列改纵向堆叠，修「显示不全」（pipocket/releases/VERSIONS-v1.1.47.md） |
| **v1.1.46 / 158** | phase-98 | 2026-10-08 | 逐风格第 4 套 **neubrutalism**：遥测三卡按稿（彩色卡 + 3px 黑边 + 硬阴影 + 文字居中）；青/洋红无令牌暂用 ok/error（pipocket/releases/VERSIONS-v1.1.46.md） |
| **v1.1.45 / 157** | phase-98 | 2026-10-08 | 引擎页「已加载 / 保活」两卡**等高对齐**（IntrinsicHeight + stretch）；AGENTS 落盘「构建三校验」硬规则 |
| **v1.1.44 / 156** | phase-98 | 2026-10-08 | glass 遥测卡内文字**全部居中**（按用户目标图） |
| **v1.1.35 / 147** | phase-97 | 2026-10-08 | **手机端逐项对齐（第三轮）**：引擎页按钮改**一行三键**、KPI 改**单列**（按稿）；设置页手机竖屏**去掉左导航**（按用户指令，平板保持两级树）；**底部导航按用户决定保留**（`pipocket/releases/VERSIONS-v1.1.35.md`） |
| **v1.1.33 / 145** | phase-96 | 2026-10-08 | **手机 360dp 顶栏五项同行且全部可读**（短标签/短模型名/去下拉箭头/等分 flex/去逐键 Flexible）；排查发现**手机此前滞后 12 个版本（v1.1.21）**，已同步（pipocket/releases/VERSIONS-v1.1.33.md） |
| **v1.1.21 / 133** | phase-95 | 2026-10-08 | **修复聊天输入框未贴底**：底部让位被算两遍（main.dart 全局让位 + 输入区自身 `SafeArea`）⇒ 输入区那层关掉 bottom（交付记录 `pipocket/releases/VERSIONS-v1.1.21.md`） |
| **v1.1.20 / 132** | phase-94 | 2026-10-08 | **PiPoC 方案像素级对齐**：官方「遥测三格条」（RPC 延迟/APP 内存/MCP 生态，真实测量）、rail 圆角方块图标、团队胶囊+方块徽标、运行时单行右对齐、输入区贴底、芯片强调色实底、设置导航 NEW 徽标（交付记录 `pipocket/releases/VERSIONS-v1.1.20.md`） |
| **v1.1.18 / 130** | phase-93 | 2026-10-08 | **用户实测四类 UI 问题修复**：底边被系统导航条遮挡（页面内容让位）、会话列表卡片化 + 当前会话强调显示、设置页顶部主题数据表头、引擎栏对照设计稿核对（交付记录 `pipocket/releases/VERSIONS-v1.1.18.md`） |
| **v1.1.16 / 128** | phase-91 | 2026-10-08 | **手机侧全量回归收尾**（引擎启动 / 工具调用 / MCP UI 增删全 PASS）+ 工具卡窄屏写法对齐 + 多风格四栏结构抽样核对（13/17 与 bento 同构）（交付记录 `pipocket/releases/VERSIONS-v1.1.16.md`） |
| **v1.1.15 / 127** | phase-90 | 2026-10-08 | **设计稿组件级对齐第二期**：按 `renders/` 逐视口走查（以 bento 10/10 为基准）——引擎页/会话右栏签名 KPI 条（含副行）、四栏指标胶囊、工具卡 `执行成功 · 0.0s ✓` 与 MCP `入参:` 行、会话栏「＋ 新建」；修 2 处真机缺陷（无界高度 stretch 致整页空白、手机旧资产致 MCP 页卡死）（交付记录 `pipocket/releases/VERSIONS-v1.1.15.md`） |
| **v1.1.13 / 125** | phase-89 | 2026-10-08 | **设计稿组件级对齐第一期**：顶栏两行（团队/路径/指标顺序）、工具卡（`[MCP]` 可读名 + `1.7s ✓` + 结果摘要）、引擎栏 MCP 活跃节点、MCP 三页（hub/drawer/oauth）、手机设置两级树、**22 套主题签名组件层**（交付记录 `pipocket/releases/VERSIONS-v1.1.13.md`） |
| **v1.1.12 / 124** | phase-88 | 2026-10-08 | **ISSUE-079 引擎换代 1.0.4（assetVersion 6→7）+ ISSUE-080 MCP 管理 UI 首版**；pipoc 72,139,034 B sha256 `5923C317…C404D` / pipog 72,127,158 B `56692BF2…95909`（交付记录 `pipocket/releases/VERSIONS-v1.1.12.md`） |
| v1.1.11 / 123 | phase-87 | 2026-10-08 | **UI-Design-Gemini 22 套主题运行时可切换 + 11 族 OFL 字体 + 页面结构改版**（交付记录 `pipocket/releases/VERSIONS-v1.1.11.md`） |
| v1.1.10 / 122 | phase-86 | 2026-09-29 | 六项拍板：ISSUE-069 横屏 IME 遮 rail / ISSUE-075 会话切换反馈 / ISSUE-073 D-C 资产过期条 / ISSUE-061 诊断面 / **O8 内置 npm（assetVersion 5→6）** |
| v1.1.9 / 121 | phase-86 | 2026-09-29 | ⚠️ **同 phase 中间产物，从未交付**（只装测试机；产物已删除并升版） |
| v1.1.8 / 120 | phase-85 | 2026-09-29 | **F3 落地（ISSUE-072，已修 + 真机 PASS）** + 手机侧接管起步 + 设备清理 |
| v1.1.7 / 119 | phase-84 | 2026-09-28 | F1/F2 修复（ISSUE-070/071）+ 四栏 + 版本位；**消除「两个 118」** |
| v1.1.6 / 118 | phase-83/84 | 2026-09-28 | ⚠️ **曾存在多套不同产物同号**（平板 F1/F2 修复包 vs 手机侧版本位包） |
| v1.1.5 / 117 | phase-81 | 2026-09-28 | ISSUE-067 旋转丢引擎页回执修复；手机 360dp 复验 |
| v1.1.4 / 116 | phase-80 | 2026-09-28 | A4 计数刷新 / O10 装包回显 / O2·D5 bash 可用 node |
| v1.1.3 / 115 | phase-79 | 2026-09-27 | ISSUE-056 尾项补验 + **修掉 v2 上屏回归** |
| v1.1.2 / 114 | phase-77/78 | 2026-09-27 | 四栏宽屏真机验收 + 平板专有缺陷修复（ISSUE-064） |
| v1.1.1 / 113 | phase-76 | 2026-09-27 | 手机端顶栏重排 + 全页体检 + E2E 三项（ISSUE-063） |
| v1.1.0 / 112 | phase-72~74 | 2026-09-26 | **v2 UI 重构：双风格双 App**（PiPoC/PiPoG，包名切换） |
| v1.0.6 / 106 | phase-67/68 | 2026-09-25 | compact `success` 判定修复 + `httpIdleTimeoutMs` 接入设置页 |
| v1.0.5 / 105 | phase-65/66 | 2026-09-25 | 引擎卡文案接真值 + compact 回执真数字 |
| v1.0.4 / 104 | phase-64 | 2026-09-25 | O4 在线回归：steer / followUp / compact / fork 全通 |
| v1.0.3 / 103 | phase-63 | 2026-09-25 | 新增 `BridgePermissionActivity`（ColorOS 拒绝 shell grant） |
| v1.0.2 / 102 | phase-62 | 2026-09-25 | ISSUE-058 三件尾巴全落代码 |
| v1.0.1 / 101 | phase-61 | 2026-09-24 | 渲染层二期 + 四件；**assetVersion 4→5** |
| v1.0.0 | phase-12 | 2026-09-20 | 首个签名 release APK（RSA 4096 / 30 年 / CN=PiPocket） |

产物体积（**当前交付 = v1.4.4 / 253，单包**）：`pipocket-v1.4.4-arm64-release.apk` **77,876,582 B**
（sha256 `60C6F7C41998F9A18E3FB3F85EC93304F98D118F1DBEC6EF5A6B35C2037ECA2C`，见
`pipocket/releases/VERSIONS-v1.4.4.md`）；本版 AAB **未打**；
当前交付 = v1.4.4 / 253（**平板已装**；手机仍 v1.4.3 / 252，平板 2026-10-29 00:09:58 覆盖装）；
上一交付 v1.4.3 / 252 = 77,847,794 B / `0AFC0FB51BCDF32BDEC2E563BF050617FD3962FA1CDF98035A7C5A6A29D6DA97`
（AAB 88,411,790 B / `9E49E56F477844C0AC7379113CE7D269BA1BA7DDF5D721726A366AF74523164D`）；
更早交付 v1.4.2 / 251 = 77,846,722 B / `50086EAA9A79CCCAC7BA845676965646D397D1EF65829889D051276A617AA306`（双端曾装）；
历史各版见 `pipocket/releases/VERSIONS-v*.md` 与 `acceptance.md:84-99`
> 已更正（2026-10-28）：原「v1.4.3 / 252 / 77,847,794 B」→ 现「**v1.4.4 / 253 / 77,876,582 B**」（依据 `pipocket/releases/VERSIONS-v1.4.4.md` §1；sha256 与 `releases/` 实算一致）。
> 已更正（2026-10-11）：原「当前版 = v1.2.24 / 72,327,050 B」→ 现「**v1.3.0 / 240 / 75,213,914 B**」（依据 `pipocket/releases/VERSIONS-v1.3.0.md` §1；历史时点）。
> 已更正（2026-10-20 二次）：原「当前版 = v1.3.8 / 248 / 75,224,930 B」→ 现「**正式候选 v1.4.1 / 250 / 77,854,290 B**」（依据 `pipocket/releases/VERSIONS-v1.4.1.md` §1；sha256 与 `releases/` 实算一致）。
> 已更正（2026-10-20）：原「当前版 = v1.3.0 / 240 / 75,213,914 B」→「**v1.3.8 / 248 / 75,224,930 B**」（依据 `pipocket/releases/VERSIONS-v1.3.8.md` §1；sha256 与 `releases/` 实算一致）。
（v1.2.23 为 72,327,038 B；v1.2.22 为 72,327,006 B；v1.2.21 为 72,326,794 B；v1.2.20 为 72,327,070 B；v1.2.19 为 72,296,306 B；v1.2.18 为 72,294,422 B；v1.2.17 为 72,294,074 B；v1.2.16 为 72,294,158 B；v1.2.15 为 72,289,214 B；v1.2.14 为 72,292,558 B；v1.2.13 为 72,292,154 B；v1.2.12 为 72,292,054 B；v1.2.11 为 72,281,410 B；v1.2.10 为 72,281,154 B；v1.2.9 为 72,280,750 B；v1.2.8 为 72,280,418 B；v1.2.7 为 72,280,498 B；v1.2.6 为 72,280,350 B；v1.2.5 为 72,280,826 B；v1.2.4 为 72,248,402 B；v1.2.2 为 72,237,550 B；v1.2.1 为 72,229,526 B；v1.2.0 单包曾为 72,216,786 B）。
## 时间线（倒序）

### 2026-10-10（六十五期）— **A13 抽样第二布局（`tablet_wide_engine` × 22 套）+ 主题切换流程规则**（零成本；**无代码改动 ⇒ 无版本变更**，交付仍 **v1.2.24 / 213**）

1. **覆盖度（FACT）**：两批合计 **44 项**（`tablet_wide_4pane` × 22 + `tablet_wide_engine` × 22）⇒ 平板可比子集 **67%（44/66）**、
   三期总量 210 的 **≈21%**；**第三张 `tablet_portrait` 未抽样**（竖屏下选择器/设置页坐标需重新标定）⇒ 如实登记，不冒称已做。
2. **引擎布局主色覆盖率（FACT）**：中位 **100%**；<90% 八套 —— **skeuomorphic 47%（缺 `#482810` 39%）**、bento 74%、glass 78%、
   vaporwave 82%、neubrutalism 83%、flat 85%、memphis 87%、dimensional 88%。
3. **跨布局稳定候选（INFERENCE，非结论）**：两布局均 <90% 者 = skeuomorphic / bento / neubrutalism / flat / dimensional /
   memphis / vaporwave；缺失主色集中在**大面积强调色（9%–39%）**⇒ 疑「稿有大色块、实现只用小面积」⇒ 须按结构锚点逐元素复核（Δ≤10）。
4. **流程缺陷（是我的自动化，不是产品）**：亮度分段在当前主题不支持该变体时 **`clickable="false"`**（实测当前=20 号暗-only 时「浅色」不可点），
   原脚本只判「节点找到就点」⇒ 静默无效：22 pipog 首轮 **66%（伪值）**、21 pipoc 引擎布局 **8%（伪值）**，修正后均 **100%**。
   ⇒ 升格为规则 **[AGENTS.md](AGENTS.md) §5.3 ⑤**（读 `clickable`/`selected` + 先选亮度再点卡片 + 已知画布像素自证）与 [LESSONS.md](LESSONS.md) L51。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §19（`pa24.txt`/`pa25.txt`/`pa26.txt`）。

### 2026-10-10（六十四期）— **A13 第三期分层抽样第一批（`tablet_wide_4pane` × 22 套）+ B19 双变体实测**（零成本；**无代码改动 ⇒ 无版本变更**）

1. **口径与覆盖（FACT）**：每套 10 张稿（7 手机 + 3 平板）⇒ 手机端未接不可比；平板可比 **66 项**；本轮 **22 项**（平板可比 33%、总量 ≈10.5%）。
2. **指标改用布局无关的「主色覆盖率」**：稿前 8 主色（各 ≥1%）能在真机直方图找到 Δ≤10 匹配的占比加权 ⇒ 中位 **96%**；
   100%：glass / brutalism / pipog；<90% 六套（skeuomorphic 74% 最差）。
   **作废说明**：首轮用固定采样点逐点比对不成立（真机与稿的列宽比例 26.5% vs 22.3%、场景内容也不同 ⇒ 如 pipog Δmed=376 是伪值）。
3. **B19 双变体实测（FACT，为 P3 选项 A 提供判据①）**：**22 亮**（pipog+浅色）画布 `(250,250,250)`/非白 0.280；
   **21 暗**（pipoc+深色）`(33,31,28)`/非白 0.999 ⇒ 两个「无稿变体」**都不白屏**；判据②③（对比度/白底白字）需专门采样（未做）。
4. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §18。

### 2026-10-10（六十三期）— **A7 语义审计 + B19/C6/A8 取证 + 待拍板口径清单（P1–P6）+ 更正一条项目规则**（零成本；**无代码改动 ⇒ 无版本变更**）

1. **规则更正（FACT）**：composer 节点 = `android.widget.EditText` + **`hint="输入消息，或继续输入命令名…"`**、`clickable`/`focusable` 为 true、
   `text`/`content-desc` 为空 ⇒ 它**在** uiautomator 语义树里；历史误述「不在语义树里」（只匹配 text/content-desc 所致）已更正
   —— [AGENTS.md](AGENTS.md) §5.3 ④ 改写、[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T16 加「已更正」。
2. **A7 审计（FACT）**：4 页共 **73 个可点节点 / 7 个无标签（9.6%）** —— 会话搜索框 1；聊天页 3（composer、`+` 附件键、标题区）；设置页 3（`Switch`）。
3. **C6 量化（FACT）**：npm.tgz 解压 13,208,036 B（`docs` 1,992,304 + `man` 747,418 = 20.8%）；删后重打 **3,389,735 → 2,823,929 B（−565,806 B / −16.69%）**。
4. **B19（FACT）**：`pipoc`/`pipog` 均 `brightnessVariants: true`；稿侧画布 pipog=**(33,33,33)**（暗稿）、pipoc=(250,249,245)（亮稿）；
   22 套 × 约 10 张、官方两套只覆盖**各自默认亮度** ⇒ 「22 亮 / 21 暗」无稿。
5. **A8（FACT，判定不可行）**：`lib/dir_picker.dart:3-11` 明示**有意不用 SAF**（工作区须为真实路径、引擎是子进程做裸 FS I/O，SAF 的内容 URI + 一次性授权**对 `open()` 无效**）
   ⇒ 「SAF 单目录授权」在**现行架构下不可行**（除非改成"拷贝进私有目录"的语义）。
6. **待拍板清单 P1–P6** 已写入 [TODO.md](TODO.md)：18 aurora glow、04/15 徽标专色、B19 亮度变体、C6 npm 瘦身、A7 TalkBack、A8 SAF（后者只需拍板"标注为不可行"），每项带证据与验收判据。
7. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §17。

### 2026-10-10（六十二期）— **B5/B6/B14 设备级取证**（debug+release 签名试验包）→ 连带修掉 **ISSUE-096**（v1.2.23 / 212）与 **ISSUE-097**（v1.2.24 / 213）

**用户指令**：「先把平板继续做完」⇒ 接手 B5/B6/B14。

1. **使能件（方法学，已回写 [LESSONS.md](LESSONS.md) L50）**：造一个 **debug 但用 release 密钥签名**的试验包
   （**只在镜像**里把 `android/app/build.gradle.kts` 的 `buildTypes.debug.signingConfig` 指向 release）
   ⇒ 可 `adb install -r` **覆盖官方包且保数据**、同时可 `run-as` 读私有目录。试验包**不入 `releases/`**（143.9 MB，含调试符号）。
2. **B5（FACT）**：`engine_active` marker 时机 —— 引擎启动写入 ISO 时间戳；**用户点「停止引擎」⇒ marker 被删除**；
   再启动 ⇒ 重写新时间戳；**杀引擎 + `am force-stop` + 重开（未点「启动引擎」）⇒ 引擎 pid 自动出现**（`autoResumeIfNeeded()` 生效）。
3. **B6（FACT）**：`run-as kill -9 <引擎 pid>`（模拟系统杀进程）⇒ +2s 进程消失、**+8s 新 pid**（退避 1s/2s/4s）、
   引擎卡 **`已自愈 1 次`**（基线 0 → 1）、marker 保留 ⇒ 「被系统杀 ⇒ 自动恢复」判据成立。
4. **B14（FACT）**：删 `<support>/npm` + 空 `npm.tgz` 试验包 ⇒ **引擎可启动**（pid 7806），且「删目录 + 重启 App」前后
   `settings.json` **sha256 逐字节相同**（`049ab90f…`）⇒ **本次启动没有注入/改动 `npmCommand`**（两项验收达成）。
   原始形态（**漏打 npm.tgz 的新装机**）为免清空用户数据（会话 + 凭证）未复现，已如实登记。
5. **ISSUE-096（发现并修，v1.2.23 / 212）**：入口缺失时旧实现**直接 return** ⇒ 留下**指向不存在文件**的陈旧 `npmCommand`
   ⇒ pi 的 `npm:` 会 spawn 悬空路径，而不是承诺的 `spawn npm ENOENT`。修法：**只清「本 App 写过的那条」**（末项 `npm-cli.js`）。
   真机：`npmCommand` 由路径变 **None**、`npm-cli.js` 仍缺失、**引擎照常启动**（pid 8829）。
6. **ISSUE-097（发现并修，v1.2.24 / 213）**：`extractNpm()` 只在 `extractPi()`（用户点「安装引擎资产」）里被调，
   而 `start()` 只调 `_injectNpmCommand()` ⇒ 已 marker 命中的机子上，被清掉/丢掉的 `<support>/npm` **永远不会回来**
   （引擎照跑、npm 装包能力静默消失、UI 无提示）。修法：`start()` 在 `_injectNpmCommand()` **之前**补一次**幂等** `extractNpm()`
   （入口存在时只做一次 `existsSync`）。真机：设备 npm 目录缺失状态下装 1.2.24 重开 ⇒ `npm 命令（npmCommand）`
   由「默认」恢复为 `…/libnode.so …/npm/bin/npm-cli.js` ⇒ **目录被自动解压回来 + 注入成功**。
7. **闸门**：`dart analyze` 0 / 逻辑测试 **40/40**（+`npm_degrade_test` 12 条）/ 单包前台构建 `√ Built …(69.0MB)` ×2 /
   两版产物**双读 + zip + 镜像一致**、**v1.2.24 另与设备 `pm path` 拉回的 `base.apk` 三处同哈希** / 装机 **1.2.23 → 1.2.24**。
   交付记录 [VERSIONS-v1.2.23.md](pipocket/releases/VERSIONS-v1.2.23.md)、[VERSIONS-v1.2.24.md](pipocket/releases/VERSIONS-v1.2.24.md)。
8. **数据保全（FACT）**：试验包与官方包均 `install -r` 覆盖，`files/pihome/sessions/` 始终 **5 个文件**（用户会话未丢）。
9. **残余**：B14 原始形态（全新安装 + 漏打 npm.tgz）未复现（需清数据）；自愈解压 3.4 MB tgz 对**冷启动耗时**未实测。

### 2026-10-10（六十一期）— **A9 余项（组头连续化 + 过滤空态/一键出口）** + **B16 诊断面扩到对话级失败**（**v1.2.21 → v1.2.22 / 211**）

**用户指令**：「先把平板继续做完」⇒ 接手 TODO 平板剩余项，本轮先做 A9 余项与 B16（方案 A，TODO 里标为「推荐先议」）。

1. **A9 余项（FACT）**：新增纯函数 **`orderSessionsByWorkspace`**（簇顺序 = 各簇内**最新会话**的先后，簇内保持 mtime 降序）
   ⇒ **组头连续化**：真机用两个异工作区夹具（`dlonly.jsonl` = Download / `defonly.jsonl` = default）造交错 mtime，
   得到 **7 卡 / 2 个组头**（`default` → `Download`），**不再是 `default/Download/default` 三段**；
   空态新增三分支文案（含「**当前工作区下没有匹配「q」的会话。**」）+ **「显示全部工作区」一键关过滤**（真机点它后开关回 `全部工作区` ✓）。
   测试 `session_workspace_filter_test` 增至 **25 条**。
2. **B16 方案 A（FACT）**：`prompt` **只记时刻**（不落「→」行）；入帧落 ① `success:false` 的 `response`、
   ② `message_end` 且判据命中失败、③ pi 的 `error` 事件帧；判据固化为纯函数 **`messageEndFailed(frame)`**
   （读 `frame['message']['stopReason']=='error'` 或 `frame['message']['errorMessage']` 非空 —— 与 `chat_reducer.dart` 的 UI 口径逐字一致）。
3. **首版踩坑（FACT，v1.2.21）**：第一版门控写的是**顶层** `obj['stopReason']` ⇒ 黑洞代理造出的**真失败一条帧都没落**
   （新包里 `[diag]` 全是历史 compact 帧）。修正后 **v1.2.22 真机取证**：诊断包含 **4 条 `message_end` 失败帧**
   （`stopReason:"error"` + `errorMessage:"Connection error."`，`usage` 全 0 ⇒ **零计费**）。
   **日志量评估**：新包总 429 行，`[diag]` 40 行 = **历史 36 + 本轮 4**（一次尝试一行）⇒ **正常对话零新增**；脱敏沿用（`org-***`/`ak-fcqu***`）。
   ⇒ v1.2.21 同日被 v1.2.22 取代（同版号重打会破坏「一版一产物」纪律，故升版号；中间版如实登记在交付记录 §1）。
4. **方法论（本轮新增，已回写 [LESSONS.md](LESSONS.md) L49）**：① **出帧为空先怀疑判据字段位置**（换数据源对照 UI 口径 ⇒ 一层字段之差）；
   ② **IME 覆盖时 uiautomator 坐标点不到 App 控件**（本轮点到键盘，查询被改成 `DLONLYy`）⇒ 安全收键盘 = 先 `dumpsys input_method | grep mInputShown=true`
   确认显示、再发**一次** BACK，并**前后断言 `mCurrentFocus` 仍是目标包**（ESC 在本机无效）；
   ③ `adb shell input text` 的空格在部分布局会被截断（三条失败探针的会话标题只剩 `reply`）⇒ 自动化判据别依赖完整提示词文本。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **39/39**（+`diag_failure_frames_test` 19 条）/ 单包前台构建 `√ Built …(69.0MB)` /
   两版产物**双读 + zip + 镜像一致** / 装机 **1.2.21 → 1.2.22**。交付记录 [VERSIONS-v1.2.22.md](pipocket/releases/VERSIONS-v1.2.22.md)。
6. **设备还原（FACT）**：探针会话全删（DLONLY/DEFONLY + 三条 `reply` 失败探针）；`httpProxy` 回 `默认`；
   诊断帧开关回 **false**（自动压缩/自动重试仍 true）；引擎运行中；自动旋转 `accel=1`；前台 = PiPocket。

### 2026-10-10（六十期）— **补记：`httpIdleTimeoutMs` 真实超时样本（零计费）**（无代码改动）

**背景**：目标 ② 要求补跑真实超时样本；本项**在批次 B 尾项时就已完成**，但当时只在对话里报结论、**证据未落盘**（`_scratch/.../README.md` 当时只写到 §10）。
本轮补齐文档并更正 [VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md) 里「未跑」的旧记载。

1. **方法（FACT，零计费且确定）**：设置 → 网络把 **`httpProxy` 指向黑洞端口 `http://127.0.0.1:9`**（请求出不了设备 ⇒ provider 收不到 ⇒ **不计费**），
   把 **`HTTP 空闲超时`** 调到最小可选值（选项实测 `5 分钟（默认）/ 30 秒 / 1 小时 / 2 小时 / 自定义…` ⇒ 取 **30 秒**）→ 重启引擎 → 发送提示词。
2. **结果（FACT，v1.2.17）**：错误卡 **`⚠ 网络连接失败或超时`** + **`检查网络、代理（httpProxy）与空闲超时（httpIdleTimeoutMs）。`** + **`查看网络设置 →`**；
   会话 `$0.00`（未计费）。
3. **还原**：`httpProxy` 回读 `默认`、超时回 `5 分钟（默认）`、引擎重启 ✓。
4. **批次 B 完整性**：四项（**402 余额不足 / 真中止 / 引擎被停 / 空闲超时**）**全部有真机样本** ⇒ 目标 ② 达成。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §14（`shots/pe1_04_timeout_result.png` + `pe1_*.xml`）。**无代码改动 ⇒ 无版本变更**（交付物仍 v1.2.20 / 209）。



### 2026-10-10（五十九期）— **A9 补齐：会话列表「只看当前工作区」开关（默认关）**（**v1.2.20 / 209**）

**用户指令**：「都做」⇒ 非付费项 A9（会话列表按工作区过滤/分组）**核对与补齐**。

1. **核对（FACT，v1.2.19）**：**分组早已实现** —— `ui/sessions_page.dart:141,245,323` 按 `cwd` 渲染「工作区 · <cwd>」组头，
   当前会话另有左侧强调条 + 主题高亮底；**过滤未实现**（当时登记为「需拍板」）。
2. **实现（外科手术式；默认关 ⇒ 不改变既有行为）**：
   - `lib/session_files.dart` 新增纯函数 **`filterSessionsByWorkspace(sessions, currentCwd, onlyCurrent)`**：
     关 ⇒ **原样返回同一 List 实例**（零拷贝）；开 ⇒ 只留 `cwd` 与当前工作区**逐字相同**者；当前工作区为空/未知 ⇒ **不过滤**（保守，宁可多显示）。
   - `lib/ui/sessions_page.dart` 新增 `_onlyCurrentWs`（**默认 false**，SharedPreferences key `sessionsOnlyCurrentWorkspace` 持久化）；
     `_reload()` 在搜索之后按 `WorkspaceManager.instance.currentPath()` 过滤（与 AGENTS §5.1 的单一工作区链路同源）；
     搜索行右侧新增开关：关时 **`全部工作区`**、开时 **`当前工作区 N/M`**（N=过滤后条数 / M=过滤前总数）。
   - `test/logic/session_workspace_filter_test.dart` **新增 14 条**（9 纯函数断言 + 5 条接线契约）⇒ 逻辑测试 **38/38**。
3. **真机验证（FACT，v1.2.20）**：默认 `全部工作区` **7 条** / 3 组头 → 打开 **`当前工作区 6/7`、6 条、1 组头**（异工作区那条被剔除）→
   关回 **7 条** → **开 → 重启 App 仍为开**（持久化生效）→ 复原默认关；探针会话与我在 Download 误产生的空会话**均已删除**（剩 5 条全是用户会话），
   工作区确认 `…/pi agent/default`，自动旋转恢复。
4. **残余（如实，不计 PASS）**：① **组头可能不连续**（列表按 `mtime` 排序、分组只看**相邻**是否同 cwd ⇒ 7 条会话出现 3 个组头 default/Download/default；
   与本次改动无关，若要「同工作区聚在一起」需改成按 cwd 排序再按 mtime，属新取舍 ⇒ 待拍板）；② 搜索与过滤是**与**关系（同时开可能空列表，未与用户确认）；
   ③ 「当前工作区未知 ⇒ 不过滤」只由纯函数测试覆盖（设备上未构造该场景）。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **38/38** / 单包前台构建 `√ Built …(69.0MB)` EXIT=0 / 产物**双读 + zip + 镜像一致** / 装机 **1.2.20**。
   交付记录 [VERSIONS-v1.2.20.md](pipocket/releases/VERSIONS-v1.2.20.md)。

### 2026-10-10（五十八期）— **steer / followUp 真机抽样**（≈$0.004；无代码改动 ⇒ 无版本变更，**当时交付 v1.2.19 / 208**）

**用户指令**：「都做」⇒ 目标 ① 的顺带项（steer / followUp 抽样）。

1. **当前模式（FACT）**：设置 → 消息队列：`steeringMode = one-at-a-time`、`followUpMode = one-at-a-time`、
   `流式中发送（记忆）= 每次询问`（首次选择后记住）。
2. **弹层文案（FACT）**：流式中发第二条消息 ⇒「**当前正在生成回复**」+「选择这条消息如何进入对话。该选择会被记住…」+
   **同轮换口 steer（推荐）**「立即打断当前生成，把新指令并入本轮，模型以新方向继续回答。」+
   **排队下一轮 followUp**「本轮回答完整结束后再执行，多用于补充需求不打断输出。」+ `取消` / `确认发送`。
   （踩坑：选完选项**还必须点「确认发送」**，否则弹层不关、什么都没发——本轮第一次抽样即为此卡住。）
3. **steer 流程（PASS，真实调用）**：长输出流式中发 `reply with exactly STEEROK` → 选 steer → `确认发送`
   ⇒ transcript 出现 `reply with exactly STEEROK` 与 **`STEEROK`**（模型按新方向继续），统计条 `2 轮 · 2 步 · 53 tok/s · 11.4k tok · 缓存 98.8%`。
4. **followUp 流程（PASS，真实调用）**：同样流程选 `排队下一轮 followUp` → `确认发送` ⇒ **4 秒后（长文仍在生成）未出现 FOLLOWOK**（正确排队）→
   40 秒后（本轮结束）执行 ⇒ transcript 出现 `reply with exactly FOLLOWOK` 与 **`FOLLOWOK`**；统计条 `2 轮 · 2 步 · 9.2k tok · 缓存 99.7%`。
5. **花费**：本轮 4 次真实调用（2 次长输出 + 2 次极小）⇒ **≈$0.004**（保守上界 $0.01）；累计 **≈$0.04 / 上限 $0.10**。
6. **设备还原（FACT）**：两个探针会话已删除，**剩 5 个全是用户自己的会话**；`/sdcard` 无夹具；引擎运行中。
7. **不可达项（FACT，登记）**：**手机侧装机复测（OPPO PMA110 / `3B1647011PA00000`）本次无法做**——
   `adb devices` 仅挂平板 `02888C1205441540`，手机未连接 ⇒ 待设备接入后执行（零成本）。

### 2026-10-10（五十七期）— **批次 D 收尾：MCP HTTP 真实端点 + 克隆/分叉结果**（零成本；**无代码改动 ⇒ 无版本变更**，**当时**交付 v1.2.19 / 208）

**用户指令**：「都做」⇒ 批次 D 剩余项（MCP HTTP 真实端点、克隆/分叉逐项跑到底）。

> 注：本条写于 v1.2.19 / 208 时期，「当前交付」指**当时**；现行交付见文首版本总表（v1.2.20 / 209）。

1. **MCP Streamable-HTTP 真实端点（PASS，FACT）**：本机起零依赖 MCP 探针服务器（`initialize`/`initialized`/`tools/list`/`tools/call`，工具 `echo_probe`）
   + `adb reverse tcp:8899` ⇒ App 内**真加**一个 HTTP 服务器（设置 → MCP 卡片 → `MCP 服务器管理` → `添加 Server` → `添加 HTTP Server` →
   标识 `probe-http` / URL `http://127.0.0.1:8899/mcp` / 暴露 `direct` → `保存并重启引擎生效`）：
   - 列表显示 **`已连接 … 运行态工具 ×1`**；**服务器侧日志**出现设备侧真实握手
     `initialize(protocolVersion 2025-11-25, capabilities.roots)` → `notifications/initialized` → `tools/list` ⇒ **引擎真连上了**；
   - 暴露策略面板（服务器级 `direct` + **工具级覆盖 `toolExposure` ＋ 添加**）可读；
   - `诊断信息（项目级 · CLI 原文）`显示 `未找到 .pi/mcp.json` ⇒ **项目级只读未动**（符合 D23 纪律）；
   - **删除还原**：确认框「删除 MCP 服务器「probe-http」？从 mcp.json 中移除该服务器…」→ 删后回到 `未配置 MCP 服务器`；
     `adb reverse` 撤除、探针服务器停止、引擎重启（`工具 ×10`、`MCP 生态 0 次`）。
   - 口径提醒（FACT）：引擎页 `工具 ×N` 只数**内置工具开关**，不含 MCP 工具 ⇒ MCP 是否加载要看管理页 `已连接/运行态工具 ×1` + 握手日志。
2. **克隆 / 分叉逐项跑到底（PASS，FACT）**：用**零成本** `/import` 夹具建探针会话：
   - **克隆**：会话数 **6 → 7**、同名卡 2 ⇒ 真另存为新会话；
   - **分叉**（多消息夹具，面板列出 `Part 1…7` 分叉点，选 `Part 3`）：会话数 **6 → 7**，列表出现**两张同源卡** ⇒ 真另存为新会话。
   - 更正前两轮的「分叉无结果」：那是**我的选点 bug**（取到角落 `v1.2.19` 版本标签 / 会话只有 1 个用户消息=在叶子上分叉），**非应用缺陷**。
3. **方法学（沿用 [LESSONS.md](LESSONS.md) L48）**：MCP 表单两个字段**各聚焦后必须重新 dump**——首次把两段文本都打进「服务器标识」
   （软键盘顶偏弹层），改用**几何定位**（弹层内宽度>1000 的可点框按 y 排序）才正确；提交按钮在键盘弹出后同样换位。
4. **闸门**：本轮**无代码改动** ⇒ `dart analyze`/逻辑测试/构建/装机**不适用**；交付物**当时**为 **v1.2.19 / 208**（`A2788CD5…4DC9`，三处哈希一致，已于 phase-137 复核）；**现行交付 = v1.2.20 / 209**。
5. **设备还原（FACT）**：探针会话全删（A3SMALL/A3FILL 系列 4 个，残留 0），**剩 5 个全是用户自己的会话**；
   `/sdcard` 无夹具；MCP 全局配置经 UI 删除；`adb reverse` 撤除；自动旋转恢复；引擎运行中。
6. **残余（UNKNOWN）**：分叉成功后的聊天页回执 toast 未捕获；MCP **stdio** 类型与 **OAuth 登录**流程未验证（本轮只验 HTTP + direct）。

### 2026-10-10（五十六期）— **批次 D 零成本项**：ISSUE-094（冷启动导出报 Bad state）+ ISSUE-095（重命名不可见）两处真缺陷，各出一版修掉

**背景**：用户「都做」⇒ 批次 D（零成本）逐项做：导出 HTML 回执 / 重命名 / 克隆 / 分叉 / B15 与资源页回归。**逐项真机跑的过程中抓到两个真缺陷**。

1. **导出 HTML（FACT）**：冷启动后直点引擎栏「导出 HTML」⇒ `导出失败：Bad state: 当前没有会话文件`；会话列表也无「当前会话」高亮。
   A/B 判定：先切一次会话再导出 **成功**（`已导出 …/pihome/exports/<id>.html`）⇒ `currentSessionFile` 只有 switch/new 会写 ⇒ 冷启动无人写 ⇒ **ISSUE-094**。
   修复：`syncSessionFile()` + `applyState(data)`（用已有 `get_state` 回执、**非空才写**），聊天页 `_refreshState` 调用（**零额外 RPC**）、引擎页 `refresh` 主动同步；
   **真机（v1.2.18）**：直点导出的错误从 App 侧 `Bad state:` 变为引擎侧 `Nothing to export yet…`（说明请求真的发出），
   冷启动 → 发一条消息 → **不切会话**导出 ⇒ `已导出 …html` ✓。
2. **重命名（FACT）**：重命名对话框**字段回读证明输入生效**（清空→空、输入→`PD-RENAMED3`），但确认后**卡片标题纹丝不动**。
   根因（代码 + engine bundle 对读）：`listSessions()` 与聊天页 `_sessionTitle` **只取首条用户消息**；
   而 pi 的 `set_session_name` → `appendSessionInfo(name)` 真的落盘（`session_info.name`，`getSessionName()` 取最后一条），
   `get_state` **本就回 `sessionName`** —— App 一个字都没用 ⇒ **ISSUE-095**。
   修复：纯函数 `sessionNameFromLines`/`sessionNameFromTail`（最后一条非空、坏行跳过、截断首行丢弃）+ `title` 名字优先
   （头部 60 行扫不到则**只读尾部 16KB**）+ `_sessionName` 顶栏显示 + 改名后立刻回读；
   **真机（v1.2.19）**：旧版改的名 `PD-RENAMED3` 在新版**列表**（`PD-RENAMED3 今天 13:27 · 3 条 · <$0.01`）与**聊天页顶栏**均可见
   ⇒ **反证 rename RPC 一直是成功的**，缺的只是 UI 显示。
3. **批次 D 其余**：B15 诊断开关读写与资源页回归**已在批次 A/B 复核**（诊断包导出成功、开关复读还原）；
   分叉面板可打开且列出正确分叉点（`选择分叉起点` + 首条用户消息）✓，**选点后的结果未证实**；克隆计数未证实；
   重命名对话框的**自动化确认按钮定位**仍不稳（软键盘顶偏布局 ⇒ 每次点击前必须重新 dump，见 LESSONS L48）。
4. **方法学（新增 LESSONS L48）**：① Flutter 对话框里的输入要用**字段回读**证明（清空后 dump、输入后 dump），
   否则「点了没变」无法区分「输入没进去」与「功能不生效」；② 点确认按钮前**必须重新 dump 取坐标**（软键盘弹出会重排布局，旧坐标会点空）。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **36/36 → 37/37**（+`session_file_sync_test` 9 条、+`session_name_test` 14 条）/
   单包前台构建 `√ Built …(68.9MB)` ×2 / 两版产物**双读 + zip + 镜像一致** / 装机 **1.2.18、1.2.19**。
   交付记录：[VERSIONS-v1.2.18.md](pipocket/releases/VERSIONS-v1.2.18.md)、[VERSIONS-v1.2.19.md](pipocket/releases/VERSIONS-v1.2.19.md)。
6. **残余**：批次 D 的 **MCP HTTP 真实端点**未做；非付费项（A9 等）未开始；上面第 3 条的克隆/分叉与对话框定位。

### 2026-10-10（五十五期）— **B4 修复（中止不落兜底）** + **批次 C 端到端（codemode / tool_search）**（**v1.2.17 / 206**）

**用户指令**：B4「现在就修」；其余「都做」（批次 C / 超时样本 / 批次 D / 非付费项）。

1. **B4（FACT，用户拍板）**：`chat_reducer.friendlyError()` 的**分支表没有 abort/取消类** ⇒ 中止落到兜底 `请求失败。`
   （v1.2.16 真机样本：标题 `⚠ 已中止` ✓、正文兜底 ✗）。修复 = 在网络分支之后、兜底之前加 abort/取消分支，
   正文改「**已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。**」；
   `friendly_error_test` **+16 断言**（7 个关键词 + 原始错误保留 + 5 条顺序回归 + 兜底回归）⇒ 逻辑测试 **35/35**。
   **真机（FACT）**：同样流程再中止 ⇒ `⚠ 已中止` + 上述正文 + `原始错误：Request was aborted`，**无 `请求失败。`**。
2. **批次 C（FACT，花费 <$0.01）**：设置 → 内置工具按**行主序**开 `codemode`（第 5 行左）与 `tool_search`（第 5 行右）
   （开关快照 `[T,T,T,T,T,F,F,F,F,F]` → `[T,T,T,T,T,F,F,F,T,T]`，grep/find/ls 仍关）→ **重启引擎**：
   - **codemode 端到端**：工具卡 `codemode` + `执行成功 · 0.0s ✓` + **入参条**
     `{ "code": "return await tools.bash({ command: \"echo CODEOK\", timeout: null });" }` + 输出 **`CODEOK`**；
     统计条 `1 轮 · 2 步 · 5.2k tok` ⇒ **模型发起 → codemode 脚本内真调 bash 工具**（F1「codemode 端到端脚本执行」与 U9「只验了工具入列」的缺口补齐）。
   - **tool_search 端到端**：工具卡 + `执行成功 · 0.0s ✓` + 真实回执
     「No matching tools found. The bash tool is already loaded (available directly as bash), so tool_search has nothing new to return…」。
   - **还原**：两开关回 `F` + 引擎重启 ✓。
3. **方法学（本轮新增，已回写 [LESSONS.md](LESSONS.md) L47）**：**`fresh_app()` 不保证前置成功**——
   本轮脚本在「App 未到前台」时继续按坐标点，**点到了桌面图标并打开了第三方 App（微信）**；
   规则：① 每次 `fresh_app()` 后**必须断言 `mCurrentFocus` 是目标包**，否则视为失败并重试；
   ② 事故后立即 `am force-stop <第三方包>` + 重新拉起目标 App，并检查是否改动过设置（本轮超时设置**未被改动**）。
4. **闸门**：`dart analyze` 0 / 逻辑测试 **35/35** / 单包前台构建 `√ Built …(68.9MB)` EXIT=0 /
   产物**双读一致 + `zipfile.testzip()` + 构建镜像一致** / 装机 **1.2.17**。
5. **残余（未计 PASS）**：`httpIdleTimeoutMs` 真实超时样本（两次定位失败）；steer/followUp 真机抽样；
   中止后已流出正文**无「已中断」标记**（未判定是否要加）；批次 D（MCP HTTP / 导出与会话操作逐项）与非付费项（A9 等）**未开始**。

### 2026-10-10（五十四期）— **ISSUE-093 修复（文本模型附图提示 + 一键切视觉模型）** + **批次 B 真实失败态/中止取证**（**v1.2.16 / 205**）

**用户指令**（接「引擎进程可用付费API测试」）：① ISSUE-093 选 **方案 A**；② 继续跑 **批次 B**（真实失败态与中止映射，≤$0.02）。

1. **ISSUE-093 修复（代码，FACT）**：`attach.dart` 新增纯函数 `modelSupportsImages`（读 pi 模型目录 `input` 含 `image`；
   **缺字段/格式不符 ⇒ 保守判不支持**）、`findModel`、`visionModels`（同 provider 优先）；
   `composePrompt(..., imagesSupported:)` 在不支持时改写文案（不再无条件声称「已作为视觉输入」）；
   `chat_page._pickAndAttach` 对**图片**附件在**体积/类型闸口之后**弹 `piSheet` 三选一：
   **「切换到 <provider/id>（支持图像）」/「仍然添加（模型可能读不到）」/「取消」**，切换走 `set_model` 并回读 `get_state`。
2. **测试（FACT）**：`attach_test` +21 断言（能力判定/查找/候选/文案）；新增 `vision_fallback_test`（20 条接线契约：
   闸口在校验之后、只对图片问、三选项、`set_model`、文案与事实一致、目录未知不打扰）⇒ 逻辑测试 **35/35**。
3. **真机验证（FACT，v1.2.16）**：v4-pro + 附图 ⇒ **弹窗**（标题「当前模型不支持图像输入」+ 正文「模型看不到图」+ 三选项）；
   取消 ⇒ **不添加**；点「切换到 deepseek/deepseek-flash（支持图像）」⇒ **模型键已变且附件保留**；
   随即发送 ⇒ 回复**只存在于图内**的串 **`PA3VISIONOK`**（1 次真实视觉调用 ≈$0.001）。
4. **批次 B（真实付费 ≈$0.003，FACT）**：
   - **402 余额不足**（`moonshotai-cn · kimi-k3` 真实 provider）：错误卡 **`⚠ 402 · 余额不足`** +
     「对应供应商账户余额不足，请充值或更换供应商。」+ 「前往供应商设置 →」；会话 `$0.00`（未计费）
     ⇒ **真实失败被正确归因且可执行**（B2/B3 家族正样本）。
   - **真中止**（长输出流式中点「停止」即 composer 右端圆钮，`ui/chat.dart:981`）：错误卡标题 **`⚠ 已中止`** ✓，
     但**正文是兜底 `请求失败。`**（明细 `原始错误：Request was aborted`）
     ⇒ **B4 判据「正文不落兜底」真机未达成**（abort 已识别，正文缺可执行说明）——登记待拍板（建议「已按你的要求中止；本次回复不完整」一行 + 测试）。
   - **引擎被停**（顺带样本）：聊天页出现 **`引擎未运行 · 点击前往引擎页启动`**；已流出的正文保留显示（**无「已中断」标记**）。
   - **未做**：`httpIdleTimeoutMs` 真实超时样本（批次 B 第三项）。
5. **方法学（本轮新增，已回写 [LESSONS.md](LESSONS.md) L46）**：① 流式期间 `uiautomator dump` 可能**失败/超时**
   ⇒ 停止键要用**标定坐标**点（`composer` 右端圆钮 ≈ `(2300,1940)`@3200×2136），并对 dump 失败做容错；
   ② 「标题对了 ≠ 归因对」——`已中止` 标题下的**正文兜底**只有看截图才发现（dump 文本里两者都在，容易只看关键词就判 PASS）。
6. **闸门**：`dart analyze` 0 / 逻辑测试 **35/35** / 单包前台构建 `√ Built …(68.9MB)` EXIT=0 /
   产物**三处一致**（`releases/` = 构建镜像 = 装机后设备）+ 双读 + zip / 装机 **1.2.16**。
7. **设备还原（FACT）**：5 个探针会话删除（残留 0）、`/sdcard/pa3pic.png` 删除、自动旋转恢复、引擎保持运行。
8. **残余（未计 PASS）**：中止正文兜底（B4）；`httpIdleTimeoutMs` 超时样本；中止后正文「已中断」标记；
   目录取不到（离线/无凭证）时**不提示**的策略。

### 2026-10-10（五十三期）— **批次 A：真实付费 API 真机验证**（A3 compact 收尾 / 真实 E2E / 视觉附件；**无版本变更**，当前交付仍 v1.2.15 / 204）

**用户指令**：「引擎进程可用付费API测试，平板端还差什么工作」⇒ 我给出缺口清单后，用户批准 **批次 A**、**花费上限 $0.10**。

1. **花费（FACT，App 会话卡口径）**：**≈$0.02**（2× 上下文 compact `$0.01`；30.6k compact `<$0.01`；4 次小调用各 `<$0.01`）⇒ 未超上限。
   探针会话与 `/sdcard` 夹具**已清理**，compact 诊断帧开关**已还原 OFF**（逐项复读 `checked`）。
2. **① 真实对话 E2E（PASS）**：新建会话 → 模型 `deepseek · deepseek-flash` → `reply with exactly PA1OK` ⇒ **助手逐字 `PA1OK`**；
   **ISSUE-090 统计条真实值** `1 轮 · 1 步 · 9 tok/s · 1.8k tok · 缓存命中 86.6%`。
3. **② 真实工具调用 E2E（PASS）**：`bash` 工具卡 + **`执行成功 · 0.0s ✓`（v1.2.14 修复后的 accent 实底）** + **入参条**
   `{ "command": "echo PA2TOOLOK", "timeout": 60 }` + 输出 `PA2TOOLOK`；统计条 `2 轮 · 3 步 · 55…` ⇒ `5.5k tok · 缓存 89.3%`。
4. **③ 视觉附件（先失败后成功，失败样本本身是新发现）**：文本模型 `deepseek-v4-pro`（`input:["text"]`）下附图 ⇒
   模型回「**I can't read the image…**」**图未送达**；切 `deepseek-flash`（`input:["text","image"]`）后同一附件 ⇒
   回复**只存在于图内**的串 **`PA3VISIONOK`** ⇒ 视觉贯通。⇒ **新立项 [ISSUE-093](pipocket/issues/ISSUE-093.md)**
   （附图不校验模型能力、气泡谎称「已作为视觉输入」，需拍板 A/B/C/D）。
5. **④ A3 compact（核心判据达成，FACT）**：**30.6k → `elapsedMs=4482`（4.48 s）**、**≈63k（2× 夹具）→ `elapsedMs=4702`（4.70 s）**，
   两者 `success:true`（产出 summary）；请求→`compaction_start` 均 **~10 ms** ⇒ **未复现 stall**，延迟对上下文规模**未表现超线性**。
   同一诊断包内的历史帧（对照，本机本月早轮）：`deepseek-v4-pro` 30.6k **7,206 ms 成功**；429 失败 **807 / 1,007 / 1,039 ms**；
   **`aborted:true` + `elapsedMs=7078`**（客户端中止留痕）；空会话短路 **5 ms（"Nothing to compact"）**。
   **INFERENCE**：v1.2.9 那次「≥11 分钟无回执」**不可复现**（同一夹具在 v1.2.10 用 v4-pro 也是 7.2 s）⇒ 该次异常归因不明；
   **UNKNOWN（残余）**：stall 的原始触发条件仍未定位（缺当时无诊断面的证据）；跨供应商对照目前只有 429 失败样本。
6. **方法学（本轮新增，已回写 [LESSONS.md](LESSONS.md) L45）**：① `adb shell input text` **不支持 CJK**（含中文的提示词会静默发不出，
   本轮因此误判一次「工具轮失败」）；② MIUI 文件选择器按**文件名**在列表里找（可滚动）比用「搜索」稳；
   ③ **关面板不要按 BACK** —— 会**退出 App**（本轮踩中，后续读数全落桌面），面板用点外部/再点触发键关闭。
7. **无代码改动 ⇒ 无版本变更**：当前交付仍 **v1.2.15 / 204**，代码 HEAD `2d1dc6a`（紧随的 `0ba2903` 仅文档）。
   证据包 `_scratch/paid-batch-a-2026-10-10/README.md`（含诊断包原文 `diag_a3_*.txt`）。

### 2026-10-10（五十二期）— **ISSUE-092 修复：切换会话即同步工作区**（**v1.2.15 / 204**）

**用户指令**：「解决现有，问题切换会话应同步工作区」⇒ 拍板 B 选 (a)（切会话即同步工作区），并一并修 A（引擎栏「工作区」卡刷新）。

1. **问题（FACT）**：① **A 显示陈旧**——跨工作区 `/import` 后聊天页头（`_svc.cwdOverride`）立即变，而**同一屏**引擎栏工作区卡
   （`_ws.currentPath()`，`engine_page.dart`）保留启动时旧值，**重启 App 后**才正确；② **B 口径错误**——
   `sessions_page._continue → SessionManager.switchSession` **只发 RPC**、不同步工作区，而 pi 的 `switch_session`
   会采用**目标会话头行的 `cwd`** 重建 runtime ⇒ 页头显示的工作区与引擎实际 cwd 可能不一致（§5.1 不许漂移）。
2. **修复（4 文件）**：`session_files.dart` 新增**纯函数** `workspaceToSync(headerCwd, currentPath)`
   （缺失/全空白/与当前逐字相同 ⇒ `null`，即不动）；`session_manager.switchSession()` 在**成功位校验之后、`sessionChanged++` 之前**
   调用 `_syncWorkspaceForSession(path)`：读目标会话头行 cwd → 写 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride`
   + `_enteredPath`（与 `/import`、`enterWorkspace` **同一口径** ⇒ 单点覆盖会话列表点选 / 克隆分叉前切换 / 重命名流程）；
   `importSessionFile` 回执判据改用**切换前**的工作区（否则新的同步逻辑会让「（已同步）」永远不显示）+ 一次幂等兜底；
   `ui/engine_page.dart` 在 `attach/detach` 订阅/退订 `_sess.sessionChanged`，新增 `refreshWorkspace()`
   （只重取工作区 + 该工作区会话数），`refresh()` 复用它。**设计要点**：判据抽纯函数（可逐值断言）；同步失败不抛（切换本身已成功）；
   不在 `sessions_page` 各自写工作区（避免双写分叉）。
3. **闸门**：`dart analyze` 0 / 逻辑测试 **34/34**（新增 `session_workspace_sync_test`：**9 条纯函数断言 + 23 条接线契约**）/
   单包前台构建 `√ Built …(68.9MB)` EXIT=0 / 产物**三处同哈希**（`releases/` = 构建镜像 = 设备拉回 `base.apk` = `383DBD30…0F84`）+ 双次读取 + zip / 装机 **1.2.15**。
4. **真机 A/B（FACT，零成本；每阶段断言方向 + 归一化尾两段）**：① `/cd` → `pi agent/default` ⇒ 页头/卡片均 `pi agent/default` ✅；
   ② `/cd` → `Download` ⇒ 均 `0/Download` ✅；③ **工作区 = Download 时切到 `pi agent/default` 组的会话 `hi` ⇒ 两处同变 `pi agent/default`** ✅
   （**修复判据**；修复前页头会停在 `Download`、卡片陈旧）；④ 收尾 `/cd` → `pi agent/default` ⇒ 一致 ✅。
   目视证据 `shots/op15_03_switch_to_default.png`（v1.2.15：页头 `hi …/pi agent/default` + 引擎卡同值）。
5. **方法学（本轮新增，已回写 LESSONS L44）**：取值器两次读错节点——**聊天页头是 `…/<尾两段>` 短路径**
   （`SessionManager.shortCwd`）、**引擎卡文本尾部带 ` GUI 与 /cd 共用…` 后缀** ⇒ 判据必须**归一化**（末两段）且正则要覆盖短路径；
   另 `am force-stop` 重启后**方向会按物理姿态重建** ⇒ 每阶段重新 `rotate` + 断言截图尺寸（已进 AGENTS §5.3 ②）。
6. **残余（未计 PASS）**：引擎**进程实际 cwd** 仍无零成本回读手段（本轮判据 = App 侧两处 UI 一致 + pi `switch_session` 采用目标头行 cwd 的既有结论）；
   `renameSession` 跨工作区瞬时双切未取样；手机侧未装机。
7. **设备还原（FACT）**：工作区 `/cd` 回 `pi agent/default`、探针资源页/会话已清理、自动旋转恢复。

### 2026-10-10（五十一期）— **平板端全量交付闭环：三处「实底强调块」按稿整改 + A19 残余收口**（**v1.2.14 / 203**）

**用户指令**：「了解项目进度，完全完成平板端任务直到 UI 和功能全部实现可交付状态，有问题现在就问我」⇒ 三问三答：
范围 = **C 全量交付闭环**（UI 残余 + 功能面复测 + 重打包覆盖 `releases/` + 十文档同步）；**有代码改动才升版出包**；
花费**限定零成本**（假 key + 设备本地 mock）；随后追加两问：三处「实底强调块」**按稿改**、徽标文案**保持「运行中」**。

1. **A19 残余四笔（FACT）**：
   - **18 aurora**：回源复核结案为**极光渐变/辉光表现差异**（rail/canvas 两侧中位都不等于 spec 常量），**不改码**（`ui-plan-18/README.md:63-73`）；
   - **19/20「页头底」**：**19 的 Δ40 定性 = `PiMotif.hazard` 顶部 56dp 警示斜纹带**（`theme_effects.dart:141-146`）在聊天页头透出
     （横带众数 `#CCCCC7` 40% + `#E0E0D6` 34.7%），稿 4pane 未表现 ⇒ **机有/稿无 = chrome 差异**；**20 = 3 框中位 Δ6（≤10 公差内）**；
   - **22 pipog 暗变体**：全元素比对完成（rail/pane/页头/输入/引擎栏页头 **Δ0**），**发现 3 处不符**（见 2）；
   - **平板选择器标定表**：22 卡坐标 + 分段控件 `(873/981/1090, 438–478px)`；**更正旧口径**——分段控件坐标**恒定**，
     先前「滚动导致坐标失效」的真实原因是**选中非官方主题时该控件被禁用**（`theme_picker.dart:93` `onChanged: fixed ? null : …`）。
2. **新发现并修复：三处「实底强调块」+ PiPoG 暗单色胶囊（FACT）**：稿里 **π logo / 模型键 / 状态徽标（引擎栏『运行中』、
   工具卡『执行成功』）** 是**同一套「该套 `accent` 实底 + 对比字」语义**（官方 PiPoG = 白底黑字），而实现分走
   `accent` / `okSoft`（引擎徽标）/ `okSoft`（工具卡徽标）⇒「渲染层语义色压过设计稿」同族（与 ISSUE-087 同源不同层）。
   证据：稿侧 22 套 `*_tablet_wide_4pane.png` 扫描 = **19 套该套 `accent`**（04 `#FFDE59`、15 `#606C38` 为套内专色；22 = 白底），
   工具卡徽标 **4/4 抽检命中**（19 `#0000FF` / 21 `#D97757` / 06 `#1E88E5` / 01 `#1E56D0`）；22 暗稿模型键 `#FFFFFF`（占该框 62%）、
   次级胶囊 `#383838`。修复 = `tokens.dart`（`brandBg/brandFg` 注释扩为三使用点 + 新增 `chipBg`）、
   `engine_page.dart:1148-1161`、`chat.dart:729`、`chat.dart:1136-1162/1244-1262`；契约测试 `tool_error_badge_test` 随规则更新
   （仍要求失败分支在成功之前）。**不变量**：非 pipog 主题 `brandBg==accent`、`brandFg==btnText`、`chipBg==accentSoft`
   ⇒ **其余 20 套取值逐字节不变**。
3. **真机复验（FACT，P3→sRGB 比色）**：19 徽标 `Δ213 → Δ0`；20 `Δ140 → Δ3`；21 `Δ127 → Δ0`；22 徽标 `Δ223 → Δ2`、
   **模型键 `Δ207 → Δ0`**、**胶囊 `Δ25 → Δ0`**；21/19 的模型键·思考键·指标胶囊 **Δ0（无回归）**；20 四项 Δ1/5/7/3；
   21 工具卡「执行成功」徽标改为 accent 实底后 **Δ0（宽 115dp）**。
4. **功能面零成本回归（FACT）**：`/tree` 空会话 `2/1/0/2`；`/import`×2（MCP 工具卡 + 图片 fixture）**跨工作区同步**成功
   （回执「工作区：`/storage/emulated/0/Download`（已同步）」）；工具卡渲染 `⚡ MCP · mcp__mcpmock__echo_text` + **入参条** + 输出；
   **F5 图片渲染目视确认**（`read` → 图片块 + caption `图片 · image/png · 约 1.6 KB（点图放大）` + 输出 `MOCK_F5_TOOL_DONE`，`op13_02_scroll2.png`）；
   失败态 `执行失败 · 0.0s ✗` 不回归；**ISSUE-090 统计条**实时 `1 轮 · 3 步 · — · 4 tok · 缓存命中 0.0%`、
   历史 `4 轮 · 52 步 · 1.6M tok · 95.2%`；会话七项菜单齐全 + 删除会话成功；**MCP hub 页**可达（空态正确，未写用户 `mcp.json`）；
   **B15 诊断开关**读写可用（`false → true → false`，已还原出厂默认关）；资源页三节渲染。
5. **整页走查（FACT）**：横/竖 × 引擎/会话/聊天/设置 + 6 个设置子页 + 资源页 = **24 张非白比全部 > 0**（最小 0.0732），无整页空白。
6. **新立项 ISSUE-092（待拍板）**：**引擎栏「工作区」卡跨工作区操作后不刷新**——`/import` 同步后聊天页头（`_svc.cwdOverride`）
   立即变 `Download`，而**同一屏**引擎卡（`_ws.currentPath()`，`engine_page.dart:161-171`）仍显示 `pi agent/default`，
   **重启 App 后**才显示 `Download` ⇒ 判定为**显示陈旧**（持久层正确）；**同条**涵盖「切换会话（`sessions_page._continue → switchSession`）
   是否应同步工作区」的 **UNKNOWN**（pi `switch_session` 采用目标文件头行 cwd，而 App 侧不同步 ⇒ 页头可能≠引擎实际 cwd）。
7. **闸门**：`dart analyze` 0 / 逻辑测试 **33/33** / 单包前台构建 `√ Built …(68.9MB)` EXIT=0 / 产物**三处同哈希**
   （`releases/` = 构建镜像 = 设备 `pm path` 拉回 `base.apk` = `55278AE7…BA75`）+ 双次读取一致 + `zipfile.testzip()`=None / 装机 **1.2.14**。
8. **花费（F-018 口径，如实登记）**：全轮**零计划内真实调用**；出现 **1 次意外真实调用**——探针把 `%2Ftree`（缺 `/`）当普通提示词发出，
   产生会话 `%2Ftree`（7 条 · `<$0.01`），**会话已删除**。
9. **方法学坑（本轮新增，已回写 LESSONS/TROUBLESHOOTING）**：① **设置页/子页按 BACK 会直接退出 App**（非回聊天）⇒ 自动化一律
   禁 BACK、改 rail 或 `am force-stop` 重启；② 竖屏/横屏坐标不可混用（`am force-stop` 重启会按当前物理方向重建）；
   ③ `pi.sh()` 会加 `shell` 前缀 ⇒ `push` 等 adb 子命令必须直调（本轮首次 fixture 推送静默失败）；
   ④ **composer 不在 uiautomator 语义树里** ⇒ 聚焦必须用标定坐标（横 `(1735,1970)` / 竖 `(1163,3017)`）；
   ⑤ 设置页开关**不能按关键字取最小节点**（容器会吞并整卡文字）⇒ 一度误拨**自动压缩**为 OFF（已还原），正确做法是按 y 列出卡内全部开关逐个核对 `checked`。
10. **设备还原（FACT）**：3 个探针会话删除、`/sdcard/Download/closeout_*.jsonl` 清零、工作区切回 `pi agent/default`、
    主题 = **21 PiPoC 暖白典雅**、自动压缩/自动重试 ON、诊断帧 OFF、自动旋转恢复（`accelerometer_rotation=1`）。
11. **无文档遗留**：十文档同步（本轮）+ ISSUE-092 + progress phase-131 + acceptance §37；证据包 `_scratch/tablet-closeout-2026-10-10/`。

### 2026-10-10（五十期）— **A11 手机侧 22 套主题复核收官**（无版本变更；当前交付仍 v1.2.13 / 202）

**用户指令**：「继续」（手机已重新在线 ⇒ 优先补 A11）。

1. **手机升级（FACT）**：OPPO PMA110 由 **v1.2.6 / 195** 覆盖升级到 **v1.2.13 / 202**（同签名、数据保留；装机 `Success`；
   关于卡实测 `PiPocket v1.2.13 (202) · pi 1.0.4 · node 26.4.0`）⇒ 复核与本轮交付版本对齐。
2. **逐套截图（FACT）**：**01–22 共 22 张**，每套走「dump 现算瓦片坐标 → 点按 → 关闭选择器 → 截图」；
   脚本 `run-themes.ps1` 在找不到瓦片时会打 `FAIL`（本轮 22/22 全 `OK`）。
3. **自动化复核（FACT）**：`review_themes.py` ⇒ 非白比 **16.0%–100%**（**无空白页**）+ **互异主色签名 21 个** ⇒ PASS。
4. **身份核对（FACT）**：选择器瓦片 `content-desc` 自带「编号/名称/明暗/英文名」⇒ **22/22 编号↔名称对上**
   （完整 22 行身份表已入库 `_scratch/a11-phone-themes-2026-10-10/README.md`）；
   其中 **13 套**另有「应用后设置页 `App 主题（当前：X）`」的**直接证据**（a01/a05/a06/a07/a08/a11/a12/a13/a17/a18/a19/a20/a22）。
   暗色主题 09 纯黑 OLED / 14 数据高密 / 17 蒸汽波 / 18 极光弥散 / 20 拟物硬件 —— 非白 100% 且均值色与名称相符；抽检 09 与 17 **目视无溢出错位**。
5. **还原（FACT）**：主题已还原为 **21 = PiPoC 暖白典雅**，并用设置页字段复检 ✓（原中断点「主题停在 02」已解除）。
6. **未做（如实）**：拼图 / 22 宫格总览（平板那轮有）；「令牌 vs 渲染」差异清单（可选深化）；
   9 套的「应用后」设置页字段当轮未同屏 ⇒ 这 9 套的**身份**属**构造性证据**（瓦片 desc 定位 + 脚本自检），严格程度低于平板那轮的逐张目视复核。
7. **无代码改动 ⇒ 无版本变更**；`dart analyze` 0 / 逻辑测试 33-33 维持不变（本批未触 `app/lib`）；**零真实调用花费**。

### 2026-10-10（四十九期）— **A12 残余补验：HTTP MCP 通道 + OAuth 登录**（无版本变更；当前交付仍 v1.2.13 / 202）

**用户指令**：「继续」（继 A6 / A10 之后，把 A12 的两项 `[未验证]` 补掉）。

1. **方法（FACT，零成本且可复用）**：host 侧写一个最小 **Streamable HTTP MCP 服务器**，用 **`adb reverse tcp:8899 tcp:8899`**
   把设备的 `127.0.0.1:8899` 接到 host ⇒ 设备侧得到**真实可用的 HTTP MCP 端点**；全程**不碰用户 MCP 配置**
   （只写临时 agent 目录 `/data/local/tmp/u9probe/agentH/`），模型调用由**假 key + mock provider** 驱动。
2. **HTTP 通道（FACT）**：pi 1.0.4（`clientInfo: {"name":"pi","version":"1.0.4"}`）实际请求序列 ——
   `POST initialize(protocolVersion=2025-11-25, capabilities={roots:{}})` →
   `POST notifications/initialized`（带 `mcp-session-id`）→ **`GET /mcp`（SSE 长连尝试，本探针 405，pi 照常继续 ⇒ 该流非必需）** →
   `POST tools/list` → `POST tools/call`（带 `_meta.progressToken`）→ `DELETE`（会话拆除）；
   会话文件侧 `MCPHTTP:A12PROBE` + `"isError":false` ✓。
3. **配置形状（FACT）**：`pi mcp add <名> --url … --exposure direct` 落盘为 `{"mcpServers":{"<名>":{"url":…,"exposure":"direct"}}}`
   ⇒ **HTTP 服务器无 `type` 字段，靠 `url` 判别**（与 stdio 的 `command`/`args` 互斥）。
4. **hidden 在 HTTP 下同语义（FACT）**：同 URL 只改 `exposure` ⇒ **只 `initialize` + `DELETE`**（无 initialized / tools/list / tools/call），
   会话文件为 `not found` + `"isError":true` ⇒ **与 stdio 的启停结论完全一致**。
5. **OAuth 登录（FACT）**：服务器 `/mcp-auth` 返 `401 + WWW-Authenticate(resource_metadata=…)` 后，pi 依次请求
   `/.well-known/oauth-protected-resource`（RFC 9728）→ `/.well-known/oauth-authorization-server`（RFC 8414）→ `POST /oauth/register`（DCR），
   然后打印**完整授权 URL**（`response_type=code` + `client_id` + `code_challenge(S256)` + loopback `redirect_uri` + `state` + `resource`）；
   随后 `OAuth callback timed out`（探针端无浏览器回调，符合预期）。
   **对 App 的意义**：`mcp login` **会阻塞等待回调超时** —— App 侧对应实现是 `mcp_manager.dart:82`
   `['mcp','login',name,'--timeout','90']`（Dart 侧 120s 上限）+ 注释「App 负责把输出里的 URL 复制给用户兜底」+ `openInBrowser` ⇒ **设计匹配**。
6. **未验证（如实，不计 PASS）**：**App UI「登录」按钮点击链路**未跑 —— 要让 App 的按钮指向本探针必须把服务器写进**用户的** `mcp.json`，
   按纪律**不碰用户配置**，故只做到 engine 级 + 代码级印证；**OAuth 成功态**（拿到 token 后真正调用工具）未验；
   「App 发起 → 引擎执行 MCP 工具」的**实时**链路仍未取真机证据。**无代码改动 ⇒ 无版本变更**；**零真实调用花费**。
7. 设备已还原：mock 进程 kill、`adb reverse` 拆除、`agentH` 与推送脚本删除（既有 `agent*`/`pi` 探针目录按惯例保留）。

### 2026-10-10（四十八期）— **A10 补齐两个空白格**（无版本变更；当前交付仍 v1.2.13 / 202）

**用户指令**：「continue」（继 A6 之后，把 A10 剩下的两格补掉）。

1. **关键更正（FACT）**：日志卡**一直是展开态**（展开状态**跨重启/旋转保留**）—— 上一轮我判「展开失败」是**标记文本识别错**
   （判据写成 `收起日志`，而实际渲染的标记不是这个字符串）。改用**内层卡高度判形态**（424 px = 被视口截断的展开态 /
   280 px = 折叠态 / 950 px = 卡完整可见的展开态）后，两个空白格都拿到有效样本。
2. **展开内层实测 = 950 px = 380 dp**（**到底态**卡完整可见时直接量到）⇒ 「日志卡固定 dp、死区只由视口高度决定」
   这一结论**由推导升为实测**；横屏展开死区的两个口径（可见 21.1% / 内容 47.2%）随之都是直接实测值。
3. **Test A 成立（FACT）**：起点取**到底态卡内 bounds** `[308,134][3083,1084]`、swipe `(1696,656)→(1696,956)`（回顶方向）⇒
   **外层锚点与到底态全同 = 外层零位移** ✓（即：起手点在日志卡内时，页面收不到这次拖动 —— 与竖屏结论同型）。
4. **Test B 第三次复现（FACT）**：卡外起点（`x=250`）回顶方向 ×10 ⇒ 锚点**精确回到顶态**（`已加载扩展与技能=1050`／`引擎日志=1545`）
   ⇒ 「可正常回顶」在**展开态**同样成立。
5. **仍留白的一半（如实）**：Test A 那个位置内层**已无滚动空间**（950 px 内容全可见）⇒ 「内层真的滚了」的同帧证据在横屏未复现
   （竖屏那轮有）。因此横屏**只**证到「外层收不到卡内拖动」这半边。
6. 无代码改动 ⇒ **无版本变更**（当前交付仍 v1.2.13 / 202）。

### 2026-10-10（四十七期）— **A6 立项：ISSUE-091「prompt 级失败不落引擎日志」**（无版本变更；当前交付仍 v1.2.13 / 202）

**用户指令**：「continue」（按我给的优先级：A6 零成本项 → A11（等手机）→ 中止按钮（等拍板））。

1. **A6 完成（FACT）**：把 ISSUE-073 第一部分那条 `[未验证]`（非自检类失败是否同样不落盘）用**本次会话的真实实验**补齐，
   并**正式立项为 ISSUE-091**（含「做什么 / 验收标准 / 被什么阻塞」三要素 + 「实测未达成」标注）：
   - ① **provider 429**（Kimi 账户余额不足、opencode-go 月度上限）在**诊断面关闭**时：完整 400 行引擎日志**零** compact/error 行；
   - ② **同一失败**在**诊断面开启**时：**只**以 Phase-4 诊断帧出现（`[diag ←] compaction_end … errorMessage=…`、`response … error=…`）；
   - ③ **App 侧 RPC 失败**（引擎未运行）本就不该落盘（App 抛异常上屏 toast）。
2. **本次新增的边界（价值所在）**：诊断面 `_diagFrameTypes` **只覆盖 `compact` / `abort`**
   ⇒ **普通对话的 provider 失败（429/401/超时）即使开着诊断面也没有任何落盘路径** ⇒ 用户导出诊断包**拿不到任何提示**。
   这解释了为什么本次会话若不手动开诊断面，那两个 429 **无法从设备侧取证**（我实测走过这条路径）。
3. **候选处置（均未拍板；代码不改是用户 2026-09-29 结论，本项只登记）**：
   A 扩诊断帧类型到对话级失败（推荐先议：`response(success:false)` + `message_end(stopReason=error)`，按「仅失败帧」门控，复用 ISSUE-089 脱敏）；
   B 让引擎日志记 prompt 级失败（与既有口径混流）；C 保持现状但把口径写进用户文档。
4. **登记为待拍板项 TODO B16**；**阻塞 = 需要用户拍板**（代码侧无技术阻塞：`_diagFrameTypes` 就在 `engine_service.dart`）。
5. **未验证（如实）**：工具级失败（`tool_execution_end.isError`）是否落引擎日志**未做日志对照**；
   流式中断（`stopReason=aborted/length`）未取样；扩类型后的日志量增长未评估。
6. **无代码改动 ⇒ 无版本变更**；`dart analyze` 0/逻辑测试 33-33 维持不变（本批未触 `app/lib`）。

### 2026-10-10（四十六期）— **ISSUE-090 收口** + **A10 横屏补测**（v1.2.13 / 202）

**用户指令**：「continue」（承接上一轮我提出的两点收口 + 排队的 A10）。

1. **ISSUE-090 收口（FACT）**：① **手机窄屏也显示统计副串** —— 改为**短副串** `1.6M tok · 95.2%`
   （省掉的是「缓存命中」**标签**，不是数值）；实现 = 新纯逻辑 `LiveStats.stripSecondaryShort`（+1 断言）+ `_statsBar` 按 `compact` 选用。
   ② **「步」的口径写进 UI**：面板行标签改为「**轮次 · 步数（模型推进）**」（口径 = 助手消息数）；
   仍未与 pi TUI **逐字**对齐 —— 其面板标签**不在随包资产里**，无法回源比对（UNKNOWN）。
2. **A10 横屏补测（FACT，无代码改动）**：页面视口 **2014 px**；折叠内层 **280 px（112 dp）** ⇒ **死区 13.9%**（整卡 27.6%）；
   **展开**态内层**可见 424 px**（内容 380 dp = 950 px，被视口下沿截断）⇒ **可见 21.1% / 内容 47.2%**（整卡内容 60.8%）
   ⇒ 再次验证「日志卡固定 dp、死区只由视口高度决定」，且**横屏展开必须两口径并列**。
3. **行为判据（FACT）**：卡外起点（`x=250`）回顶方向反复拖动后，4 个锚点**精确回到顶态**
   （`已加载扩展与技能=1050`／`引擎日志=1545`），**两次独立复现** ⇒ 「可正常回顶」成立（**折叠态**）。
4. **踩坑回写（重要，与 ISSUE-076 方法学①同源）**：横屏**屏高只有 2136**，而横屏坐标空间是 3200×2136；
   第一版探针沿用竖屏的 `y=2400` 终点 ⇒ **越界被当成 home 手势，把 App 滑到桌面** ⇒ 后续 swipe 全打在桌面上，
   「锚点一直不回来」是**假象**（我还据此差点写下错误结论）。**swipe 终点必须 ≤ 屏高**。
5. **未取得有效样本（如实，不计 PASS）**：A10 **展开态**的行为判据（本轮 tap 展开未生效，dump 仍为折叠态）；
   **Test A**（起点在内层卡内 ⇒ 外层零位移）两次起点都落在**卡外** ⇒ 与竖屏那轮「B′ 未构成有效对照」同类。
6. **闸门**：`dart analyze` 0；逻辑测试 **33/33**；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.13/202，数据保留）。**花费：零真实调用**。

### 2026-10-10（四十五期）— **ISSUE-090 底栏会话统计状态条 + 统计面板**（用户需求）（v1.2.12 / 201）

**用户指令**（附三张 pi TUI 截图）：「聊天界面加入图中功能，点开统计数据如图，放在聊天输入框底部，
和『Enter发送 Shift+Enter换行……』那一行」。

1. **需求拆解（FACT）**：① 输入框底部、**与提示行同一行**放状态条；② 状态条内容与截图一致
   （`12 轮 938 步 · 291 tok/s` 与 `372M tok · 缓存命中 99.7%`）；③ 点开显示「会话统计」+「Token 用量」两段面板。
2. **口径回源（FACT）**：截图里的数字**不是 RPC 字段**，而是客户端按消息 `usage` 现算 —— 回源随包资产
   `dist/modes/interactive/components/footer.js`：用量按 assistant/toolResult/`usage`/`compaction` 的 `usage` 累加；
   **缓存命中率 = `cacheRead/(input+cacheRead+cacheWrite)`**。需求截图**自带算术可独立复核**：
   `1,296,748 + 401,350,400 + 688,483 = 403,335,631`（总量）与 `401,350,400 / 402,647,148 = 99.7%`（命中）。
3. **时延类的真实来源（FACT，重要限制）**：pi **不把时长写进会话文件** ⇒ 模型用时 / TTFT / TPS **只能由 App 实时观测**：
   `message_start → 首个 text_delta` = TTFT、`message_start → message_end` = 模型用时、
   `tool_execution_start → tool_execution_end` = 工具用时（**该 start 事件此前被 App 完全忽略**，本批新增处理）。
   ⇒ **历史/导入会话一律显示 `—`**（不猜、不编），面板内附文字说明。
4. **实现（FACT）**：新纯模块 `app/lib/usage_metrics.dart`（`UsageTotals`/`LiveStats`/`LiveStatsAccumulator` + 5 个格式化函数，
   时间由调用方传入 ⇒ 可离线单测；与既有 `session_stats.dart`（扫会话文件得条数/费用）**职责不同故另建**）；
   `chat_reducer` 增 `usage`/`liveStats`（轮/步/工具数**从渲染消息数出**，单一事实源）与计时钩子；
   `PiComposer.statsBar`（与 `hintLine` **同一行**：左状态条、右提示；窄屏只留状态条）；
   `chat_page._statsBar()`/`_openStatsPanel()`。新增 `usage_metrics_test.dart`（**36 断言**）⇒ 逻辑测试 **32 → 33 文件**。
5. **真机验证（FACT）**：历史会话（`hi`，128 条真实用量）状态条 `4 轮 · 52 步 · —` + `1.6M tok · 缓存命中 95.2%`，
   面板 总量 `1,621,621 tok` / 未缓存输入 `75,253` / 缓存读取 `1,489,536` / 输出 `56,832` / 费用 `$0.0499`（**算术自洽**）；
   实时会话（新建 + **1 次真实调用**）`1 轮 · 1 步 · 4 tok/s`，模型用时 `1 秒` / **TTFT `802 毫秒`** / TPS `4 tok/s` / 费用 `$0.0002`（自洽）；
   空会话为 `0 轮 · 0 步 · —` / `0 tok`（负例）；横屏三栏下状态条与提示**确证同一行**（dump bounds）。
6. **闸门**：`dart analyze` 0；逻辑测试 **33/33**；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.12/201，数据保留）。**花费：1 次真实调用 ≈ $0.0002**。
7. **未验证（如实）**：「步」的口径 = 助手消息数（模型推进次数），是否要与 pi TUI 更细的定义对齐未定；
   `tool_execution_start` 的配对率未统计（本次实时样本工具调用为 0，未覆盖）；手机窄屏只显示主串（未单独取手机截图）。
8. **设备还原（FACT）**：测试会话删除、搜索框清空、61 个本批临时文件清理、面板关闭。

### 2026-10-10（四十四期）— **ISSUE-089 诊断包脱敏漏口修复** + **A3 另一半**（跨供应商 + 客户端中止）（v1.2.11 / 200）

**用户指令**：「继续」（承接上轮末尾的 A3 另一半计划；预算上限 $0.1）。

1. **发现（FACT，安全向）**：跨供应商对照时，Kimi 429 与 opencode-go 429 的**原始错误文本**出现在引擎日志与诊断帧里 ——
   含 `org-038d9cf6df854204a9fef58f9e9bd55f`、`<ak-fcqugx8chnc111cfmhd1>`、`wrk_01M2MQTFGAC70S4F1DNB016XFA`。
   而 `EngineLog.redactLine` 旧规则只覆盖 `sk-` 前缀 / `Bearer` / JSON 凭据字段 ⇒ **这三类标识既落引擎日志、也进导出的诊断包**
   （诊断包是「可外发」交付物）⇒ 违反 AGENTS §5.4「宁可误伤不可漏」⇒ 立 **ISSUE-089**。
2. **修复（FACT）**：`redactLine` 扩为五条规则并按序应用 —— JSON 凭据字段 → token 前缀族
   （`sk|ak|pk|rk|api|key|tok|token`，保留「前缀+4 位」）→ 平台标识符
   （`org|wrk|acct|account|team|project|workspace|tenant|user|uid` + 分隔符 + ≥8 位，只留前缀）→ `<id>`⇒`<***>` → `Bearer`。
3. **测试与真机（FACT）**：`compact_diag_frame_test` **+11 断言**（三类**真实样本**被打码且只留前缀、`<裸 id>` 归一、
   **3 条负例**不被误伤：`compaction_start`／`user-agent`／`key-value pairs ok`）⇒ 逻辑测试 **32/32**；
   **真机导出诊断包**（`/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/…`，36,574 字节）：
   三处真实标识 **0 泄露**、打码形态（`ak-fcqu***`／`org-***`／`wrk-***`）齐备。
4. **A3 另一半（FACT）**：同一份 ~30.6k tokens 合成会话（`/import` 导入，零成本）跨供应商手动压缩 ——
   `deepseek·v4-pro` **成功 7,206 ms**；`moonshotai-cn·kimi-k3` **807 ms 失败 429（账户余额不足/已暂停）**；
   `opencode-go·qwen3.8-max` **1,039 ms 失败 429（Go 月度用量上限）**；
   **中止样本**：触发后 2 秒手动停引擎 ⇒ `compaction_end(aborted:true, willRetry:false)` +
   `response(success:false, error="Compaction cancelled", elapsedMs=7078)` + `引擎退出 code=143`
   ⇒ **客户端中止第一次有痕**，历史「3 次 abort 无痕」的解释就是**当时诊断面没开**（v1.2.9 实测 400 行日志零 compact 行）。
5. **两条自我更正（FACT）**：① 诊断帧**确实**落 RPC response 帧且**带 `elapsedMs`**（上一轮说「未落」是没滚到那一行）；
   ② qwen3.8-max 那次**确实发出了请求**（id=r30，1,039 ms 失败）—— 上一轮读的是**滞后日志视图**。
6. **闸门**：`dart analyze` 0；逻辑测试 32/32；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.11/200，数据保留）。
7. **花费（FACT）**：本轮 1 次成功压缩 + 1 次中止 + 2 次被拒 429（**未计费**）⇒ **≈$0.005 以内**，未超 $0.1。
8. **设备还原（FACT）**：诊断帧关回 OFF、**自动压缩保持 ON**、4 个探针会话删除、**107 个临时文件**清理、引擎强制重启；
   诊断包导出物删除；更早会话遗留文件未动。
9. **仍未做（如实）**：App 侧压缩期间**无停止按钮**（历史「用户点停止」路径本版不可达，需另立小项）；跨供应商只覆盖 3 家；
   `AKIA…`/`AIza…` 等无分隔符标识未覆盖。

### 2026-10-10（四十三期）— **B15 compact 诊断开关 UI 化** + **A3 收尾**（拿到逐帧时间差）（v1.2.10 / 199）

**用户指令**：「继续」（承接上一轮末尾的三步计划：B15 → 带诊断面重跑 A3 → 顺带修过时文案；预算上限 $0.1）。

1. **B15（FACT）**：Phase-4 诊断帧的开关是 `engine_args.json` 的**自定义键** `diagCompactFrames`
   （`EngineService._diagFrames = extra['diagCompactFrames'] == true`，`engine_service.dart:268`），
   而 `SettingsManager` 只能写 `args`（CLI 标志）/`namedArgs`/`extensions` ⇒ **App 里没有任何路径能开它**
   （release 版私有目录 adb 也不可写）⇒ A3 一直够不着。本轮做成「设置 → 压缩与重试 → compact 诊断帧（diagCompactFrames）」：
   `setDiagCompactFrames()` 写**顶层键**、关闭时**删键**、不污染 `args`；注明**重启引擎生效**。
2. **测试（FACT）**：新增 `app/test/logic/diag_switch_test.dart`，**13 条跨层契约断言**
   （引擎读键口径 `== true` / setter 写顶层键且关删除 / 不碰 args / UI 初值同源 `_args['diagCompactFrames']` / 回调接线 / 旧文案已移除）
   ⇒ 逻辑测试 **31 → 32 文件**。
3. **A3 收尾（FACT，诊断面第一次真正用上）**：合成会话 JSONL（51 条 ≈ **30.6k tokens**）经 F3 的 `/import` 导入（**零成本**建上下文），
   触发**手动压缩**，引擎日志里的诊断帧：
   `[diag →] type=compact`（02:49:46.384008）→ `[diag ←] compaction_start`（02:49:46.396688，**12.68 ms**）
   → `[diag ←] compaction_end`（02:49:53.590222，**7,206 ms ≈ 7.2 s**，含真实摘要）。
   ⇒ **A3 验收达成**（「请求已发出 → 收到响应帧」端到端时间差）；**本轮未复现 stall**。
4. **对照（FACT）**：无诊断面时（v1.2.9）App 侧**完全无痕** —— 完整引擎日志（400 行）零 compact 行、logcat 也无
   ⇒ 直接解释 ISSUE-061 phase-84 的「3 次 abort 无痕」；上一轮「≥11 分钟无回执」因无帧**不能**作为 stall 证据。
5. **顺带更正过时文案（FACT）**：设置 → 图片 里「图片/文件附件输入…属 ISSUE-010 余项，批次3后排期」**早已不成立**
   （B12 真机已证可用）⇒ 改为如实说明（「＋」已可附图/文件；模型侧收图上限 2000×2000 / ≤4.5 MB，pi 自动缩放并追加 `[Image: …]` 注记）。
6. **闸门**：`dart analyze` 0；逻辑测试 **32/32**；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.10/199，数据保留）。
7. **花费（FACT）**：本批真实调用 **2 次**（A3 轮 1 次 + 本轮 1 次，均 ~30.6k 输入 token 的手动压缩）；
   按项目同场景自测估算 **合计 ≈$0.004**，**远低于 $0.1 上限**。
8. **设备还原（FACT）**：诊断开关关回 OFF、**中途误点的「自动压缩」已复原 ON**、强制重启使配置生效、
   探针会话与 25 个临时文件删除（用户会话逐条仍在）。
9. **未验证/未做（如实）**：跨供应商对照与客户端中止（abort）样本仍未做；诊断帧**未落 RPC response 帧** ⇒ 本次无 `elapsedMs=`（只能按时间戳相减）；
   大会话**首次**导入后聊天页停在「正在导入」不刷新的根因仍未定位。

### 2026-10-10（四十二期）— **A3 compact 大会话实测**（无版本变更；当前交付仍 v1.2.9 / 198）

**用户指令**：「继续」（承接上一轮末尾给出的 A3 报价：3–5 轮 ≈ $0.02–0.1，上限 $0.1 超出即停）。

1. **FACT（方法，可复用）**：合成会话 JSONL（`{"type":"session",…,"cwd"}` + 25 组 user/assistant 填充，122,407 B / 51 条 ≈ **30.6k tokens**）
   经 F3 的 `/import` 导入 ⇒ **零成本**建 `>20k` 上下文；另用小夹具（487 B）对照，**即时导入成功** ⇒ 夹具格式有效。
2. **FACT（本次现象）**：聊天页「更多 → 立即压缩上下文 → 压缩」后 **≥11 分钟无回执、无错误**；
   头部统计格恒为 `—`；**完整引擎日志（展开 400 行）里没有任何 compact / 请求-响应行**；logcat 亦无相关行。
   代码既有记载（FACT）：App 的压缩 RPC 超时 = **10 分钟**，且注释写明「~30k 会话一次 compact **要数分钟**」+
   历史先例「180s 超时后 pi 实际已成功**并计费**，App 只报超时」。
3. **INFERENCE**：10 分钟超时很可能已触发；但**超时 ≠ provider 未完成/未计费** ⇒ **UNKNOWN**：本次是否真的完成并计费、
   是 stall 还是正常慢压缩，均**未判定**。
4. **前置缺口（FACT，卡住 A3）**：逐帧时间差只能来自 Phase-4 诊断帧（`engine_args.json` 的**自定义键** `diagCompactFrames`），
   而 `SettingsManager` **没有写该键的 UI 路径**（只能写 `args`/`namedArgs`/`extensions`），release 版私有目录 adb 不可写
   ⇒ **A3 在现装版本上够不着** ⇒ 已登记 **TODO B15**（把它做成「设置 → 压缩与重试」开关）。
5. **花费（FACT）**：本轮**真实调用 1 次**（compact，~30.6k 输入 token）；按项目同场景自测（30k compact = `$0.0287→$0.0307`）
   估算 **≈$0.002**，**未超 $0.1 上限**。**无代码改动 ⇒ 无版本变更**。
6. **附带澄清与存疑**：① **不开启诊断面时 compact 在 App 侧完全无痕**（连 400 行引擎日志都没有）——
   这直接解释了 ISSUE-061「3 次 abort 无痕」；② 一度以为「大会话在会话列表里看不到」，实为**列表里有**，其行标题是整段首消息
   （2,290 字符）⇒ 我的抓取正则限长才漏看（**已澄清**）；③ **仍存疑（UNKNOWN）**：大会话**首次**导入后聊天页停在「正在导入」
   >5 分钟未刷新，`force-stop` 后重试即成功（且列表出现**两份**同名会话 ⇒ 首次也已落盘）⇒ **INFERENCE**「导入完成但页面未刷新」，根因未判定。
7. **设备还原（FACT）**：两个探针会话（大/小）已删、`/sdcard` 与 `Download` 下本轮 105 个临时文件已删、
   导入的合成会话文件已删；用户会话 6 条完整；更早会话遗留的 12 个文件未动。

### 2026-10-10（四十一期）— **ISSUE-088 带附图消息重复气泡** + **B12 图片附件真机** + **F5 图像生成能力判定**（v1.2.9 / 198）

**用户指令**：「可以花钱，继续」（授权付费轮）。本轮**真实调用 2 次**（各 <$0.01，UI 显示 `$0.00`），其余零成本。

1. **先决侦察（零成本，FACT）**：临时 agent 目录 + 三家**假 key**，跑 pi RPC `get_available_models` ⇒ **35 个模型**的能力矩阵：
   - **`type` 全部是 `chat`** —— **没有任何 `image` / `classifier`** ⇒ pi 的 codemode `models.generateImages()` / `models.classify()`
     **无可用模型** ⇒ **F5 的「图像生成 / 分类器端到端」受「能力/凭证」阻塞，不是预算**（要做得先加 OpenAI/Google 一类凭证）；
   - **支持图像输入**的模型清单（`input:["text","image"]`）与 **`inputLimits.images.resize`**
     （max 2000×2000 / **4.5 MB** / jpegQuality 80）一并拿到 —— 后者被真机注记 `1335×2000` 佐证。
2. **B12 图片附件真机（FACT，PASS）**：设置页那句「图片/文件附件输入…批次3后排期」**已过时** —— 入口早已可用
   （`chat_page.dart` `_pickAndAttach` → `+` 按钮）。真机：`+` → MIUI 文件选择器 → 附件芯片 → 发送 →
   **视觉模型 `deepseek · deepseek-flash` 回复图内文字**（两轮分别为 `MCP mcpmock · echo_text`、`0:54 10月10日 周六`，
   **均只存在于附图内部**）⇒ `prompt.images` 输入链路端到端贯通；用户消息里的图片同时被渲染成缩略图 + caption（F5 输入侧渲染）。
3. **ISSUE-088（真机发现 + 修复）**：同一条带图消息出现**两条气泡**。根因 = 用户回显去重是**精确文本比对**，
   而带附件时 pi 会在文本后追加图片归一化注记 `[Image: original 2136x3200, displayed at 1335x2000. Multiply coordinates by 1.60 …]`
   ⇒ 本地文本与引擎回显不再逐字相等 ⇒ 引擎那条被当**新用户消息**吸收。
   修复 = `ChatReducer._matchPendingEcho()`：精确优先；不中时**仅当**「以本地文本开头，且追加段以 `[Image: …]` 开头」才认作同一条
   （不做宽松前缀匹配，避免误吞「先发 hi、紧接着真发 hi there」）+ **7 条**断言（含 2 条负例）⇒ 逻辑测试 **31/31**。
   **A/B（FACT）**：v1.2.8 **两条气泡** ⇒ v1.2.9 **一条气泡**。
4. **闸门**：`dart analyze` 0；逻辑测试 31/31；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.9/198，数据保留）。
5. **未做（如实）**：**A3（compact 大会话 stall）未做** —— 需 >20k tokens 会话；**价格预估 $0.02–0.1**（3–5 轮，含一次故意中止），
   前置是启用 Phase-4 诊断面（默认关）。
6. **未验证（UNKNOWN）**：v1.2.9 那轮助手回复正文的**字号/颜色明显小于正文**（疑似思考块误判或主题正文样式）**未判定**；
   其它「引擎追加文本」路径是否也会造成同类回显失配未排查；手机侧 A11 仍停在主题 02 / v1.2.6。
7. **文档口径**：ISSUE-088（INDEX 同步）、`releases/VERSIONS-v1.2.9.md`、`docs/progress.md` phase-126、`acceptance.md` §28；
   MEMORY 增「模型能力矩阵」；TODO 的 B12 图片附件项标完成、A3 记价格预估；PROJECT/RESEARCH 当前值回填。

### 2026-10-10（四十期）— **ISSUE-087 工具卡失败态徽标**（渲染层假成功）+ **A12 残余/B11 引擎级验证**（v1.2.8 / 197）

**用户指令**：「按顺序继续」（承接 ①真机复验项 → ②未闭环小项）。本轮做 **② 未闭环小项**：A12 残余 + B11。

1. **方法（零成本，L36 再复用）**：用**设备本地 stdio MCP 服务器**（`server.mjs`，只暴露 `echo_text`）+ 假 key mock
   **驱动真实工具调用**；MCP 配置写在**临时 agent 目录**的 `mcp.json`（**不碰用户的 MCP 配置**），
   再用 F3 的 `/import` 把 pi 产出的**真实会话文件**回放到 App 里看渲染。
2. **引擎级结论（FACT）**：`exposure=direct` ⇒ pi 走完 `initialize → notifications/initialized → tools/list → tools/call`
   （回执 `MCPMOCK:A12PROBE`）；`exposure=hidden` ⇒ 仅 `initialize`、**不再 list/call**，模型调用得到
   `Tool mcp__mcpmock__echo_text not found` + `isError:true`。
   ⇒ **B11「进程级启停」语义坐实**：`hidden` = 从**模型可见面**移除（不是杀进程）⇒ ISSUE-080 该条残余关闭。
3. **App 侧（FACT）**：真实工具名 `mcp__mcpmock__echo_text` 渲染为 `⚡ [MCP] mcpmock · echo_text`
   + **`入参: { "text": "A12PROBE" }`** + 回执正文 ⇒ A13 的 MCP 可读名与**入参条**在真实 MCP 调用下工作正常。
4. **顺带挖出真缺陷 ISSUE-087（FACT）**：那份 `isError:true` 的会话，卡片徽标却是绿色「执行成功 · 0.0s ✓」——
   `ChatReducer` 一直正确记录 `ChatBlock.isError`（历史 + 实时两条路径都有断言），**但 UI 从不读它**：
   `ui/chat.dart` 的 `_badge()` 只有 `aborted`/`running`/**硬编码成功**三分支，`chat_page.dart` 也没把 `isError` 传给卡片。
   ⇒ 失败回执（MCP `not found`、bash 非零退出……）**输出写错误、徽标说成功**（与 A5 同源，但发生在**渲染层**）。
   **修复**：`PiToolCallCard` 增 `isError`，失败分支在成功分支**之前**渲染 `执行失败 · <secs> ✗`（`t.errText`/`t.errBg`）；
   页面传 `isError: b.isError`；新增 `tool_error_badge_test.dart`（**11 条**源码契约断言）⇒ 逻辑测试 **30 → 31 文件**。
5. **真机 A/B（FACT，同一份 hidden 会话）**：**v1.2.7 显示「执行成功 ✓」⇒ v1.2.8 显示「执行失败 ✗」**；
   direct 会话在 v1.2.8 仍显示「执行成功 ✓」（**无回归**）。
6. **闸门**：`dart analyze` 0；逻辑测试 **31/31 文件**；**单包**构建；**产物复核按 AGENTS §5.2**
   （双次读取 sha256 一致 + `zipfile.testzip()` 通过，440 条目）；平板覆盖安装 `Success`（1.2.8/197，数据保留）。
7. **设备还原（FACT）**：4 个探针会话删除（用户会话逐条仍在）、`/sdcard` fixture 删除、mock 进程 kill（复检无 libnode 残留）、
   本轮临时件清理、工作区 `/cd` 切回。
8. **未验证（如实）**：其它失败形态（bash 非零退出 / `read` 不存在文件 / 编辑冲突）**未逐一取样本**（同一 `isError` 通路，属推断同径）；
   折叠态摘要行对失败输出仍按普通文本渲染（是否加错误色**未拍板**）；A12 的 **HTTP 新增**与 **OAuth 登录复制**仍无端点未验；
   「App 实时发起 MCP 调用」完整链路未取真机证据（本轮走导入回放）。
9. **工程纪律教训**：本轮两次因 **PowerShell 引号/续行解析** 让整批文档替换静默失败
   （v1.2.7 的版本表行与 TODO 当前交付行**当时没写进去**，直到本轮复扫才发现）⇒ **文档批量替换一律用 Python 并打印命中/未命中**，
   收尾复扫不能只看“脚本没报错”。已补写并留下痕迹（见下文 L37）。

### 2026-10-10（三十九期）— **A5 会话类 RPC 补成功位校验** + **A1 空会话首条实跑收尾**（v1.2.7 / 196）

**用户指令**：「按顺序继续」（我给的顺序 = ①真机复验项 → ②未闭环小项 → ③需预算的端到端）。

1. **A5（ISSUE-075 同族，FACT）**：`EngineService.rpc()` 对任何 response 帧都正常返回 ⇒ 不校验 `success` 的方法把失败当成功。
   本批让 **`exportHtml` / `forkPoints` / `forkFrom` / `cloneSession` / `renameCurrent`** 五处都走既有 `_ensureRpcOk`
   （`export_html` / `get_fork_messages` / `fork` / `clone` / `set_session_name`），且**先校验、后副作用**。消掉的假成功：
   导出失败仍弹「已导出」、克隆/分叉失败仍弹「已克隆/已分叉」、改名失败仍弹「已重命名」、
   `forkPoints` 失败被显示成「没有可分叉的用户消息」（**把失败说成没有**）。调用点（`sessions_page`/`chat_page`/`engine_page`）
   本来就有 `catch` + toast/snackbar ⇒ **未改 UI**。契约测试 **+19 条**断言；全量逻辑测试 **30/30 文件**。
2. **A1（ISSUE-068 收尾，FACT）**：① 设置页「默认供应商 / 模型」=「（未设置 · 由引擎按可用凭证自动选择）」⇒ 出厂留空生效；
   ② 新建**空会话**首条消息 `reply with exactly A1CHECKOK` ⇒ 回复 **`A1CHECKOK`**，**无错误卡、无 410**；
   ③ 根因复核（零成本，回源随包资产）`dist/core/model-resolver.js:40` = `"opencode-go": "kimi-k3"`
   （旧 0.87.1 内置表为曾被网关 410 的 `kimi-k2.6`）⇒ **根因已随 ISSUE-079 换代消除**。
   **成本纪律（F-018）**：本项**只做 1 次真实调用**，会话列表显示 `<$0.01`。
3. **闸门**：`dart analyze` 0；逻辑测试 **30/30**；**单包**构建；**产物复核按 AGENTS §5.2**（双次读取 sha256 + `zipfile.testzip()`，440 条目）；
   平板覆盖安装 `Success`（1.2.7/196，数据保留）。
4. **真机失败路径（FACT）**：停引擎后「克隆」⇒ snackbar **「克隆失败：引擎未运行」**、「导出 HTML」⇒ **「导出失败：引擎未运行」**
   （原为假成功）；复拍确认提示为短时 snackbar；**验证后引擎已恢复运行**。
5. **A3 判定（如实）**：compact 大会话 stall **维持「不可判定」** —— 真实复现需 >20k tokens 大会话（**计费实验**，既有「有界原则」不做）；
   已把**零成本替代**（本地 mock 延迟首帧）登记为可选项待拍板，并明写其局限（mock 网络层 ≠ 真实供应商）。
6. **A11 手机侧（进行中，FACT + UNKNOWN）**：PMA110 已接入，pipoc 由 v1.1.75 **覆盖升级 v1.2.6**（数据保留）；
   选择器两列网格已标定，**01（便当盒网格）/ 02 两套已截图复核**；**用户取走手机 ⇒ 03–22 未做**。
   ⚠️ 手机停在 **主题 02**（03–07 是否已应用 = **UNKNOWN**）⇒ 已登记「待恢复主题 21 后续做」。
7. **文档口径**：ISSUE-075 §11、ISSUE-068 §11、`pipocket/docs/progress.md` phase-124、`acceptance.md` §25/§26、
   `releases/VERSIONS-v1.2.7.md`；TODO A1/A5 标闭环、A3 记判定、A11 记中断与设备状态；PROJECT/MEMORY/RESEARCH 当前值回填。

### 2026-10-09（三十八期）— **F6 Pi Packages 选型 + 安全评估**（ISSUE-086；v1.2.6 / 195）

**用户指令**：「继续」。承接候选队列最后一项（F6 = Pi Packages 生态包选型）。

1. **安全评估（FACT，回源 pi 1.0.4 随包资产）**：
   ① 用户级安装落点 = **`<agentDir>/npm`**（App 内即 `pihome/npm`）——**与 `auth.json`（API 凭证）同处 App 私有目录**
   （`core/package-manager.js:1730-1741`）；② npm 调用 `install <spec> --prefix <root> --legacy-peer-deps`，
   **没有 `--ignore-scripts`** ⇒ 依赖包的 `preinstall/install/postinstall` **会在安装时执行**（`:1525`）；
   ③ 扩展包**在 pi 进程内**加载（注释原文，`:1506-1509`）⇒ 与引擎同权限：文件（含凭证）、网络、工具；
   ④ 包类型 = `extensions`/`skills`/`prompts`/`themes`（**前两者可执行/可注入，后两者是数据**）；
   ⑤ 沙盒不具备 git / 外部 CLI / LSP ⇒ 依赖它们的包装不了或跑不起来（MEMORY §4；ISSUE-047/048）。
2. **选型结论（交付物之一，落 [RESEARCH.md](RESEARCH.md) R17 + ISSUE-086 §3）**：按五判据（真实缺口 / 数据包 vs 代码包 /
   token 增量 D12 / 是否触碰 D16 / 沙盒可行性）逐条判定 ⇒ **本批不预装任何第三方包**：
   `pi-mcp-adapter`·`pi-mcp-extension`（与内置 MCP 重复且前者会接管内置实现）、`billion-context`（pi 已内置 compaction）、
   `pi-subagents`·`pi-background-tasks`（D16 ③）、`@langfuse/…`（把 prompt 发第三方 ⇒ D8）、`pi-lens`（无 LSP）、
   `pi-claude-bridge`（无外部 CLI）、`pi-powerline-footer`（TUI 专有）**均不装**；
   `pi-web-access`、`@juicesharp/rpiv-ask-user-question`、`@juicesharp/rpiv-todo` 列**待评（不预装）**；
   `bigpowers`/`ponytail` 等 **skill（数据包）** 作为「优先数据包、慎装代码包」的样板。
3. **代码（唯一改动）**：`settings_page.dart` 的安装确认框新增**四行安全提示**（安装即代码 / npm 脚本会执行 /
   可读写私有目录含凭证 / 无签名与来源校验 ⇒ 优先数据包），按钮文案改 **「我已了解，安装」**；**不改**输入框语义与后续流程。
4. **闸门**：`dart analyze` 0；逻辑测试 **30/30 文件**；**单包**构建；**产物复核按 [AGENTS.md](AGENTS.md) §5.2**
   （双次读取 sha256 一致 + `zipfile.testzip()` 通过，440 条目）；平板覆盖安装 `Success`（1.2.6/195，数据保留）；截图非白 0.9997。
5. **真机（FACT）**：安装确认框逐字显示四行提示（截图 + `uiautomator` 结构）；**点「取消」退出、未执行任何安装**
   （`packages` 行仍 0 项、设备 `ps` 无残留 node 进程）。坑（接 L32/L33）：**对话框按钮位置随提示撑开而漂移**，
   必须每次重新 dump 现算中心点（第一次按旧坐标点在空白处）。
6. **未验证（如实）**：「待评」三项的实际可用性（RESEARCH **U14**）；**未做真实安装/卸载演练**；手机侧装机。
7. **文档口径**：ISSUE-086（INDEX 同步）、`releases/VERSIONS-v1.2.6.md`、`RESEARCH.md` **R17**（+ U14）；
   PROJECT / TODO / MEMORY 同步。**候选队列 F1–F6 至此全部落地**（F1 v1.2.0 / F2 v1.2.1 / F3 v1.2.2 / F4 v1.2.4 / F5 v1.2.5 / F6 v1.2.6）。
### 2026-10-09（三十七期）— **F5 输出侧图片渲染**（ISSUE-085；v1.2.5 / 194）

**用户指令**：「继续」。承接候选队列（F5 = 图像生成 / 虚拟模型 / 分类器）。

1. **回源定范围（FACT）**：功能书 §6.1:588-592 三行各有归属 —— **分类器** = codemode 内 `models.classify()`（不进 `/model`）；
   **图像** = codemode 内 `models.generateImages()` + `image()` 展示；**虚拟模型** = 扩展 API `pi.registerVirtualModel()`
   （`core/virtual-models.js:3-105`，`VIRTUAL_MODEL_API="pi-virtual"`）⇒ 三者 App 侧**均不可直接做**（App 不是扩展宿主、
   也进不了沙箱）⇒ App 侧**真缺口 = 输出侧图片渲染**（输入侧 `attach.dart:88-108` 早已具备）。
   图片块形状（回源）：`{ type:"image", data:<base64>, mimeType:"image/png", note? }`
   （`dist/tools/…/read.js:27,38,105`；用户附图规范化进 content：`core/agent-session.js:1499`）。
2. **代码（FACT）**：`chat_reducer.dart` 新增 `PiImagePart`/`ChatBlock.images` 与 content `case 'image'`；
   **两条工具结果路径**（历史 `absorbMessage` + 实时 `tool_execution_end`）都提取图片挂到同一张工具卡；
   `contentText()` **刻意不加 `[图片]` 占位**（它参与用户消息**回显去重**，加了会重复气泡 —— 单测锁该语义）。
   `ui/chat.dart` 新增 `PiImageStrip`（限高、**失败可见**、>8 MB 只说明不解码、点图放大 `InteractiveViewer`、caption 显 MIME/字节）；
   `PiToolCallCard` 增 `images`（**折叠态也显示**）；`chat_page.dart` 接块分派与用户气泡附图。
3. **闸门**：`dart analyze` 0；逻辑测试 **30/30 文件**（`chat_reducer_test` +16 断言：两条路径/坏数据跳过/超限护栏/语义锁定）；
   **单包**构建；**产物复核按 [AGENTS.md](AGENTS.md) §5.2 新规**（双次读取 sha256 一致 + `zipfile.testzip()` 通过，440 条目）；
   平板覆盖安装 `Success`（1.2.5/194，数据保留）；截图非白比 0.8383–0.9985。
4. **真机 A/B（FACT，零真实调用）**：假 key + **设备本地 OpenAI 兼容 mock**，**让 pi 真的调 `read` 工具读一张 PNG**
   ⇒ pi 落盘的会话文件第 7 条 entry = `role: toolResult, toolName: read` **含真实 image 块**（base64 2,236 字符 ≈ 1,675 B PNG）；
   再用 **F3 交付的 `/import`** 把该会话导进 App：
   **v1.2.4（修复前）** 工具卡只有 `Read image file [image/png]` 文本、**无图**；
   **v1.2.5（本次）** 图片渲染 + caption `图片 · image/png · 约 1.6 KB（点图放大）`，点图可放大。全程 `$0.00`。
5. **未验证（如实）**：codemode 内 `models.generateImages()` / `models.classify()` 端到端（需真实图像模型凭证 ⇒ 计费）、
   大图解码性能/内存（8 MB 硬门槛兜底）、虚拟模型相关会话条目显示（无法注册 ⇒ 无真样本）、手机侧装机、
   **实时路径真机**（A/B 走导入历史路径；实时路径由单测覆盖，两条路径共用同一 `ChatBlock.images` 模型）。
6. **设备还原（FACT）**：两个探针会话已删（用户会话逐条仍在）、`/sdcard/Download/f5*` 已删、工作区 `/cd` 切回、mock kill、
   本轮临时件清理（上一次探针留下的 `/data/local/tmp/u9probe/*` 未动）。
7. **文档口径**：ISSUE-085（INDEX 同步）、`releases/VERSIONS-v1.2.5.md`；PROJECT / TODO / MEMORY / LESSONS 同步（新增 **L36**）。
### 2026-10-09（三十六期）— **F4 资源管理 UI**（ISSUE-084；v1.2.4 / 193）

**用户指令**：「继续」。承接候选队列（F4 = 资源管理 UI：Skills / Prompt Templates / Themes）。

1. **回源定范围（FACT，本机解包 `pi.tgz`）**：技能 = `<pihome>/skills/**/SKILL.md`（含 `SKILL.md` 的目录即技能根，
   不再下钻）+ `<cwd>/.pi/skills` + `settings.skills` 显式路径；name 必须 `^[a-z0-9-]+$`、description 必填
   （`core/skills.js:58-88,117-119,316-382`）。提示模板 = `<pihome>/prompts/*.md`（非递归）+ `<cwd>/.pi/prompts/*.md`；
   名称 = 文件名、frontmatter `description`/`argument-hint`（`core/prompt-templates.js:92-128,168-184`）。
   主题 = `<pihome>/themes`（`core/config.js:500`）+ `settings.themes`，**消费方是 TUI** ⇒ 对 RPC 宿主**是否生效 = UNKNOWN**。
2. **代码（FACT）**：新增纯 Dart `app/lib/resource_catalog.dart`（从 pi 的 `get_commands` **分拣** skill/prompt：
   剥 `skill:` 前缀、保持 pi 顺序、同名同类去重、坏输入返回空；主题文件名 → 条目，**传了 dir 才给路径**）
   与 `app/lib/ui/resources_page.dart`（三节清单 + 原文抽屉 + 空态目录规则 + 主题节「TUI 专用」标注）；
   `settings_page.dart` 的「扩展与技能」组新增 `资源（技能 / 提示模板 / 主题）  查看 →` 入口。
   **关键取舍**：清单**不自己解析资源文件**，直接取 pi 已扫描+已校验的 `get_commands` ⇒ 避免 D19 类语义漂移。
3. **只读 v1 定案**：写入=重做 pi 的目录扫描与 frontmatter 校验（漂移面）+ 写后必须重启引擎 + App 内无文件选择器
   （`dir_picker` 只能选目录且 root 固定共享存储）⇒ v1 只读；用户等价零风险通道 = 设置页 `skills`/`prompts`/`themes`
   **路径列表指向 `/sdcard`**（本轮真机验证即用此通道）。写入能力登记为 **F4b 候选**（需先解决目录选择器参数化 + 写后 reload，
   RPC **无** `reload` 命令）。
4. **闸门**：`dart analyze` 0；逻辑测试 **29 → 30/30 文件**（新增 `resource_catalog_test`，39 断言）；**单包**构建；
   平板覆盖安装 `Success`（1.2.4/193，数据保留）；截图非白比 0.6845–0.9986。
5. **真机（FACT）**：经 `skills`/`prompts`/`themes` 路径列表注入 `/sdcard` 样例 ⇒ 资源页 **技能 1 / 提示模板 1 / 主题 1**
   逐条与 pi 命令表对应（名称/来源徽标/描述/路径）；点技能卡片 ⇒ 抽屉显示 `SKILL.md` **逐字原文**；
   清空后三节空态给出目录与命名规则、主题节如实标注未验证；验完**三个列表回 0 项、`/sdcard` 样例删除**（设备还原）。
6. **真机发现并修复的缺陷（如实）**：**v1.2.3/192** 装机后即发现「主题条目**跨目录**（`settings.themes`）时，
   页面用 `<pihome>/themes/<name>.json` 兜底 ⇒ **显示了不存在的路径**」⇒ `themeEntriesFrom(..., dir:)` 改为按实际目录
   填路径、未传 dir 则 `path=null`（页面显示「未给出路径」，**不再编造**），升版 v1.2.4 重建、**v1.2.3 产物已删除、未交付**。
7. **未验证（如实）**：themes 对 RPC 宿主是否生效（UNKNOWN）、`enableSkillCommands=false` 时命令表是否仍列 `skill:*`、
   项目级 `.pi/skills|prompts`（需共享存储工作区 + `defaultProjectTrust=always`）、资源页写入能力（F4b）、手机侧装机。
8. **文档口径**：ISSUE-084（INDEX 同步）、`releases/VERSIONS-v1.2.4.md`；PROJECT / TODO / MEMORY / LESSONS **L34** 同步。
9. **收尾复核抓到交付物事故（如实）**：`releases/pipocket-v1.2.4-…apk` 在**复制后**被损坏 ——
   `zipfile.testzip()` 报 `BadZipFile`，逐字节显示**前 48 MiB 与镜像一致、自偏移 50,331,648（48 MiB 整）起至末尾全不同**
   （体积/mtime 与镜像相同；复制当场哈希是对的）。**交付物本体无恙**（三条反证：构建镜像 `6536A7FF…` zip 合法 440 条目、
   **设备实装 `base.apk` 同为 `6536A7FF…`**、git 未跟踪该文件）⇒ 从镜像**重拷 + 双次读取复核 + zip 校验**；
   并顺带复核近期四份交付物（v1.2.0/1/2/4）**哈希与 zip 全部通过**。**根因 UNKNOWN**（未复现；时间窗临近一次工具调用中断 + adb daemon 重启，
   不足以断言）。规则化：[AGENTS.md](AGENTS.md) §5.2「收尾必须复核交付物本身」+ [LESSONS.md](LESSONS.md) **L35**。

### 2026-10-09（三十五期）— **F3 会话命令面补齐**（ISSUE-083；v1.2.2 / 191）

**用户指令**：「继续下一项」。承接三十一期的候选队列（F3 = 会话命令面补齐 `/import`、`/tree`）。

1. **回源定范围（FACT，本机解包 `pi.tgz`）**：pi 内置斜杠命令含 `tree`（`Navigate session tree (switch branches)`）与
   `import`（`Import and resume a session from a JSONL file`）（`core/slash-commands.js:5,9`）；
   RPC 33 命令表**无同名命令**，但有 `get_tree`/`get_entries`/`get_fork_messages`/`fork`/`switch_session`；
   **`AgentSession.navigateTree()` 只经 `commandContextActions` 开放给扩展**（`modes/rpc/rpc-mode.js:240-248`，
   其注释原文 *"Unlike fork() which creates a new session file, this stays in the same file."*）⇒
   `/tree` 的「就地切换分支」**RPC 不可达**，只能「只读概览 + `fork` 另存新会话文件」。
2. **代码（FACT）**：新增纯 Dart `app/lib/session_files.dart`（`parseSessionHeader` / `importTargetPath`（`slug(cwd)` + 重名 `-2…`）/
   `summarizeSessionTree` + `sessionTreeText`）；`session_manager.dart` 增 `importSessionFile()`（校验 → 落位 → `switch_session`
   → 跨工作区时同步 `WorkspaceManager` + `cwdOverride`）与 `treeOverview()`；`local_commands.dart` 增 `/import <文件>`、`/tree`；
   `chat_page.dart` 接两条本地命令（零 token；`/import` 在流式输出中拒绝，与 `/cd` 同口径）。
3. **闸门**：`dart analyze` 0；逻辑测试 **28 → 29/29 文件**（新增 `session_files_test`，46 断言：头行校验 / 落位与重名 /
   树汇总与容错 / 文案）；**单包**构建 `√ Built … (68.9MB)`；产物 `pipocket-v1.2.2-arm64-release.apk`
   （72,237,550 B / sha256 `5486018E…818874`，**与 v1.2.1 不同**）；平板覆盖安装 `Success`（versionName=1.2.2 / versionCode=191，数据保留）；
   截图非白比 **0.7755–0.9995**（11 张）。
4. **真机（FACT）**：`/tree` 空会话给出 `条目 2 / 端点 1 / 分叉点 0 / 当前分支 2`（真实 `get_tree` 载荷）；
   `/import` 手工构造的含分叉 fixture ⇒ 会话上屏（标题=首条消息、`3 条`、**`$0.00`**）、
   再 `/tree` ⇒ `条目 4 / 端点 2 / 分叉点 1 / 当前分支 3 / 旁支 1`（比 fixture 多 1 条 = pi 切会话时追加的非消息条目）；
   导入不存在文件 ⇒ `✘ 导入失败：文件不存在：…`；**跨工作区导入**（header.cwd=`/storage/emulated/0/Download`）⇒
   头部路径切到 `…/0/Download` 且回执标「（已同步）」；导入会话在会话列表置顶可见；
   验完**删除两个探针会话、删除 `/sdcard` fixture、`/cd` 切回原工作区**（设备还原）。
5. **未验证（如实）**：重名 `-2` 落位分支（单测覆盖）、相对路径分支、超大会话 `/tree` 耗时、手机侧装机；
   TUI 就地切分支**不可达**（设计限制，非缺陷）。
6. **文档口径**：新增 [DECISIONS.md](DECISIONS.md) 无新决策（复用 D7 通道分离/D12 零 token）；ISSUE-083（INDEX 同步）、
   `releases/VERSIONS-v1.2.2.md`；PROJECT / TODO / MEMORY / LESSONS 同步（新增 L33：adb 自动化三条陷阱）。

### 2026-10-09（三十四期）— **F2 工具暴露管理**（ISSUE-082；v1.2.1 / 190）

**用户指令**：「完全了解项目进度，先进行F2」。承接三十一期的真机实验定案（MCP **4 级** + `toolExposure`）。

1. **源码回源（FACT，本机解包 `pi.tgz`）**：`core/mcp-servers.js:37-39`（4 值 + `codemode-deferred` 别名）、
   `:126-136`（解析顺序 = 精确名 → 首个命中的通配式 → 服务器级 → 缺省 `codemode`）、`:141-159`（校验：非法值整条跳过）；
   `extensions/mcp/config.js:36,64-82`（全局/项目两级 + 覆盖型条目只覆盖 `enabled/exposure/toolExposure`）、
   `:123-147,181-193`（写回语义：`codemode` 写非覆盖项 ⇒ **删键**；保留缩进 + 末尾换行）；
   `extensions/mcp/cli.js:212-225`（**无** `--tool-exposure`）、`:369-376`（`list --json` 的 `toolExposure` 是
   **从已连接工具反推**的 ⇒ 读不回用户配置）。证据目录 `_scratch/pi-dist-inspect-2026-10-09/`。
2. **决策修订**：D19 曾 Rejected「App 直接读写 mcp.json」；本项三条实证（无 CLI 入口 / CLI 会丢配置 / CLI 读不回）
   ⇒ 新增 **[DECISIONS.md](DECISIONS.md) D23**（只写 4 个合法值 + 写回语义照抄 pi + 解析失败拒绝 + 项目级仍只读）。
3. **代码（FACT）**：`mcp_config.dart` 新增 `McpFileEntry`/`mcpFileEntries`/`setMcpExposureIn`/`setMcpToolExposureIn`
   纯函数（失败闭合）；`settings_manager.dart` 新增 `readMcpText`/`mcpEntries`/`setMcpExposure`/`setMcpToolExposure`
   （归口 + 只写全局文件）；`ui/mcp_page.dart` 卡片「暴露策略」行可点 ⇒ 暴露策略抽屉（服务器级 4 级 + 工具级覆盖增改删、
   保存直写 + 重启引擎）；`McpServer` 增 `overridePath`（有项目级覆盖 ⇒ 只读并说明）。
4. **闸门**：`dart analyze` 0；逻辑测试 **28/28 文件**（`mcp_config_test` +44 断言：保留字段 / pi 写回语义 / 别名 /
   失败闭合 / 通配式 / 空 map 删键）；**单包**构建（`--no-pub`，镜像先 `pub get --offline`）`√ Built … (68.9MB)`；
   产物 `pipocket-v1.2.1-arm64-release.apk`（72,229,526 B / sha256 `CB074D30…086B7B`，**与 v1.2.0 不同**）；
   平板覆盖安装 `Success`（versionName=1.2.1 / versionCode=190，**数据保留**）；截图非白比 **0.8556–0.9995**（11 张）。
5. **真机链路（FACT）**：UI 新增探针 HTTP 服务器 → 抽屉改 `exposure=deferred` + 覆盖 `special_tool=hidden` →
   保存并重启引擎 ⇒ 卡片 `暴露策略: deferred · 工具级覆盖 ×1`；**`pi mcp list --json` 回显 `"exposure": "deferred"`
   且 `"errors": []`**（pi 自身配置加载器 = 独立判据；退出码 1 来自 `state: failed` 的 405，不是配置错误）；
   引擎重启 + 页面重载后重开抽屉覆盖仍在（持久）；保存按钮 `clickable=false`（`_dirty` 判据正确）；
   验完**删除探针服务器**（设备还原）。证据 `_scratch/f2-verify-2026-10-09/`。
6. **未验证（如实）**：`toolExposure` 的**生效**暴露（需可连接的 MCP 端点；本轮只证「文件回读持久 + pi 校验无错」）；
   含 `*` 匹配式的真机匹配行为；手机侧（PMA110）装机。
7. **文档口径**：新增 [DECISIONS.md](DECISIONS.md) **D23**、ISSUE-082（INDEX 同步）、`releases/VERSIONS-v1.2.1.md`；
   PROJECT / TODO / MEMORY / AGENTS §5.1 同步（`mcp.json` 归口 `SettingsManager`）。

### 2026-10-09（三十三期）— **PiPoC / PiPoG 合并为单 App**（v1.2.0 / 189）+ F1 真机验证

**用户指令**：「PiPoC和PiPoG合并为一个应用」→ 三项子选择：包名沿用 `com.pipocket.pipoc` / 默认主题固定 21 PiPoC / 旧数据不迁移。

1. **打包层（FACT）**：删 Gradle 双 flavor（`flavorDimensions` + `productFlavors`），`applicationId` 固定
   `com.pipocket.pipoc`、4 个 manifestPlaceholder 移入 `defaultConfig`；删 flavor 源集 `src/pipoc`、`src/pipog`，
   `app_name` 与 5 档启动图标并入 `src/main/res`（**缺 `app_name` 会 AAPT 链接失败，实测踩到**）。
2. **Dart 层**：`theme.dart` 去掉 `appFlavor` 依赖；`piDefaultThemeIdForFlavor()` → `const piDefaultThemeId = 'pipoc'`
   （原函数成死代码，按 AGENTS §3 清除）；`theme_specs_test` 3 条 flavor 断言 → 2 条「默认固定 21」断言。
3. **F1 交付**：设置页「内置工具」8 → **10 个开关**（新增 `codemode` / `tool_search`，**默认关**）；
   左导航徽标同步 8 → 10（本轮发现并修）。
4. **闸门**：`dart analyze` 0；逻辑测试 **27 → 28/28**；**单包构建**（不再带 `--flavor`）`√ Built … (68.9MB)`；
   产物 `pipocket-v1.2.0-arm64-release.apk`（72,216,786 B / sha256 `28502D28…68A238`，**与上一版不同**）；
   平板覆盖安装 `Success`（`versionName=1.2.0` / `versionCode=189` / `application-label=PiPocket`），
   **数据保留**（引擎就绪 `deepseek-v4-pro`）；截图验页非白比 **0.9995**。
5. **F1 真机 UI 链路**：设置页开关 → 强制停止并重启 App 后**仍为 ON** ⇒ 已落盘 `settings.json`；验完已恢复默认关闭。
   证据 `_scratch/merge-v1.2.0-2026-10-09/`（截图 + 开关行坐标；过程中曾误触 write 开关并当场恢复，留证）。
6. **未验证（如实）**：手机侧装机（PMA110 未接入）；「默认主题固定 21」的**全新安装**对照；codemode **端到端脚本执行**。
7. **文档口径**：新增 [DECISIONS.md](DECISIONS.md) **D22**；PROJECT / MEMORY / TODO 同步（构建不再带 flavor、
   交付物命名 `pipocket-vX.Y.Z-arm64-release.apk`、pipog 不再交付）。

### 2026-10-09（三十二期）— F1 codemode：**代码级落地 + 设备级激活 A/B 取证**

**用户指令**：「按建议来，继续」；并对 token 问题拍板 **(a) 接受增量、但默认关闭、由用户手动开**。

1. **代码（FACT）**：`settings_merge.dart` 新增纯函数 `toolStatesFrom` / `toggleTool` + 工具清单常量
   （原生 8 项 + 内置扩展 `codemode` / `tool_search`，**扩展默认关**）；`settings_manager.dart` 的
   `toolStates()` / `setToolEnabled()` 改为委托（行为不变、清单扩容、未知条目不再可能被静默丢弃）；
   `settings_page.dart` 工具组说明文案补「codemode / tool_search 是什么 + 占 prompt token + 需重启引擎生效」。
2. **闸门**：`dart analyze` → `No issues found!`；逻辑测试 **27 → 28/28**（新增 `app/test/logic/tool_list_test.dart`，22 断言：
   扩展默认关 / 既有 8 项不丢 / 未知条目保留 / 幂等 / 坏类型回落）。
3. **设备级激活 A/B（FACT，零真实调用）**：假 key + 设备本地 OpenAI 兼容 mock provider（项目既有方法 L4）——
   `defaultTools` 8 项 → 9 项（加 `codemode`）时，pi 实际请求的 tools 数组 **8 → 9（含 `codemode`）**，
   `bodyBytes` **9,026 → 11,138（+2,112 B）**、`systemPromptBytes` 2,776 → 2,963
   ⇒ 增量 ≈ **0.5–0.7k token/请求**，远低于 `inlineBudget` 默认 3000；**默认关闭 ⇒ 不开时增量为 0**。
   证据 `_scratch/codemode-activation-probe-2026-10-09/`（含 mock 脚本与 raw 输出）。
   旁证：两次 system prompt 都含 `codemode` 字样 ⇒ **判据必须看 tools 数组**，不能看 system prompt。
4. **仍未验证（如实）**：设置页开关的**装机 UI 链路**（待打版截图 + 诊断包 settings.json）；端到端脚本执行（需真实模型调用）。
5. **闸门**：本轮代码改动**尚未重打 APK** ⇒ `releases/` 未动、交付版本仍 v1.1.75/187（下一版随 F1 一起打）。

### 2026-10-09（三十一期）— F1 的 U9 探针 **PASS** + F1 立项 + F4 侦察（无代码改动）

**用户指令**：「按建议来，继续」（承接①文档口径回填；开始 F1 codemode 探针，F2/F4 并行只读侦察）。

1. **U9 探针 PASS（FACT，真机实测）**：用**设备上已装 App（pipoc v1.1.75/187）自带的 `libnode.so` v26.4.0**
   跑 `@earendil-works/pi-codemode` + `quickjs-wasi` 全链路 —— wasm 编译 **41ms** / 沙箱 VM **317ms** /
   工具桥往返 **139ms**（总 **529ms**）；沙箱内 `typeof fetch === "undefined"`（隔离成立）、宿主收到脚本发起的工具调用（`hostCalls=1`）。
   证据 `_scratch/u9-probe-2026-10-09/`（探针脚本 + raw 输出；**run1 失败样本保留**：未设 `OPENSSL_CONF=/dev/null` 时 node 启动即报 OpenSSL 配置错）。
2. **资产侧核查（FACT，`pi.tgz` 解包）**：资产含 `quickjs-wasi`（`quickjs.wasm` 637,405 B + 5 个 WASI 扩展 `.so`）与
   `@earendil-works/pi-codemode`；App 走 `dist/bundle/cli.js` ⇒ runtime = bundled-node ⇒ worker =
   `dist/bundle/chunks/codemode-worker.js`（**资产内存在**，74,623 B）；激活开关 = `defaultTools` 加 `"codemode"`
   （`dist/extensions/codemode/index.js:5-7` 原文「registered inactive…Activate it with `--tools`, the `defaultTools` setting」）。
3. **立项**：[pipocket/issues/ISSUE-081.md](pipocket/issues/ISSUE-081.md)（F1：codemode / tool_search 启用）——
   三要素 + 6 条验收 + **待拍板 1 项**（codemode 的 prompt token 成本 vs D12）+ 4 条未证事项。
4. **F2 / F4 侦察完成**（只读，未写盘）：结论见 [TODO.md](TODO.md) §7.1。
   **F2 范围修正**：pi 1.0.4 的 MCP 只有 **4 级** exposure（`core/mcp-servers.js:37`，**无 `model-only`**），且 `settings.json` **无** exposure 键
   ⇒ App 可做的是「MCP exposure + `toolExposure` 管理/显示」；且 `pi mcp add` 会整体替换条目（`extensions/mcp/config.js:152-162`）
   而 App 不回填 command/url/args/env ⇒ 改 exposure **必须直写 `mcp.json`**（走 CLI 会丢配置）。
   **F4**：`<pihome>/skills|prompts` 有效；themes 疑似仅 TUI 消费；`dir_picker` 不可直接复用。
5. **闸门**：本轮**零代码改动** ⇒ 不重打 APK、不动 `releases/`；验证 = 真机探针 raw 输出 + 资产解包实测 + 源码回源。
6. **F2 真机实验（用户拍板「先补一条实验再定」）**：`--exposure model-only` **被真机拒绝**
   （原文 `exposure must be one of "codemode", "deferred", "direct", "hidden"`，EXIT=1），对照 `direct` 成功；
   **`codemode-deferred` 是可用别名**（落盘规范化为 `codemode`）；手写 `toolExposure` 被静默接受但
   `pi mcp list --json` **不回显用户配置的 toolExposure**（`cli.js:369-375` 只从已连接工具的生效暴露反推）
   ⇒ **F2 范围定案：MCP 4 级 exposure + `toolExposure`，读写均直读/直写 `<pihome>/mcp.json`**。
   证据 `_scratch/mcp-exposure-probe-2026-10-09/`；TODO §7.1 F2 同步。
7. **F1 拍板落地**：用户选 **(a) 接受 token 增量、但默认关闭、由用户手动开**（`inlineBudget` 默认约 3000 估算 token 的声明成本只在开启后产生）。

### 2026-10-09（三十期）— **文档口径回填**（纯文档，无代码改动）

**用户指令**：「完整阅读根目录所有文档，确认接下来工作，让我选择」→ 选定「① 文档口径回填（前置清理）」。

1. **回填过期口径**（全部回源复核，逐条留 `file:line` 依据）：交付版本 v1.1.12/124 与 v1.1.16/128 → **v1.1.75/187**
   （`MEMORY.md:14`、`PROJECT.md:16`、`PROJECT.md:139`、`CHANGELOG.md:11-12`）；引擎 pi 0.87.1 → **1.0.4**、
   assetVersion 6 → **7**（`MEMORY.md:11,19,101`、`PROJECT.md:10,119-120,125-127`、`DECISIONS.md:89-90`、
   `CHANGELOG.md:823-824`、`TROUBLESHOOTING.md:132`）；测试基线 24/24 → **27/27**（`PROJECT.md:123`、`DECISIONS.md:153`、
   `LESSONS.md:132`、`TROUBLESHOOTING.md:98`）。
2. **修正指针 / 交叉引用**：`CHANGELOG.md:18` 指向 `VERSIONS-v1.1.74.md` → `VERSIONS-v1.1.75.md`；`CHANGELOG.md:98-99`
   「当前版 = v1.1.10」→ v1.1.75；`TROUBLESHOOTING.md:268` 引 LESSONS L22 → **L24**；`LESSONS.md` 索引补齐 L18–L21 与 L24–L30；
   `DECISIONS.md` 索引补未编号条（2026-10-09 三条口径）；`TODO.md` 删孤立重复表行。
3. **状态回填**：`DECISIONS.md:252` MCP 阻塞已随 D19 解除；`RESEARCH.md` §6 标为历史研究（U12 已落地、U9 仍开放）；
   `TODO.md` A4 结项（降级修正已在 `engine_setup.dart:211-242`，随 v1.1.11+ 交付）+ 残余转 B14；
   `pipocket/issues/INDEX.md` ISSUE-072 由「未修」更正为「已修 + 真机 PASS」。
4. **登记新功能候选队列**（用户同批勾选 6 项，**未立项**）：[TODO.md](TODO.md) §7 F1–F6。
5. **闸门**：本轮**零代码改动** ⇒ 不重打 APK、不动 `releases/`；`dart analyze`（`No issues found!`）与逻辑测试 **27/27**
   为本轮实测基线（验证未改动代码仍绿）。验证 = 全库 grep 复扫 + `git diff` 逐行复核。
6. **收尾复盘（[AGENTS.md](AGENTS.md) §5.5）**：根因 = 升版只改本文件与交付记录、**未回扫其余文档正文的「当前值」断言**
   ⇒ 同一根因**第三次**复发（[LESSONS.md](LESSONS.md) L16 → [FAILURES.md](FAILURES.md) F-013 → 本轮）。
   依 standards §4 升级闭环落为硬规则：[AGENTS.md](AGENTS.md) §5.5「升版 / 引擎换代 / 大重构后必须回扫『当前值』断言」
   + [LESSONS.md](LESSONS.md) **L31**（已入索引）。

### 2026-10-09（二十九期）— **UI 冻结**（冻结基线 v1.1.75 / 187，代码 HEAD `8b06297`；纯文档，无代码改动）

**用户指令**：「都选a，写好并全面检查所有文件，我另开对话开始做新功能」。

1. **两项拍板 = 接受**（[DECISIONS.md](DECISIONS.md) D21）：**P-1** 手机 composer pill 维持 47 dp（稿 37 dp）——
   再压需缩圆钮至 27 dp 或裁切，破坏 44 dp 触控目标；**P-3** 手机页头密度维持现状（稿紧凑版未计安全区）。
2. **冻结判据全部成立**（[TODO.md](TODO.md) §UI 冻结判据）：设计稿可见元素全部有据、可比范围内无未解释差异、
   闸门全绿、文档单一权威源同步。
3. **新功能落地前置**：冻结基线上可做 **A1**（默认模型 410 待真机复验）、**A3**（compact stall 不可判定）、
   **A4**（内置 npm 降级修正随下一版）；每版必跑 analyze / 27 逻辑测试 / 双 flavor 构建 / 双端装机 / 截图验页 / 文档同步。

### 2026-10-09（二十八期）— 手机线首轮修复 + 手机侧比对口径确立（v1.1.75 / 187）

**用户指令**：「继续多轮任务直到达到 UI 可交付并能进行新功能落地的阶段」（已建 Goal，12 轮上限）。

1. **手机侧逐元素比对**：稿 `pipoc_phone_portrait_chat.png`（360×792）与机（1440×3168，21 亮色）同法行特征扫描 ⇒
   稿**无状态栏、无底部导航**，真机两者都有 ⇒ **两边非线性压缩**（页头第 2 行 +56 dp、composer −112 dp）
   ⇒ **禁止整页 1:1 或单一偏移映射**，确立「逐元素各自锚定 + 令牌比对、chrome 差异单列不计缺陷」口径。
2. **P-1 修复**：手机 composer pill 稿 37 dp / 实测 52 dp ⇒ 改 dense 路径三处参数 ⇒ 实测 **47 dp**（收敛 5 dp）；
   再压需强制固定高（触控目标 <44 dp 或裁切）⇒ **登记待拍板**，不擅自做。
3. **闸门全绿**：`dart analyze` 0、27/27、双 flavor 构建、**平板 + 手机双端装机** v1.1.75、平板非白比 0.9800（无空白页）。

### 2026-10-09（二十七期）— 收尾轮：两个套级机制 + 22 暗变体 + 官方双变体核验（v1.1.74 / 186）

**用户指令**：「允许加机制，一轮做完」。

1. **22 暗变体**（此前被工具卡住）：改用「**重开选择器回顶部 → 点 `(1032,458)` 深色档**」⇒
   rail/pane `#171717`、页头/输入 `#212121`、引擎栏页头 `#1E1E1E` **全部 Δ0** ✓（与稿一致）。
2. **机制 `workdirBg`**：15 = `#D8E0D0`（稿值）⇒ 真机竖屏 **36 行带 ≈ 30dp** 命中 ✓（旧 `paneAlt` 仅剩 4 行噪声）。
3. **机制 `pillBg`**：05 = `#FFFFFF`、17 = `#41144B` ⇒ 真机 pill 主色**逐字节命中** ✓。
4. **官方双变体接线**：21 亮 = 稿 **全元素 Δ0**、其暗 = `_pipocDark` 逐字节 ✓；22 亮 = `_pipogLight` 逐字节 ✓、其暗 = 稿 **Δ0** ✓。
5. **仍遗留**：18 的 motif/glow 强度（需渲染层参数，建议单独一轮）；19/20「页头底」单框疑点复核；入参条（无 MCP 端点）。

### 2026-10-09（二十六期）— 逐套过第二轮 · 15 organic：canvas/pane 色系（F-34）（v1.1.73 / 185）

**用户指令**：「先重试一次代码块然后15」→「continue」。

**代码块**：重试仍 **429 供应商限流**（累计 3 次）；发送链路已验证（ASCII IME + 点发送箭头 `(2330,996)`）⇒ 仍 UNKNOWN。

**修复（F-34）**：15 的 `canvas` / `pane` 按稿改冷绿白 —— `canvas #FAF7F0→#F4F7F2`、`pane #F2EEE4→#F0F5EF`。
真机复验：rail/会话栏 pane `#F2EEE4→#F0F5EF`（**Δ0**）、页头（canvas）`#FBF7F0→#F5F7F2`（**Δ1**）。

**纠正（重要）**：遥测格底色经**竖列扫描定位**后 = 稿 `#E4E9C7` vs 机 `#E9EDC8`（**Δ5 ✓ 匹配**）；
v1.1.72 之前记的「三格三色/Δ20」是**取样框落错 y** 的假缺陷（LESSONS L28 族）。

### 2026-10-09（二十五期）— 遗留收口四项：聊天栏 pane 结案 / F-32 删标题 / 13 文案维持 / 浅色 codeBg 语法预设（v1.1.72 / 184）

**用户指令**：「先收口再15」。

**① 聊天栏 pane 底 → 不是缺陷（不改代码）**：跨 **18 套稿**审计（4pane，取页头下方空处 y 78–118）：
**13 套 = 画布色 Δ0**，05/08 = card Δ0，06 = paneAlt Δ3，17 = card Δ6 ⇒ 实现（画布色）**符合多数派**。
v1.1.68–71 交付记录里的「Δ7/Δ10/Δ12」全部来自**取到稿内消息气泡/卡片**的采样点 ⇒ **假缺陷**（LESSONS L28 族）。

**② F-32 → 按稿删除**：稿（引擎稿 + 竖屏稿）章节块 = `CHAPTER 01 · 运行遥测` **直接接三指标**，
无「章节进行中」标题；稿的左竖条实测 56dp（贯穿 label+三指标）。⇒ 删标题 + `IntrinsicHeight + Row(stretch)`
让竖条贯通（AGENTS §5.2 认可「等高分栏用 IntrinsicHeight」）。真机复验：标题消失、竖条贯通、
**整页完整**（横 0.4979 / 竖 0.4094 非白，rail = v1.1.72）。

**③ 13 文案变体 → 维持统一文案**：`MCP 成功率`/`100% SLA` 只出现在 13 的稿里，06/07 等与实现一致
（`MCP 生态`/`100% OK`）；`_triad()` 跨 26 套共用 ⇒ 按口径 1（多数派）不改，避免 26 份特例。

**④ 浅色 codeBg 语法预设 → 修正 5 套**：05/12 本就是 `vsLight`，而 04/08/11/13（默认 `vsDark`）与 16（显式 `vsDark`）
是浅底浅字 ⇒ 统一 `vsLight`。**量化（WCAG 最差语法色对比度）**：neubrutalism 1.99→**3.88**、
softui 2.05→**3.98**、feature 2.37→**4.61**、executive 2.41→**4.69**、memphis 1.83→**3.56**。

**仍开着**：markdown 代码块的真机目视（需带 ``` 的会话消息）；入参条（需 MCP 端点）；
pipog 未装机；手机侧等平板完成后再验。

### 2026-10-09（二十四期）— 逐套过第二轮 · 14 dense：终端矩阵容器底色（F-33）（v1.1.71 / 183）

**用户指令**：「CONTINUE」。

**修复（F-33）**：终端矩阵容器在真机与**画布同色**（`#0D1116`），稿里是**卡片色面板**。

| 采样（引擎页归一化，矩阵值列空处） | 稿 | 改前 v1.1.70 | 改后 v1.1.71 |
|---|---|---|---|
| 矩阵容器底 | `#161B22` | `#0D1116`（Δ12） | **`#161B22`（Δ0）** |

根因：`_telDense()` 用 `color: t.codeBg`，而 14 的 `codeBg` = `#0D1117` = **本套画布色**（稿的矩阵面板 = 卡色
`#161B22` + `#30363D` 边框 + 表头分隔线；边框与分隔线实现里本就有）。⇒ 改 `color: t.bgRaised`。
**判据提醒**：这是**反向于 F-15** 的一例（F-15 = 稿有实底、实现没有；本例 = 实现用 codeBg、稿用 card）
⇒ **代码块/矩阵该用什么色，只能按稿采样，不能按"语义"套 `codeBg`**。

**14 复验通过**：canvas/card/rail/pane/会话卡/引擎栏页头 Δ0–1；**日志块 = 本套 `codeBg` `#0D1117`**
（栅格采样：稿该块 = `#0D1117`）；**工作区路径框 = `paneAlt` `#090D12`** ✓（F-24 复测含 14）；
模型键 `#00D2FF` Δ0；**输入 pill = 画布色 Δ0**（决定 1 在本套成立）；F-19/F-21/F-22/F-28 一致。

**14 遗留**：① 聊天栏 pane 底（稿 `#161B22` vs 机 `#0D1117`，Δ12）——与 10/11/12/13 同源的跨主题共享映射；
② 浅色 codeBg 语法预设；③ 分组表头（已拍板保留）；④ 入参条（已实现未验证）。**F-32（12）与 13 文案变体仍待拍板。**

### 2026-10-09（二十三期）— 逐套过第二轮 · 13 executive：**未发现缺陷**（无代码改动）

**用户指令**：「continue」。

**过程**：首次切换 13 时 `pass_r2` 报「rail 未找到 设置 ×4 ⇒ 主题切换失败」——**设备侧瞬时态**（dump 显示
rail 与设置页元素齐全）；直接**重跑一次**即成功（`verify 13 want=高管驾驶舱 -> hit=True`）。⇒ 试点：
**切主题失败先看 dump 判「真缺元素」还是「瞬时态」，后者直接重跑，不要改脚本。**

**逐元素复核（真机 v1.1.70）**：遥测三格 `#FFFFFF` **Δ0**（横屏 + 竖屏稿均白）；canvas / 运行卡 / KPI 卡 /
rail / 会话栏 pane / 会话卡 / 引擎栏页头 **Δ0**；日志块 `#F1F5F9` = 本套 `codeBg` **Δ0**；
**工作区路径框 `#EEF2F6` = `paneAlt` Δ0**（F-24 复测含 13）；模型键底 Δ2；输入 pill = 画布色 **Δ0**（决定 1）。
⇒ **13 无需改代码**（本批不产新版本）。

**13 遗留（如实记录，非缺陷）**：① 稿的文案变体（`MCP 成功率`/`100% SLA`/`▼-14%`）vs 实现的统一文案
（`MCP 生态`/`100% OK`/`帧/s`）——`_triad()` 文案跨套共用，逐套改=26 份特例，趋势百分比是演示值按 D20 不落；
② 聊天栏 pane 底（Δ7，跨主题共享映射）；③ 浅色 codeBg 语法预设；④ 分组表头（已拍板保留）；⑤ 入参条（已实现未验证）。

### 2026-10-09（二十二期）— 逐套过第二轮 · 12 story：指标前缀图标（F-31）（v1.1.70 / 182）

**用户指令**：「下一个」。

**修复（F-31）**：章节块三指标前缀 —— 真机 `t.accent` 圆点 vs 稿的表情图标。

| 位置 | 稿（引擎稿 + 竖屏稿） | 改前 v1.1.69 | 改后 v1.1.70 |
|---|---|---|---|
| 指标 1 | `⚡ 0.18ms` | `● 601ms` | **`⚡ 657ms`** |
| 指标 2 | `🧠 68MB`（粉色） | `● 362MB` | **`🧠 409MB`** |
| 指标 3 | `📦 28次` | `● —` | **`📦 —`** |

根因：12 走**专用** `_telStory()`（`theme_signature.dart`），其中硬编码 `Container(7×7, t.accent, circle)`；
同文件通用渲染器本来就有 `iconChars`（默认 `['⚡','🧠','📦']`）支持。处置：指标列改为「表情 + 值」行，
默认图标提为文件级 `_kTriadIcons` 供两处共用（**无新字段、无重复字面量**）。

**顺带纠错**：`p3cmp` 报的「模型键 稿 `#C056A9` vs 机 `#C05621` Δ136」是**🧠 表情的粉色**被采样到
（不是模型键色差）⇒ 又一次「先放大目视再定性」的实证（LESSONS L28 同类）。

**12 复验通过**：canvas/card/pane/rail/会话卡 Δ0；页头底 Δ1、输入 pill Δ1、模型键底 Δ0；章节块底（`soft`）Δ6；
工作区路径框 = `paneAlt`（竖列扫描）；F-19/F-21/F-22 一致。

**12 遗留**：① **待拍板** —— 章节块的「章节进行中」标题稿中**不存在**（引擎稿/竖屏稿都是「CHAPTER 01 · 运行遥测」
直接接三指标），而它是 `facts.running` 状态文案、信息在别处已可见（运行卡 + rail 徽章）⇒ 按稿删除 or 按
2026-10-09 的「承载功能就留」先例保留；② 聊天栏 pane 底（Δ12，跨主题）；③ 浅色 codeBg 语法预设（UNKNOWN）。

### 2026-10-09（二十一期）— 逐套过第二轮 · 11 feature：遥测条中格高亮缺失（F-30）（v1.1.69 / 181）

**用户指令**：「下一个」。

**修复（F-30）**：遥测条（`✦ 综合遥测指标组 ✦`）三格在真机上**同色**（`#FEF1CF`），稿里**中格高亮**。

| 采样（引擎页归一化逐格） | 稿 | 改前 v1.1.68 | 改后 v1.1.69 |
|---|---|---|---|
| 格1 RPC 延迟 | `#FEF3C7` | `#FEF1CF`（Δ8） | **`#FEF3C7`（Δ0）** |
| 格2 APP 内存 | **`#FDE68A`** | `#FEF1CF`（**Δ69**） | **`#FDE68A`（Δ0）** |
| 格3 MCP 生态 | `#FEF3C7` | `#FEF1CF`（Δ8） | **`#FEF3C7`（Δ0）** |
| 容器底（对照） | `#FFFBEB` | `#FFFBEC` | `#FFFBEC`（未变） |

根因：11 skin 用单色 `cellBg: t.accent.withValues(alpha: .12)`。稿的**引擎稿与竖屏稿**都显示
「中格 = `#FDE68A`（amber-200）、左右格 = `#FEF3C7`（amber-100）」⇒ 是**设计高亮**（非取样噪声）。
处置：改用 `blockColors` 逐格给色（`_TelSkin` 已有 `pick(s.blockColors, i, …)` 能力，**无新字段**）。

**本套复验通过**：canvas/card/pane/rail/会话卡 Δ0；页头底 Δ3 / 聊天栏底 Δ10 / 输入 pill Δ3 / 模型键 Δ1；
遥测容器底 Δ1；日志块（浅琥珀 `codeBg` + 深字）与稿一致；F-19/F-21/F-22/F-24 一致。

**11 遗留**：① 聊天栏 pane 底（稿 `#FFFFFF` vs 机 `#FAF8F5`，Δ10）—— 与 10 的 Δ7 同源的**跨主题共享映射**；
② 浅色 `codeBg` 主题（04/08/11/13）的 **markdown 语法预设**仍为 `vsDark`：需「带代码块的会话」才能复现
⇒ **UNKNOWN**（本轮已确认引擎日志块与稿一致）；③ 分组表头（已拍板保留）；④ 入参条（已实现未验证）。

### 2026-10-09（二十期）— 逐套过第二轮 · 10 hero：Hero 卡三格叠加方向反了（F-29）（v1.1.68 / 180）

**用户指令**：「下一个10 hero」。

**修复（F-29）**：Hero 渐变卡内三格（RPC 延迟 / APP 内存 / MCP 生态）在真机比**卡面更亮**，稿里比**卡面更深**。

| 采样（归一化格内） | 稿 | 改前 v1.1.67 | 改后 v1.1.68 |
|---|---|---|---|
| 格1 / 格2 / 格3 | `#0D162B` / `#162961` / `#193C8E` | `#344161` / `#3D5496` / `#4169C9`（Δ54/53/59） | **`#0D162E` / `#162B67` / `#193D91`（Δ3/6/3）** |

根因：10 skin `cellBg: Colors.white.withValues(alpha: .14)`（白叠加）；稿逐格反推「卡面(格上方) vs 格内」
得**黑叠加 α ≈ 0.31/0.22/0.21（均值 .25）**⇒ 改 `Colors.black.withValues(alpha: .25)`。
**对照点**（卡顶带 `#152550` vs 机 `#182C62`）改前改后不变 ⇒ 只动三格。

**本套复验通过**：canvas/card/pane/rail/会话卡 Δ0；heroGradient / accent / 模型键 `#FF5722` Δ0；
**输入 pill = 画布色 = 稿 ✓**（v1.1.67 决定 1 在本套成立）；**工作区路径框 = `paneAlt` 逐字节 ✓**（F-24）；
危险色（F-19）/ 页头指标贴右（F-21）/ 自检块空态（F-22）一致。

**方法提醒（重要）**：本套首轮 `p3cmp` 的 engine 探针报出「日志块 Δ226 / 路径框 Δ212 / 遥测 Δ36–57」，
经**归一化比对 + 竖列扫描**核实——**前两个是纵向错位取错元素**（引擎/竖屏稿不含 rail，元素 y 不同），
遥测那三项则是**真缺陷**（= F-29）。判据见 LESSONS L28。

**10 遗留**：① 聊天栏 pane 底（稿 `#FFFFFF` vs 机 `#F8FAFC`，Δ7）——**跨主题共享映射**，登记待专门一轮；
② 分组表头（已拍板保留）；③ 入参条（已实现未验证）。

### 2026-10-09（十九期）— 遗留拍板落地：composer 按多数派 / 分组表头保留 / 入参条实现 / F-24 复测结案（v1.1.67 / 179）

**用户指令**：「1按多数派改;2留;3先实现，如果无法产出再说;4复测;5手机等平板完成后再说」。

**决定 1（composer 底色 · 按多数派）**：`chat.dart` 输入 pill `t.bgInput → t.bg`（画布色）。
真机 6 套抽检：09 `#000000`✓、07 Δ1、08 ✓、21 ✓、22 ✓；**05 Δ15**（其稿为白色，属少数派）= 按多数派的已知代价。
**FACT**：composer 的 `TextField` 显式 `filled: false`（`chat.dart:797`）⇒ 改 pill 容器色即可，不会被 Material 主题的
`fillColor: t.bgInput` 覆盖（`theme.dart:215` 未动）。

**决定 2（分组表头）**：**保留**，不改代码；台账与交付记录标注为已决策项，后续过套不再重开。

**决定 3（工具卡「入参」条 · 先实现）**：`chat.dart` 入参行 `official ? t.codeBg : null` → **全主题 `t.codeBg`**，
文字按 codeBg 亮度自适应。稿 8 套审计：06/07/08/09/21 逐字节 = 各套 codeBg，05/12 Δ5–7，22 例外（Δ34，待 22 过套复核）。
**未产出 MCP 工具卡 ⇒ 本条未验证**（渲染条件 `p.mcp || official`，非官方主题只有 MCP 调用才渲染；官方主题走同一分支
无法证伪/证实改动）——判据与取证路径写入交付记录 §5。

**决定 4（F-24 跨主题 · 复测结案）**：竖列扫描（x=300dp，y 660..820 找 30dp 连续同色段）显示
**paneAlt 逐字节命中 7/10 套**（07/08/12/16/17/19/20），06 Δ10、18 Δ12、21 偏 soft ⇒ **无需按套定值**。
原「12/17/21 不符」是**固定行采样落在卡面上**造成的假缺陷 —— 教训升级为 **LESSONS L28**
（跨主题取色必须先定位元素；段长作自检；结论"N 套全不符"时抽 1–2 套放大反查）。

**决定 5（手机侧）**：等平板完成后再验，本轮不做。

**闸门**：`dart analyze` 0 问题；逻辑测试 27/27；双 flavor 前台构建（58.2s / 45.3s）覆盖 `releases/`；
装机 `versionName=1.1.67 / versionCode=179`。

### 2026-10-09（十八期）— 逐套过第二轮 · 09 oled：卡片面板值错 + 深色主题搜索框映射错（v1.1.66 / 178）

**用户指令**：「继续08」之后 —— 「按照 AGENTS.md 回答，继续下个方案」（= 09）。

**新增方法（本轮）**：① **跨主题令牌审计**（同一元素在 10–12 套稿里采样，再对令牌矩阵取「最接近者」统计）
—— 本轮两个结论都由它支撑（F-28：搜索框 ≠ canvas；composer 口径分裂故不改）；② **避坑**：切主题后**必须
先回目标页面**再抓图（首次抽检忘了 `rail_tap('聊天')`，抓到的是设置页，采样值全部无效）。

**修复**：

1. **F-26 卡片面板几乎看不见**：09 spec `card: #05080A`（与 `pane` 同值）在纯黑画布上等于隐形；
   稿逐点采样（引擎运行中卡 / KPI 卡 / 已加载卡 / 工作区路径框 / 遥测条 / 选中会话卡）**全部 `#101014`**
   ⇒ `card: 0xFF101014`。真机 `#06080A` → **`#101014`**。
2. **F-28 深色主题搜索框画成画布色**（跨主题）：`fieldBg => dark ? bg : bgRaised`，而稿 10 套审计
   搜索框底 **8 套 = `card`（Δ0）**、09/18 = `paneAlt`（Δ2/Δ3）、**无一套是 canvas**
   ⇒ 统一 `fieldBg => bgRaised`（浅色主题行为不变）。真机 09 `#000000` → **`#101014`**；
   跨主题抽检 **22 `#1E1E1E` ✓ / 14 `#161B22` ✓ / 17 `#201035` ✓**（与稿逐字节相同）。

**09 遗留**：① composer 底色口径分裂（canvas 7 套 / input 3 套 / card 1 套）⇒ 不臆改，待逐套定；
② 会话栏分组表头（06/07/08/09 四套稿均无）⇒ **待拍板**；③ 工具卡「入参」条（需 MCP 端点）。

**闸门**：`dart analyze` 0 问题；逻辑测试 27/27；双 flavor 前台构建（61.0s / 43.6s）覆盖 `releases/`；
装机 `versionName=1.1.66 / versionCode=178`；实机逐点取色 + 跨主题抽检通过。

### 2026-10-09（十七期）— 逐套过第二轮 · 08 softui：三处中性面令牌误用（F-23/F-24/F-25）（v1.1.65 / 177）

**用户指令**：「继续08」。

**新增工具**：`tools/norm_pair.py` —— **engine / portrait 归一化比对**（这两类稿不含 rail，真机内容列
1156dp / 730dp 需先归一化到 1280 / 854 再比；分区色差只对页面上部有效，下部按**逐元素**裁切比对）。

**修复（三处同根因族：把 accent-soft（`soft`）当成了中性面）**：

1. **F-23 遥测三块与画布同色**：08 skin 用 `bgRaised`，而本套 `card == canvas == #EDF1F7`
   ⇒ 三块只剩阴影；稿遥测条实底 **`#E2E8F0`** ≈ 本套 `pane` `#E4E9F2`（Δ2）⇒ 改 `t.bgSide`。
   真机 `#EDF1F7` → **`#E4E9F2`**。
2. **F-24 工作区路径框变粉**：`_workdirCard` 用 `t.bgSoft` = 本套 `soft` `#FDE2E4`；
   稿该框 = **`#DBE1EC`** = 本套 `paneAlt`（05/06/07/08/16 五套实测均 ≈ paneAlt）⇒ 改 `t.bgPanel`。
   真机 `#FEE2E4`(96%) → **`#DBE1EC`(96%)**（与稿逐字节相同）。
3. **F-25 输入区「＋」圆钮变粉**：`_circleButton` 中性态同样用 `t.bgSoft`；稿 **9 套审计**
   （05–08/12/16/17/21/22）该圆为中性面 —— canvas Δ0 于 07/12/16/21/22、card Δ0 于 05/08，
   **从不是 accent-soft** ⇒ 中性态改 `t.bg`（画布色）。真机 `#FEE2E4` → **`#EDF1F7`** = 稿。

**08 复验通过**：日志块 `#D7E3FC` Δ0（F-15）、canvas/rail/pane/卡 Δ0、输入区 Δ5、
危险色（F-19）、指标贴右框（F-21）、自检块空态（F-22）。

**08 遗留**：① 会话栏分组表头「工作区 · <cwd>」稿中不存在（06/07/08 一致）⇒ **待拍板**；
② **F-24 跨主题影响**：12/17/21 的稿该框并非 paneAlt（12 = 卡白、17 = 深底、21 ≈ soft）
⇒ 过这三套时**必须复核**；③ 工具卡「入参」条（需 MCP 端点复现）。

**闸门**：`dart analyze` 0 问题；双 flavor 前台构建（57.4s / 46.9s）覆盖 `releases/`；
装机 `versionName=1.1.65 / versionCode=177`；实机逐项取色复验通过。

### 2026-10-09（十六期）— 逐套过第二轮 · 07 dimensional：自检块空态实底（F-22）（v1.1.64 / 176）

**用户指令**：「继续下一个设计主题」（07）。

**新增通用工具**（`_scratch/scheme-sweep-2026-10-08/tools/`）：
- `p3cmp.py`：**通用 P3 纠对比色**（真机图 P3→sRGB 后与稿比；可 import 复用 `p3_to_srgb`）；
- `region_metrics.py`：P3 纠正后的分区色差（固定状态栏偏移，避免 engine/portrait 地标对齐失败）。

**修复（F-22）**：引擎页「内嵌引擎自检」提示行原**无条件**套 `codeBg` 实底容器 ⇒ 07 下是一整条蓝块。
稿（06/07/21 三套 portrait 逐行采样 y 855–883 = 全 `#FFFFFF`、无填充无边框；彩色实底只在引擎日志块
y 559–633）⇒ **空态改纯文本**（`t.text2`），有自检输出时仍用 codeBg 容器（+ F-20 的亮度自适应文字）。
真机复验：该区主色 **`#2463EB` 56% → `#FFFFFF` 47%**（稿 = 卡面白）。

**顺带澄清（首轮误记，已回源纠正）**：07 的「输入区底 Δ32」「模型键 Δ39」是**取色假缺陷** ——
输入区取样落在渐变边、模型键取样压在白字上；换到平坦处 + **P3 纠正**后为 **Δ0–1**。
本轮另复验通过 **F-21**（页头指标贴右框：真机 19.2dp / 稿 19.0dp）与 **F-19**（危险色位置）。

**07 遗留（如实，未改）**：① 会话栏分组表头「工作区 · <cwd>」稿中不存在（06/07/21 该区空白）
⇒ **删/留待拍板**；② 工作区路径框底色稿 05/07/08/16 = `paneAlt`（逐字节），06/12/17/21 各有出入 ⇒ 暂不动；
③ 非官方主题工具卡「入参」条无底色（需 MCP 端点复现）；④ 稿的「计划/思考蓝块」未能复现 ⇒ UNKNOWN。

**闸门**：`dart analyze` 0 问题；双 flavor 前台构建（53.9s / 45.0s）覆盖 `releases/`；装机
`versionName=1.1.64 / versionCode=176`；实机复验通过。

### 2026-10-09（十五期）— 页头指标贴紧聊天框最右侧（F-21，用户报修 + 全主题）（v1.1.63 / 175）

**用户指令**（附绿色圈注截图）：「三个功能按钮，应该按顺序，贴紧聊天框最右侧排列」+「应用到所有设计主题里」。
（指页头第 2 行右侧的 `上下文 0%` / `$0.00` / `5 条` 三颗胶囊。）

**根因（两层，逐层回源）**：

1. 指标组 = `Flexible(flex:3, child: Row(mainAxisSize: MainAxisSize.min, mainAxisAlignment: end))`
   —— **`MainAxisAlignment.end` 在 `MainAxisSize.min` 下是空操作**：容器收缩到内容宽度，没有余量可分。
2. 加上 `Align(centerRight)` 后仍差 43dp —— **另一组 `Flexible(flex:4)`（模型键 + 思考键）**的内容窄于
   自己分到的份额，而 `Flexible` 是 **loose** ⇒ 它按内容宽度占位，**剩余份额留在行尾**
   （Row 默认 `mainAxisAlignment.start`）⇒ 后面那一组**永远贴不到右框**。

**修复**（`app/lib/ui/chat.dart` 页头第 2 行，**共享组件 ⇒ 无需逐主题改**）：两组都改
**`Expanded`（`FlexFit.tight`）**，使份额之和 = 行宽；指标组内容用 `Align(centerRight)` 靠右。

**量化复验（真机，DPR 2.5；聊天栏右框 = 982.8dp）**：

| 状态 | 第 2 行最右元素右缘 | 距聊天栏右框 |
|---|---|---|
| 改前 v1.1.61 | 855.6dp | **127.2dp** |
| 中间版 v1.1.62（只有 Align、份额仍 loose） | 926.0dp | 56.8dp |
| **改后 v1.1.63** | **963.6dp** | **19.2dp** |
| **稿 RENDER（06 flat）** | 951.0dp（右框 970.0dp） | **19.0dp** ✅ |
| 改后 v1.1.63 · **21 pipoc**（跨主题抽验） | 963.6dp | **19.2dp** ✅ |

**闸门**：`dart analyze` **0 问题**；逻辑测试 **27/27**；双 flavor 前台构建（51.7s / 47.9s）并覆盖
`releases/`（sha256 与 v1.1.62 均不同）；装机 `versionName=1.1.63 / versionCode=175`；实机复验 06 / 21 两套一致。
⚠️ 同日 **v1.1.62（174）为中间产物**（只右对齐、未除份额余量，间距仍 56.8dp）⇒ 升版重建，其 APK 已删。

### 2026-10-08（十四期）— 逐套过第二轮 · 06 flat：三处设计元素缺陷 + P3 取色假缺陷（v1.1.61 / 173）

**用户指令**：「继续，可以开始 06 了」。

**新增工具**（`_scratch/scheme-sweep-2026-10-08/tools/`）：`pass_r2.py`（单套第二轮抓图：语义反查切主题
→ 横屏 4pane/engine → 竖屏）、`review_r2.py`（R1–R4 落 `review-<phase>/`，保留历史轮次）、
`recap_top.py`（抓「滚到顶」的引擎页，修上一轮抓图带滚动偏移的比对错位）；`cmp.py` 支持 `SWEEP_PHASE`。

**修复（逐条回源）**：

1. **F-18 codeBg 值不符**（06）：稿的引擎日志实底横条采样 = **强调蓝 `#1E88E5`**（白字），
   实现是深板岩 `#1E293B` —— F-15 只补了「缺失 codeBg」的 6 套，06 属「值不符」漏网。
   ⇒ `codeBg: #1E88E5` / `codeHead: #1D4ED8`（与 07 同一模式：head = accentStrong）。
   真机复验：日志块主色 = P3 `#4286DE` = sRGB `#1E88E5` **逐字节命中**。
2. **F-19 危险色挂错按钮**：引擎页「强制重启」`danger: true`（稿中性）、右栏「停止引擎」未标（稿**红**）。
   跨套审计 01/06/07/12/16/21 六套 4pane **一致** ⇒ 对调。量化：引擎页按钮区红占比 0.0148→**0.0000**
   （稿 0.0006）；右栏按钮栈 0.0000→**0.0099**（稿 0.0060）。
3. **F-20 彩色 codeBg 的文字未自适应**（F-18 的连带面）：F-18 落地后**真机实测**工具卡展开输出
   「深灰字压蓝底」几乎不可读 ⇒ 把 F-15 为引擎日志加的那条规则（`codeBg.computeLuminance() < 0.5`）
   推广到 4 处：`chat.dart`（`_toolLine` 展开输出 + `PiCodeBlock` markdown 代码块）、
   `engine_page.dart`（内嵌自检块）、`mcp_page.dart`（CLI 原文/日志两处）。复验：蓝底白字可读。

**方法学新事实（FACT，逐字节）**：**真机截图是 Display P3，不是 sRGB**。sRGB→P3 换算可复现真机像素：
accent `#1E88E5→#4286DE`、ok `#43A047→#5D9E52`、error `#E53935→#D3483E`、codeBg `#1E293B→#20293A`
全部命中；中性色不变 ⇒ **直接拿真机像素比色会给所有饱和色制造假缺陷**（首轮 06「遥测块 Δ36/26/18」即假）。
正确做法：真机图先 P3→sRGB 再比（`_scratch/ui-plan-06-2026-10-08/p3_probe.py`）。已写入
[MEMORY.md](MEMORY.md) 验证环境事实 + [LESSONS.md](LESSONS.md) L27 + 台账判据表 S5。

**闸门**：`dart analyze` **0 问题**；逻辑测试 **27/27**；双 flavor 前台构建（34.6s / 31.2s）并覆盖
`releases/`（sha256 与 v1.1.60/v1.1.59 均不同）；源码冻结校验 6 文件 drift=0；
装机 `versionName=1.1.61 / versionCode=173`；实机复验四项全过（日志块/自检块蓝底白字、展开输出可读、
引擎页三键中性、右栏停止引擎红）。
⚠️ 同日 **v1.1.60（172）为中间产物**（验 F-18/F-19 时发现 F-20）⇒ 升版重建，其 APK 已从 `releases/` 删除。

### 2026-10-08（十三期）— 05 巨型 RPC 值字形修正：从「字距」到「字形 + 单位层级」（v1.1.59 / 171）

**用户指令**：「把 UI 方案实现的第五个的问题解决，目前 RPC 延迟栏目的数字 `0.56 ms` 字体还是扁的」。

**根因（逐字形量测，回源到稿）**：F-12 把字距按字号等比缩放，但五号方案的巨型值仍走
`piTitle` ⇒ **Syne**（05 的 `titleFont`）；`fontWeight: w800` 落到 **Syne ExtraBold** —— 该字体的
数字/小写是超宽字形。真机与稿逐字形宽高比（**FACT**）：

| 量（真机像素，DPR 2.5） | 稿 | 改前 v1.1.58 | 改后 v1.1.59 |
|---|---|---|---|
| 数字宽高比 | 0.61–0.72 | **1.32–1.79** | **0.75–0.83** |
| 数字高度 | 18dp（45px） | 34/43/44px（Syne 数字**不等高**） | 47px 一律等高（18.8dp） |
| 单位 `ms` | **小号字尾**：x 高 7dp / 宽 16dp | 与数字**同号**：`m` = 101×33px、`ms` 合计 154px | x 高 19px、合计 ≈48px |
| 单位 x 高 / 数字高 | **0.389** | 0.62 | **0.404** |

**尺子为什么可信**：平板 `wm size` 3200×2136、`wm density` **400**（DPR 2.5）⇒ 逻辑视口 **1280×854**，
与官方稿 canvas **完全一致**，**1 稿像素 = 1dp**（已写入 [MEMORY.md](MEMORY.md) 验证环境事实）。

**修复**（`app/lib/ui/theme_signature.dart` · `_telExaggeratedBody`，单方法）：
巨型值改 `Text.rich` —— 数字用 **05 的 body 族 `Inter` w800**（数字宽高比 0.66–0.70，与稿差分 ≤4%），
单位 `ms` 缩到 **×0.53**（Inter x 高/数字高 = 0.555/0.75 ⇒ 0.39 ≈ 稿），两段在 `TextSpan` 内天然基线对齐；
删掉 Syne 专用等比字距补丁。字号（宽 26dp / 窄 16dp）、内边距、卡片 chrome、其余两格文案**一律不动**。

**闸门**：`dart analyze` **0 问题**；逻辑测试 **27/27**；双 flavor 前台构建
（pipoc 101.6s / pipog 36.9s）并**覆盖 `releases/`**（sha256 与上一版均不同）；
装机 `versionName=1.1.59 / versionCode=171`；实机复验见 `_scratch/ui-plan-05-2026-10-08/FINAL-before-after.png`。

**方法学副产品（工具坑，已登记 LESSONS）**：`Inter-VF.ttf` 有**两根轴**（`Optical size`, `Weight`），
PIL `set_variation_by_axes([800])` 会把 800 写进**第一根轴**（opsz）⇒ 标定出来的是 w400。
按轴序传 `[opsz, wght]` 才是真值 —— 首轮「候选字体标定」结论整体错位就出在这里。

### 2026-10-08（十二期）— 逐套过（从 05 起）第二轮：用户报修 + 一整类 `codeBg` 缺陷（v1.1.58 / 170）

**用户指令**：「现在开始一个方案一个方案过，从第五方案开始」→ 随后三条实测报修：
① 05「老地方」RPC 延迟 `132ms` **扁得看不出是什么**；② **所有方案**聊天页「聊天框上方」的
上下文% / 消耗金额 / 条数**应紧贴右框**；③ **07 色彩很多地方不对**，且**签名标签栏文字应居中**。

**比对基线纠正（本轮最重要的方法学发现）**：平板 `settings get system font_scale` = **1.25**，
而设计稿按 **1.0** 出图 ⇒ 真机所有文字比稿大 25%，制造出「模型键被省略」「标题偏大」等
**假缺陷**（首轮据此误改了页头字号与键内字号，已回退）。**比对前必须钉 `font_scale = 1.0`**，
并写入 [MEMORY.md](MEMORY.md) §「验证环境事实」。

**修复（逐条 + 回源根因）**：

1. **F-12 05 巨型值被压扁**：`_telExaggerated` 用 `piTitle`，把 05 的 `titleLetterSpacing = -2.5`
   （为 **72–96pt 巨排**定的字距）直接套到 26dp 字号 ⇒ 字形挤成一团。改为**字距按字号等比**
   （`-2.5 × size/72` → 26dp 时 -0.9），并加 `maxLines:1 / softWrap:false`。
2. **F-13 指标未紧贴右框**：页头内边距沿用 `msgPadH = 24dp`；稿实测**左 ≈16dp / 右 ≈10dp**
   （模型键左端 361dp、指标右端 965dp，聊天栏 345..975dp）⇒ 页头单独用 14dp。
3. **F-14 模型键仍省略**（长 provider `opencode-go · deepseek-v4-pro`）：固定上限治不了字体差异
   ⇒ `PiChip` 文本改 `FittedBox(fit: scaleDown)`，**放不下缩字号、绝不丢字**（「逐个文字」优先）。
4. **F-15 07 色彩多处不对 = 一整类缺陷**：`codeBg`（引擎日志/代码块底色）在 **04/07/08/10/11/13
   六套缺失**，令牌层对浅色主题的兜底是**深色 `#262624`** ⇒ 日志块渲染成黑块；**16 memphis**
   的值（`#1F1F1F`）与稿不符。**逐套按稿采样**（`renders/<id>_tablet_wide_engine.png`
   y≈590–610 的实底横条）写回：04 `#FFDE59`、07 `#2563EB`、08 `#D7E3FC`、10 `#1D3884`（稿为渐变）、
   11 `#FEF3C7`、13 `#F1F5F9`、16 `#FFD166`；并让**日志文字按 codeBg 亮度自适应**（深底白字）。
5. **F-16 07 签名格居中**：`_skin('dimensional')` 补 `center: true`（稿三张白卡内标签/值/副行均居中）。

**闸门**：`dart analyze` **0 问题**；逻辑测试 **27/27**；pipoc v1.1.58 已装机并**实机复核**
（`34.8ms` 字形正常 / 模型键完整 / 指标贴右 / 07 日志块 = 强调蓝白字 / 07 三格居中）。
⚠️ **pipog 仍停 v1.1.54**，本轮收尾需同批重打双 flavor。

**新增/更新的工具**（`_scratch/scheme-sweep-2026-10-08/tools/`）：`review.py`（单套深度复核包 R1–R4）、
`textprobe.py`（稿内文字行高 → 字号反推）、`bands.py`/`panebands.py`（签名带成对拼图）、
`logbox_probe.py`（定位稿内实底横条取色）、`find_missing_codebg.py`。

### 2026-10-08（十一期）— 05–22 逐套设计方案像素级对齐（平板，v1.1.53 / 165）

**用户要求**：「检查 TODO，从第五套设计方案开始到最后一套，逐个功能按钮，逐个设计元素，逐个文字，逐页面，
截图检查比对设备和 `F:\workspace\pi-mobile\UI-Design-Gemini` 里的设计方案，要求像素级实现每个设计方案。
每个方案至少比对五遍。」

**开工前拍板（三问三答）**：① 设备范围 = **只做平板（先）**；② 「五遍」= **5 轮全页扫描，每轮一个焦点**；
③ 稿中演示值 = **保持真实数据（D20 不变）**。

**范围**：05 exaggerated → 22 pipog 共 **18 套** × 3 个平板视口（`tablet_wide_4pane` / `tablet_wide_engine` /
`tablet_portrait`），每套 R1 结构 / R2 按钮 / R3 文字 / R4 令牌 / R5 回归。

**工具链**（`_scratch/scheme-sweep-2026-10-08/tools/`）：`pi.py`（adb 封装 + 令牌解析）｜`pick.py`（主题选择器驱动，
**语义反查**）｜`sweep.py`（逐套切主题 + 三视口抓图，pre/post 两阶段）｜`cmp.py`（状态栏对齐 + 分区 Δ）｜
`sheet.py`（复核单）｜`bands.py` / `panebands.py`（签名带成对拼图）｜`audit.py`（渲染侧令牌审计）｜
`textprobe.py`（稿内文字行高 → 字号反推）。

**修复的真实缺陷 8 项**（逐条见 [pipocket/releases/VERSIONS-v1.1.53.md](pipocket/releases/VERSIONS-v1.1.53.md) §5）：

1. 05–20 签名组件**内容**与稿不符（通用 tile ↔ 稿的三列遥测 `RPC 延迟 / APP 内存 / MCP 生态`）
   ⇒ 重写为 `_TelSkin` 参数化皮肤 + `_renderSkin` 渲染器 + 05/12/14/17/20 五个专用 builder；
2. 21/22 签名**结构**同样不符（hero 大卡 + 两块 ↔ 卡片 + 徽章 + 三格）；
3. **帧率语义错误**：`PiFps` 用 `FrameTiming.totalSpan` 取倒数（单帧工作量的倒数）⇒ 真机显示
   `1299.4 帧/秒`；改为**相邻帧 `vsyncStart` 间隔**的倒数 ⇒ 实测 `90.1 帧/s`；
4. **字号偏大 36%**：稿实测（08/13/07/21 四套一致）标签 ≈9dp / 值 ≈12.5dp / 副行 ≈8.5dp，实现为 9.5 / 17 / 9；
5. 平板模型键被截断（`● deepseek · …`）⇒ 限宽 150 → 200dp（稿为完整 `● deepseek · deepseek-v4-pro ▾`）；
6. **窄槽真实值被省略**：四栏引擎栏 ≈300dp 三格显示 `431…` / `30…`（06/07/08/13/16/19）
   ⇒ 窄槽去表情 + 字号降档 + 收紧内边距（真实值比稿的演示值长）；
7. 18 极光容器把 `alt1/alt2` 原色直接铺底 ⇒ **整块过曝**，改「深空底 + 微光」；
8. 20 拟物 VU 画成圆弧指针 ⇒ 按稿改**横向刻度条**（轨道 + 刻度 + 红色读数条）。

**闸门**：`dart analyze` **0 问题**；逻辑测试 **27/27**；双 flavor 前台镜像构建 → 三校验（输出匹配 `Built build`、
v1.1.53 哈希 ≠ v1.1.52 ≠ v1.1.51）→ 覆盖 `releases/`；平板覆盖安装并 `dumpsys` 复核 `versionName=1.1.53`。

**如实登记的不可比因素**：`*_tablet_wide_engine.png` 与 `*_tablet_portrait.png` 两类稿**不含 rail、按满屏宽度排版**
（真机页面在 rail 右侧内容列：横屏 1156dp / 竖屏 730dp）⇒ 这两类按**归一化元素比对**，不做逐像素恒等断言；
`*_tablet_wide_4pane.png` 与真机同为含 rail 的四栏 ⇒ 可 1:1 比对（栏位边界 Δ≤2dp）。

**残余（登记 [TODO.md](TODO.md) A19）**：手机侧未做（用户拍板先平板）｜15/18 的 canvas 稿为插图渐变（spec 单色近似 Δ≈5）｜
`TOKEN-AUDIT.txt` 51 项「未命中」待逐条定性｜引擎页「保活与自愈」多出的 `httpIdleTimeoutMs` 行属有意增补。

### 2026-10-08（九期）— 修「聊天输入框未贴底」（v1.1.21 / 133）
- **用户实测**：「聊天页面的聊天框压根没对齐底部」。对照 `pipoc_tablet_wide_4pane.png` 确认属实
  （真机输入框下方多出 ≈ 一个系统导航条高度的空白）。
- **根因**：底部让位**被算了两遍**——v1.1.18 在 `main.dart` 加了全局
  `Padding(bottom: viewPadding.bottom)`，而聊天页输入区自身还套着一层 `SafeArea`
  （默认再消费一次 `MediaQuery.padding.bottom`）。
- **修复**：输入区那层改 `SafeArea(top: false, bottom: false, …)`，让位只保留全局一处；
  引擎页/设置页无嵌套 `SafeArea`，不受影响。
- **验证**：`_scratch/pixel-2026-10-08/composer_gap_fixed.png`（上=渲染图，下=真机）——
  输入框与提示行之下只剩系统导航条。
- **交付**：pipoc 72,180,578 B sha256 `4d9980ff…1388`；pipog 72,168,706 B sha256 `2c549e05…b5a0`；
  两机已安装；闸门 analyze 0 / 逻辑测试 27/27。

### 2026-10-08（八期）— PiPoC 方案像素级对齐（v1.1.20 / 132）
用户要求「像素级复刻」，并以 PiPoC（21）为样例逐处批注；本轮**逐条对照官方渲染图**
（`pipoc_tablet_wide_4pane.png` / `pipoc_tablet_wide_engine.png` / `pipoc_tablet_portrait.png`）整改：

1. **设置页 / 引擎页 / 聊天右栏的顶部签名槽**：由「CHAPTER 01 章节卡」改为官方方案专属的
   **遥测三格条**——标题行 `PiPoC 遥测` + 右上 `3 智能体活跃`，三格 = `RPC 延迟 / APP 内存 / MCP 生态`。
   未复刻渲染图的演示值，改用**真实测量**：RPC 往返（`Stopwatch` 实测，388–849ms）、
   进程 RSS（`ProcessInfo.currentRss`，354–358MB）、MCP 活跃/配置数（本机 `—`）。
2. **芯片配色**：`MCP 服务 ×N` = 强调色实底 + 白字（为 0 不渲染）；`信任已开启` 移到卡片标题行右侧；
   计数类芯片保持浅底描边。
3. **引擎栏「运行时」行**：单行 + 值右对齐（`maxLines:1 / softWrap:false`），修掉「前台服务 · 白名单 ✓」
   与「退避 1s/2s/4s ×3」被折成两行的问题。
4. **输入区贴底**：底边距 14→4，`回到底部` 入口移到输入框上方 ⇒ 输入框/提示行之下再无元素。
5. **首行右侧**：团队键改「浅底描边胶囊 + 强调色方块计数徽标」（`👥 智能体团队 [3]`），复制图标改
   `file_copy_outlined`（对齐稿中双页图形）。
6. **rail**：图标装入**圆角方块**（选中 = 主题浅底方块 + 主题色图标/文字）。
7. **设置导航**：`MCP 协议生态` 增加 `NEW` 强调徽标 + `(1.0.4)` 版本副行。

- **交付**：v1.1.19/131 为中间构建（随后继续修 RPC 数值溢出与芯片位置，产物删除），最终 **v1.1.20/132**：
  pipoc 72,180,558 B sha256 `7e384c34…7278`；pipog 72,168,686 B sha256 `8d38661f…e5d8`；平板+手机已安装。
- **闸门**：`dart analyze` 0 问题；逻辑测试 27/27。
- **口径（D20 不变）**：设计稿演示遥测（0.18ms / 68MB / 28 次）**不落实现**；如需一致须用户明确授权。
- **仍未覆盖**：220 张渲染图未逐张比对；OAuth 真实端点未验；`MCP 服务 ×2` 芯片因本机 0 个服务而不显示。

### 2026-10-08（七期）— 用户实测四类 UI 问题修复（v1.1.18 / 130）
用户带批注截图反馈四类问题（截图是 v1.1.12 的，用于指明区域），逐条处理：

1. **红圈｜底部按钮被平板导航条彻底挡住、拖不到底** ⇒ 根因 `main.dart` body 用了
   `SafeArea(bottom: false)`，页面内容画到系统导航条下面。改为背景仍全屏铺满、**内容让出
   `MediaQuery.viewPadding.bottom`** ⇒ 会话右栏四按钮（连通性自检/导出 HTML/诊断包/**停止引擎**）
   与引擎页、设置页底部全部可点（证据 `_scratch/ui-fix-2026-10-08/04_pane_bottom.png`）。
2. **黄圈｜当前会话缺少设计稿同款突出显示** ⇒ 会话列表由「透明行」改为**卡片**：当前会话 =
   主题软强调底 + 强调描边 + **左侧 5px 强调条** + 加粗标题 + 卡片内「工作区 · <cwd>」行
   （对照 `bento_tablet_wide_4pane.png` 裁切 `render_sessions.png` 实现）。
3. **绿圈｜聊天页该区域「完全错误」** ⇒ 对照 `render_enginepane.png`：设计为「运行时 / 已加载(含
   `MCP 节点 ×N`) / 工作区 / **签名条** / 四按钮」；v1.1.12 截图里的主题身份板（PiPoC 暖白典雅 + 色板 +
   pi版本/Node/工具/上次自检）**已于 v1.1.15 删除**，本版真机确认现网即签名条（不是身份板）。
4. **表头数据条** ⇒ 引擎页 v1.1.15 已有；本版把**设置页**签名条从「仅手机」放开到**所有宽度**
   （平板设置页顶部现显示 `CHAPTER 01 · RUNTIME` + 会话数，数据真实）。
5. **紫圈｜图标未按主题深色处理** ⇒ 复核顶栏图标走 `PiIconButton → PiTokens.text2`（主题感知），
   浅色（PiPoC）与深色（PiPoG，实测 `09_header.png`：白标题 + 浅灰图标）**均可读，未能复现**；
   **以当前构建截图回问用户具体位置**（不猜、不假装修好），登记 TODO A14。

- **交付**：v1.1.17/129 为中间构建（会话配色继续调整后即被取代，产物删除），最终 **v1.1.18/130**：
  pipoc 72,176,630 B sha256 `c38110a2…25fb`；pipog 72,164,758 B sha256 `22b3cd26…f3bb`；两机已安装。
- **闸门**：`dart analyze` 0 问题；逻辑测试 27/27。
- **仍未覆盖**：紫圈问题待用户指认；220 张渲染图仍只走查 bento 全套 + 13/17 抽样；OAuth 真实端点未验。

### 2026-10-08（六期）— 18 种主题签名形态逐套真机扫描（验证，无代码改动）
- 用主题选择器把 `ui/theme_signature.dart` 的 **18 种形态逐套切到真机**，截引擎页首屏签名 KPI 条做对照图后逐张复核
  ⇒ **18 / 18 PASS**。新增确认 10 种：`swiss`(0 圆角+网格底) / `glass` / `brutal`(粗描边硬投影) / `giant` /
  `flat` / `elev` / `soft` / `oled`(真黑+磷光绿) / `glossy`(光泽药丸) / `memphis`(贴纸+斜纹 2×2)；
  同批确认 `hero`(渐变 Hero) / `kpi`(GROW 标签) / `dense`(等宽矩阵) / `mono`(绿点行)。
- **过程发现（坐标纪律）**：新增「MCP 协议生态」导航项后，**平板设置左导航列从 x≈300 移到 x≈500–900**，
  旧点按坐标落在空白区 ⇒ 平板扫描失败、改由手机完成；登记为经验（导航项增删后必须重新标定坐标）。
- 装置状态：手机已恢复 21 PiPoC；**平板选择器仍停留在应用内**（无副作用，其最终主题未确认）。
- 无代码改动 ⇒ 交付版本不变（仍 **v1.1.16 / 128**）；证据 `_scratch/signature-sweep/`（含 18 形态对照表）。
- **仍未覆盖**：220 张渲染图（bento 全套 + 13/17 抽样已走查）；OAuth 真实端点。

### 2026-10-08（五期）— 手机侧回归收尾 + 工具卡窄屏对齐（v1.1.16 / 128）
- **手机侧全量回归（此前最薄弱一环）**：引擎启动 ✅；完整工具调用（`echo phone-ok` → 工具卡 + 回执 + 回复）✅；
  **MCP UI 新增**（`phone-demo` / `/system/bin/sh` / direct → 卡片如实显示「连接失败」+ 原始 60s 超时错误）✅；
  **MCP UI 删除** → 空列表无残留 ✅。（前置：v1.1.15 已修手机旧资产 assetVersion 5 → 7。）
- **工具卡窄屏写法**：手机竖屏改 `0.0s ✓`（此前误用平板写法 `执行成功 · 0.0s ✓`）；平板保持后者。
- **多风格结构抽样**：`13-executive` / `17-vaporwave` 的 `tablet_wide_4pane` 与 bento 基准**结构一致**
  ⇒ 220 张渲染图的差异性质确认为「主题 chrome（令牌 + 特效 + 签名形态）」，无新增结构类型（剩余逐张比对登记 TODO A13）。
- **交付**：pipoc 72,176,534 B sha256 `87613e17…0363`；pipog 72,164,662 B sha256 `ae80b3f7…b048`；versionCode 128；两机均已安装。
- **闸门**：`dart analyze` 0 问题；逻辑测试 27/27。
- **仍未覆盖（如实）**：220 张渲染图仅走查 bento 10/10 + 13/17 抽样；18 形态实测 4 种；OAuth 真实端点未验。

### 2026-10-08（四期）— 设计稿组件级对齐第二期（v1.1.15 / 127）
- **方法**：把 `UI-Design-Gemini/renders/` 的 10 类视口（22 套风格 × 10 = 220 张）按 **bento 全套 10/10** 逐张比对，
  抽出可实施差异后整改；其余 21 套为同结构 + 各自签名形态（未逐张比对，登记 TODO A13）。
- **结构补齐**：① 引擎页首屏 + 会话右栏改为**该主题的签名 KPI 条**（含「标题/大值/副行」三行结构，
  如 `assetVersion 7`、`内置工具集`），替换原先与运行时卡重复的主题身份板；
  ② 平板四栏第 2 行指标改**带标签胶囊** `上下文 0% / $0.00 / 0 条`（手机竖屏保持 `0% · $0 · 0 条`）；
  ③ 工具卡徽标 `执行成功 · 0.0s ✓` + MCP 卡 `入参: {…}` 行；④ 会话栏右上角「＋ 新建」文字按钮。
- **真机缺陷修复**：
  1. `PiSignatureStrip` 的 `Row(crossAxisAlignment: stretch)` 在 ListView（高度无界）抛
     「infinite height」⇒ **release 整页空白**（引擎页中招）。去掉 stretch 后真机复验正常
     （截图 `_scratch/design-gap-2026-10-08/10_crop.png` / `11_pane.png`）。
  2. 手机 MCP 页按钮长期置灰：根因 = **手机资产仍是 assetVersion 5（v1.1.9 时代残留）**，`pi mcp list` 不返回；
     手机侧重装资产（5 → 内嵌 7）后恢复，「添加 Server」菜单可弹出。护栏（`runCli` kill + `Future.timeout`）保留。
- **交付**：v1.1.14/126 构建后即发现上述渲染缺陷 ⇒ **升版重建 v1.1.15/127**，删除被取代的 v1.1.14 产物
  （同版本两哈希会破坏「逐字节哈希」纪律）。pipoc 72,176,402 B sha256 `30904b04…0c3c`；
  pipog 72,164,530 B sha256 `9020f75e…39fc`；两机（平板 + 手机）均已覆盖安装。
- **闸门**：`dart analyze` 0 问题；逻辑测试 27/27。
- **仍未覆盖（如实）**：其余 21 套风格的 210 张渲染图未逐张比对；18 种签名形态实测 4 种；OAuth 真实端点未验。

### 2026-10-08（三期）— 设计稿组件级对齐第一期（v1.1.13 / 125）
- **触发**：用户指出「当前 UI 与设计方案对比存在大量错误问题」——**如实承认**：此前只做到「令牌级 + 签名特效」，
  把 `00-MASTER-INDEX` §2 的**组件级形态**（团队按键 / MCP 工具卡 / 引擎栏按钮组 / MCP 三页 / 14 组设置树 /
  每套主题的显著组件）当作「像素级还原不承诺」排除了，属**范围收缩的疏漏**，不是用户误解。
- **本版整改**（逐项对照设计稿与 `renders/*_phone_portrait_*.png`）：
  1. 顶栏两行：会话名 + 路径（手机也显示）+ `👥 智能体团队 (N)` + 复制 + ⋮；第二行指标 `上下文 x% · $y · n 条`；
     团队弹层 = **三个真实角色**（主调度 / 工具执行 / 自检探针，状态取自运行态）。
  2. 工具卡：`mcp__server__tool` → `[MCP] server · tool`；徽标 `耗时 ✓`；折叠态一行结果摘要。
  3. 引擎栏：已加载卡片加 **MCP 活跃节点 ×N**（配置快读 + 活跃惰性 CLI 探测）。
  4. MCP 三页：hub（卡片形态 + 状态徽标）/ drawer（底部抽屉 + 「保存并重启引擎生效」）/
     oauth（设备码大号展示 + 复制验证码 + **原生 `openUrl` 打开浏览器**，拉不起降级为复制链接）。
  5. 设置页：**手机竖屏同样两级树**（左导航 128dp + 右卡片），分组「MCP 协议生态」。
  6. **主题签名组件层**（`ui/theme_signature.dart`，18 形态 × 22 主题）：Win95 标题栏 / 动圈 VU 表头 /
     便当非对称模块 / 巨型排印 / 硬投影 / 磷光读数 / Hero 渐变 / 章节标头 / KPI 决策标签 / 等宽矩阵 /
     孟菲斯贴纸 / 光泽药丸 / 枕垫 / 分层 / 单色行 —— **数据全部真实，不编造遥测**。
- **真机验证（平板）**：顶栏两行 ✅；工具卡 `bash · {…} · 0.0s ✓` + 结果摘要 ✅；
  引擎栏签名板三种形态实测（01 便当 / 17 Win95 / 20 VU）✅；MCP hub + 菜单 + drawer ✅。
- **真机验证（手机 OPPO PMA110）**：顶栏两行 ✅；设置两级树 ✅；顶部签名模块（PiPoC CHAPTER 01）✅；MCP hub ✅。
  ⚠️ 手机端 MCP 页出现「CLI 未返回 ⇒ 按钮置灰」，本版已加**双层超时护栏**（见 `McpManager._run`），待复验。
- **闸门**：`dart analyze` 0 问题；逻辑测试 27/27；双 flavor 构建并覆盖 `releases/`
  （pipoc 72,177,950 B sha256 `fc40bc55…e842`；pipog 72,166,078 B sha256 `dbd53141…6f4e`；versionCode 125）。
- **仍未覆盖（如实，登记 TODO A13）**：`00-MASTER-INDEX` §3 的 **220 张渲染图未逐张比对**；
  其余 15 种签名形态未逐套截图；OAuth 真实端点未验；`*_tablet_portrait` / `*_phone_landscape` 两类视口未逐屏核对。

### 2026-10-08（二期）— ISSUE-079 引擎换代 1.0.4 + ISSUE-080 MCP UI 首版（v1.1.12 / 124）
- **ISSUE-079（pi 0.87.1 → 1.0.4，assetVersion 6 → 7）**：
  - 资产：`pi.tgz` **9,224,210 B** sha256 `b031b801…36c8b`；解包 **5,780 文件 / 45,162,991 B**；
    `engine_manifest.json` = `{"assetVersion": 7, "piVersion": "1.0.4"}`。裁剪口径 = bundle 引用闭包（剔
    `@esbuild`/`@types`/`*.map`/`*.md`/docs/test），保留 1.0.4 运行时依赖以避免供应商回归。
  - App 适配 2 处：`percentFromStats()`（1.0.4 移除 `contextSummary/contextUsage` 字段，改由
    `tokens.total / contextWindow` 折算）；`disposition == 'handled'` 不再死等 `agent_settled`（`_handledNoRun`）。
  - `models-store.json` 语义变化：1.0.4 起为 pi 自管用户级商店 ⇒ App 改 **write-if-missing**，出厂种子改 `{}`。
  - 本地 RPC 探针全绿（get_state/get_commands/models/thinking/session_stats/entries/fork_messages/new_session/set_*）；
    `switch_session.sessionPath` 与 `set_model{provider,modelId}` 参数形状实测兼容。
  - 真机（平板）：资产重装链路走通（横幅 → 已解压 N 文件 → 横幅消失）；**关于卡实时 `pi 1.0.4`**；
    prompt 往返（`ok104on104`）、**bash 工具卡 + 输出回执**、流式渲染 PASS。
- **ISSUE-080（MCP 管理 UI 首版，MCP 面由 1.0.4 内建 `pi mcp` 提供）**：
  - 新增 `lib/mcp_config.dart`（纯 Dart：`mcp list --json` 解析 / `mcp add` 参数构造 / OAuth URL 提取）、
    `lib/mcp_manager.dart`（接**一次性 CLI 通道**）、`lib/ui/mcp_page.dart`（列表 + 新增 stdio/HTTP + 删除 +
    登录复制 URL + 退出登录 + **项目级 `.pi/mcp.json` 只读** + CLI 原文）；设置页新增「MCP 服务器」组与导航项。
  - 真机 PASS：页面渲染、`pi mcp list --json` 退出码 0、**UI 新增**（`demo-ui`，卡片如实显示
    `codemode/全局/failed` + 原始错误）、**UI 删除**（回到空列表，无残留）。
  - 未验证（如实）：HTTP 新增与 OAuth 登录复制（离线无端点）；进程级「启停」（首版用 `exposure=hidden`；
    待 pi `/mcp` 命令通道，登记 TODO B11）。
- **交付 v1.1.12 / 124**：双 flavor 重建并覆盖 `releases/`——pipoc 72,139,034 B sha256 `5923c317…c404d`；
  pipog 72,127,158 B sha256 `56692bf2…95909`；签名 `450abf95…10b556`；体积 −3,122,168 B（引擎资产裁剪净减）。
- 闸门：`dart analyze` **0 问题**；逻辑测试 **27/27**（新增 `mcp_config_test`）。
- 未做：手机侧复验（用户要求延后）；compact 回执 / 图片附件 / codemode 未在 1.0.4 复测。

### 2026-10-08 — UI-Design-Gemini 22 套主题实装（运行时可切换）
- 用户拍板：22 套主题做成**运行时可切换**；底层保持 Dart（否决 C/C++/C# 减负方案，见 [DECISIONS.md](DECISIONS.md) D18）；
  深度=令牌 + 组件特效 + 页面结构改版；**MCP UI（ISSUE-080）受 ISSUE-079 阻塞，本轮不建死 UI**。
- 新增 `app/lib/ui/theme_specs.dart`（22 套纯 Dart 规格，来源 22 篇主题文档 + 主索引 + 画廊 CSS）、
  `ui/theme_picker.dart`（22 套分组选择器 + 官方双亮度）、`ui/theme_effects.dart`（渐变/纹理背景、磨砂面板、主题签名板）。
- `ui/tokens.dart` 升级 v3：`PiTokens` 由规格投影 + 语义槽位；`theme.dart` 改 `theme.id` 并迁移旧
  `theme.style`（warm→21 PiPoC / cool→22 PiPoG）；固定亮度主题忽略亮度档。
- 页面结构：聊天页两行标头（指标并入第 2 行、**移除输入框上方统计条**）；引擎栏工作区卡与按钮之间加主题签名板；
  会话栏保持纯会话索引；设置页外观入口改 22 套选择器。`isWarm/PiStyle` 二分清零。
- 闸门：`dart analyze` **0 问题**；逻辑测试 **26/26**（新增 `theme_specs_test` 26 断言）。
- **字体资产（用户拍板允许）**：11 族 OFL 字体入库（Plus Jakarta Sans / Inter / Space Grotesk / Orbitron / Syne /
  Outfit / Manrope / Cinzel / Newsreader / Righteous / VT323 / IBM Plex Mono），中文走 Noto fallback；
  许可 `app/assets/fonts/OFL-*.txt`；APK 70.4MB → **71.8MB**（+1.4MB 压缩后净增）。
- **交付 v1.1.11 / 123（C7 已执行）**：版本三处同步（`pubspec.yaml` / `app_version.dart`），双 flavor 重打并**覆盖 `releases/`**——
  pipoc 75,261,202 B sha256 `358de7ce…33ee`；pipog 75,249,322 B sha256 `af429147…cdab`；
  签名 `450abf95…10b556`（同证书）；交付记录 [pipocket/releases/VERSIONS-v1.1.11.md](pipocket/releases/VERSIONS-v1.1.11.md)。
- **真机（Xiaomi Pad 7S Pro，A11 逐套检验）**：22 套主题逐套切换 + 截图 22 张，3 张签名板拼图 + 1 张 22 宫格总览逐张复核
  （身份/编号逐一对上、无溢出错位）；pipog 官方深色 22 DARK 生效；证据 `_scratch/theme-verify-2026-10-08/`。
- 未做/延后：**MCP UI（ISSUE-080，阻塞 ISSUE-079）**；**手机侧复验按用户要求延后**；
  逐主题像素级还原不承诺（按令牌级 + 签名特效验收，残余 [TODO.md](TODO.md) A11）。

### 2026-10-06 — A1/A2 落地（代码级）：出厂默认模型留空 + 老设备一次性迁移
- 用户拍板（回答 C1）：「**不用设置默认模型，默认为空就好**」——同时解决 ISSUE-074/A2。
- `pipocket` 提交 **`d01afaa`**（5 文件）：`assets/engine/settings.json` 删 `defaultProvider`/`defaultModel`；
  `settings_page.dart` 空态文案「未设置 · 由引擎按可用凭证自动选择」+ 手输示例换真实 id `deepseek/deepseek-v4-pro`；
  `settings_merge.dart` 新增 `isLegacyFactoryDefault()`（仅两键逐字命中旧出厂对才算）；
  `engine_setup.dart` `_ensurePiHome` 对已存在 `settings.json` 做一次性迁移（用户改过不动）；
  新增 `test/logic/settings_migrate_test.dart`（10 断言）。
- 闸门：`dart analyze` 0 问题；逻辑测试 **25/25**（基线 24 + 新增 1）。**真机未验证**（随下一版 APK）。
- 副产品（回源实测）：**410 根因随 ISSUE-079 换代消除** —— 0.87.1 资产表 `opencode-go: kimi-k2.6`；
  npm 取 `@earendil-works/pi-coding-agent@1.0.4` tarball（7,487,637 B，实测）
  `dist/core/model-resolver.js:40` = `"opencode-go": "kimi-k3"`。
- 发现（待处理）：ISSUE-079/080 引用的「`RESEARCH.md` §6 R11~R16」与 `_scratch/pi-changelog.txt`
  在盘上不存在（根 `RESEARCH.md` 及归档版均无 §6；FILELIST 30,020 条目无该文件）⇒ ISSUE-079 开工前需补齐/重做研究。

### 2026-10-06 — 十文档体系建立 + 根结构规范化（无代码改动）
- 按 `standards.txt` 建成十文档体系；旧文档归档 `archive/`；根结构规范化（B1/B2）；`_scratch/` 物理分区打包。
- **根目录建立 git 仓库（用户拍板 D5=B）**：45 文件 / 4.89 MB 首次提交 `d6abbca`；排除 `pipocket/` 与
  `_scratch/archives/*.zip`（1.28 GiB）；**`pipocket/` 零改动不变**（tracked 中 pipocket 路径 = 0）。
- 新增回答格式纪律（用户要求）：每条实质陈述须标注 FACT 事实 / INFERENCE 推断 / ASSUMPTION 假设 / UNKNOWN 未知
  —— 规则见 [AGENTS.md](AGENTS.md) §5.7。

### 2026-09-29 — phase-86：六项拍板落地（v1.1.10 / 122）
- ISSUE-069 横屏 IME 遮左 rail 修复 PASS（手机，**观测版本 v1.1.9/121**）；ISSUE-075 会话切换反馈修复 PASS（平板）；
  ISSUE-073 D-C 资产过期条修复；ISSUE-061 诊断面 PASS（**stall 仍「不可判定」**，不得写成「已解决」）；
  **O8 内置 npm 11.19.0 端到端 PASS**（原 `spawn npm ENOENT` 已消除）。
- 资产 **assetVersion 5→6**；首启走通「资产已过期 → 重装 → 启动」。闸门：`dart analyze` 零问题；逻辑测试 **24/24**。（progress.md:2235-2259,2365-2370）

### 2026-09-29 — phase-85：v1.1.8（F3 落地 + 手机侧接管）
- **F3 = ISSUE-072（统计条独立 SP 读方）已修 + 真机 PASS**：`chat_page.dart` +38/−4，改为订阅共享
  `engineSelfTestReceipt` + 32 字符截断；七条判据全 PASS；v1.1.10/122 复验不回归。（progress.md:2047-2077；acceptance.md:225）
- 手机侧接管（task-28/30）起步；设备清理。

### 2026-09-28 — phase-84：ISSUE-067 判别面被证伪并重定位 + F1/F2 修复（v1.1.5 → v1.1.7/119）
- 判别面证伪（平板 `tablet`↔`wide` 是同构 `Row` ⇒ `_EnginePageState` 不重建，「三档回执都在」属平凡通过）；
  F1/F2 修复；统一发布 bump `1.1.7+119`（**消除此前「两个 118」**）。（progress.md:1848-1901）
- ⚠️ **本段属历史快照**：`progress.md:1946` 在此段记 F3「未修」，**已被 phase-85 取代**，引用时不得当当前状态。

### 2026-09-28 — phase-82/83：手机侧取证与独立验证（v1.1.5/117 → v1.1.6/118）
- 图片附件模型描述 PASS、工作区 `/sdcard/Documents` PASS、App 版本位上屏 PASS；两轮均**未改代码/文档**。（progress.md:1796-1841）

### 2026-09-28 — phase-80/81：v1.1.4 / v1.1.5
- phase-80 三件收尾（A4 计数刷新 / O10 装包回显 / O2·D5 bash 可用 node）；
  phase-81 手机侧复验 + ISSUE-067（旋转丢引擎页回执）修复。（progress.md:1512-1568）

### 2026-09-27 — phase-75~79：v1.1.0 → v1.1.3
- phase-75 平板收尾；phase-76 手机端 v1.1.1（ISSUE-063）；phase-77 四栏宽屏验收（ISSUE-064）；
  phase-78 O5 图片附件实测；phase-79 抓到并修掉 **v2 上屏回归**（ISSUE-056 尾项）。（progress.md:1303-1510）

### 2026-09-26 — phase-72~74：v2 UI 重构（双风格双 App，v1.1.0/112）
- 用户拍板「先 B（暖白 PiPoC）后 A（深色 PiPoG）」，两个独立 APK、数据不互通；自绘图标；字体内置
  （Noto Sans/Serif SC + JetBrains Mono 子集）；保留亮度三档、取消种子色。单包 `com.pipocket.pipocket`
  不再交付（同名覆盖升级不成立、数据不迁移）。（progress.md:1060-1079；acceptance.md:92）

### 2026-09-25 — phase-63~71：v1.0.2 → v1.0.6
- phase-63 Termux 开发链补全 + 桥权限真 bug（v1.0.3）；phase-64 O4 在线回归（v1.0.4）；phase-65/66
  ISSUE-059/060（v1.0.5）；phase-67/68 ISSUE-061 根因定位 + `httpIdleTimeoutMs`（v1.0.6）；phase-69 v1.0.6 装机；
  phase-70/71 发现并离线定位 ISSUE-062。（progress.md:689-1058）

### 2026-09-24 — phase-56~62：引擎升级 0.85.1→0.87.1 与渲染层
- **phase-56**：引擎资产升级 0.85.1→0.87.1（**当时 assetVersion 4**，photon 恢复），commit `4cbd072`；phase-57~59
  ISSUE-056 extension_ui 桥 + 渲染层一期；phase-60 LaTeX/mermaid 本地出图；phase-61 四件（**assetVersion 4→5**，
  v1.0.1）；phase-62 ISSUE-058（v1.0.2）。（progress.md:25,631-702,647,661）

### 2026-09-23/24 — phase-49~55：设备端安卓开发（Termux 路线）
- phase-49 ISSUE-050 后台保活三层加固（`ea536c2`）；phase-50 ISSUE-051 PiPocket ↔ Termux 桥端到端 PASS
  （`2453926`）；phase-51~55 设备端 Kotlin / Gradle 探针 / Gradle 产品化 / Compose 探针 / Compose 产品化（ISSUE-052~055）。
- ⚠️ **登记口径**：phase-51~55 **未登记在 progress.md 顶部里程碑表**，但验收台账完整保留在 `acceptance.md`
  §8~§11（`:253`/`:270`/`:287`/`:299`）与 `issues/ISSUE-052~055.md`（均 PASS）——不是「全项目无记录」。（progress.md:10,172-312）

### 2026-09-22 — phase-42~48：手机窄屏 + 双修 + 平板验收 + 插件生态
- phase-42 ISSUE-042 窄屏自适应；phase-43 ISSUE-043 聊天列表拖不动；phase-44 ISSUE-044 内置 bash 全废 +
  工具卡实时输出（**两个 bug 互相掩盖**，`984c265`）；phase-45 平板全链路 + ISSUE-045；phase-46 删冗余测试（`acc80f9`）；
  phase-47 ISSUE-047 插件实测装不上（`836ac0c`）；phase-48 ISSUE-048 补 git **NO-GO 全量回滚** + ISSUE-049 archify 装成（`a88851e`）。

### 2026-09-21 — phase-29~36：移动应用工程评审三连（A 可信 / B 底座观感 / C 功能缺口）
- phase-29 ISSUE-030（`eea2015`）/ phase-30 ISSUE-031（`daa2bc7`）/ phase-31 ISSUE-032（`49fb2f4`，
  **assetVersion 2 引入**）/ phase-32 ISSUE-033（`9fb0687`+`8ccf28c`）/ phase-33 ISSUE-034（`3693ba9`）/
  phase-34 ISSUE-035/036（`25e6eab`）/ phase-35 批次C / phase-36 二期小项。文档 `3d49ea9`。

### 2026-09-20 — phase-01~28：从 0 到首个签名 release（v1.0.0）
- phase-01 A1 PRD + A3 issue 列表 + RPC 实测；**phase-04 B1 纯本机拍板**；phase-08 资产入 APK；phase-09 引擎
  服务化 + 聊天页 E2E；phase-11 去 God Object + 前台 Service（`21913e5`）；**phase-12 签名 release v1.0.0**（`f0b710b`）；
  phase-13 全供应商凭证录入（`b7e2ecb`）；phase-14 ISSUE-016 收官（`13057ae`）；phase-15 设置页 42 项（`53de1f3`）；
  phase-16 会话操作全量（`2a267b7`）；phase-17 release 重打追平（`478b79d`+`19d19f2`）；phase-18 ISSUE-022 第 1~3 项
  （`ed07af4`）；phase-19「错误被静默丢弃」修复（`e2655fe`）；phase-20 剪贴板 key 解析截断（`94baa2b`）；
  phase-21/22 ISSUE-024 kimi 401 真因（`4b10c0d`/`3584813`/`4a44c94`）；phase-23~28 ISSUE-023/025/026/027/028/029。（progress.md:30-60）

> **去重说明**：2026-09-20 / 09-21 两日在根 `项目记忆.md` 与 `.workbuddy/memory/2026-09-20.md`（553 行）、
> `2026-09-21.md`（200 行）**各有一份**（同源双份）；本文件以根 `项目记忆.md` 为权威源，不重复登记。

## 发布口径与已知坑（写版本记录时必须遵守）

1. **assetVersion 必须同步 bump**：更新 `pi.tgz` / 内嵌 so / npm 资产时必须改 `engine_manifest.json` 的
   `assetVersion`（ISSUE-032），否则老用户升级后仍跑旧资产且无提示。演进：2→3→4→5→6→7（引擎 1.0.4）→8（补 jiti）→9（补 dist 依赖闭包）→**10（当前，引擎 1.1.0）**；
   ⚠️ 引用「当前资产版本」**一律写 10**——`acceptance.md:35` 的「5」该行过时、TROUBLESHOOTING 旧「7」及 CHANGELOG 旧「一律写 7」均已作废（2026-10-11 v1.3.0 回填）。
   > 已更正（2026-10-11）：原「…→**7（当前，引擎 1.0.4）**；引用「当前资产版本」**一律写 7**」→ 现「…→**10（当前，引擎 1.1.0）**；一律写 10」（依据 `pipocket/app/assets/engine/engine_manifest.json:1` = `{"assetVersion": 10, "piVersion": "1.1.0"}`；`pipocket/releases/VERSIONS-v1.3.0.md` §2）。
2. **重打 APK 后必须覆盖 `releases/`**（历史事故：release APK 落后代码 3 个 phase，见 [FAILURES.md](FAILURES.md)）；
   `releases/` 下任何新命名先查 `pipocket/.gitignore` 再 `git add -A`。
3. **「两个 118」教训 + 版本归属双口径**：同版本号曾有多套产物 ⇒ phase-86 起中间产物升版为 v1.1.10/122；
   v1.1.9/121 **从未交付**（产物已删除），引用 ISSUE-069/075 须写明「**观测版 v1.1.9/121 / 交付版 v1.1.10/122**」。
4. **APK ↔ HEAD 全量对账仍是缺口**（`acceptance.md` §6 O1 未完全偿还）；phase-86 已做「源码冻结 drift=0 +
   产物 sha256 与落地文件一致」，但未重做逐文件 mtime 反查。
5. **排序方向**：本文件按日期倒序；`progress.md` 是过程明细（正序追加）。两者不得并行维护同一份进度。
6. **根仓库提交纪律**（提交前确认 `pipocket/` 未被纳入等）见 [AGENTS.md](AGENTS.md) §5.6 —— 单一权威源，不在此复述。
7. **版本总表收录口径（2026-10-10 立，E7 收口）**：
   - **默认只收录「交付版」**：在 `pipocket/releases/` 留有产物、有装机/交付记录者（含被后续版本取代但产物仍保留者）。
   - **中间构建**（同批升版重建、产物已删/未入 `releases/`）**原则上不入表**；**例外（必须入表且标 ⚠️）**：被 issue/lesson/决策**直接引用**、删掉会丢失归属信息的中间版
     （现例：`v1.1.9/121` 被 ISSUE-069/075 的「观测版/交付版」双口径引用；`v1.1.51/52/54–57` 被逐套对齐台账引用）。
   - 按此口径与被引用现状对照：`v1.1.14/126`、`v1.1.17/129`、`v1.1.19/131`、`v1.1.60/172`、`v1.1.62/174` **无产物且无引用 ⇒ 不入表（现状正确）**；
     `v1.2.34/223` 于 2026-10-10 按「中间构建登记」入表（产物被覆盖、有交付记录文件 `VERSIONS-v1.2.34.md` 与引用）。
   - 新版本落表时同步问一句：**它是交付版还是中间构建？产物在哪？谁引用了它？**

## 规范依据（standards.txt）
对应职责表 `CHANGELOG.md = 做过哪些修改 / 版本回顾` 一行（原文 `:323`）。standards.txt 未规定 CHANGELOG 的字段格式；
本项目按 phase 时间线 + commit + 发布版本落地并**标注排序方向**，并按 [AGENTS.md](AGENTS.md) §5.5 声明**单一权威源**。
### 2026-10-10（六十七期）— **手机侧覆盖安装 + 冒烟（v1.2.13 → v1.2.29）+ A8「其他实现办法」勘察定稿 + P3/P4 决策落定**（零成本；手机侧**无代码改动**）

1. **手机侧（FACT）**：`3B1647011PA00000` 本轮接入且**未锁屏**（`isKeyguardShowing=false`，未做任何解锁动作）⇒
   `install -r` 覆盖安装：**v1.2.13 / 202 → v1.2.29 / 218**（数据保留）；启动正常（1440×3168，非白 0.16）；
   引擎页读到 **`引擎运行中 · 上次自检 1.8s ✓`**；会话页出现 **`全部工作区` / `只看当前工作区`**（A9 在手机端可见）；
   4 页可点 45 / **无标签 0**（A7 在手机端同样干净）；收尾返回 launcher，未改手机任何设置。
2. **A8 勘察（FACT）**：`workspace_manager.dart` 已有免权限路径（`appExternalDir()` = `/sdcard/Android/data/<pkg>/files`，且 `defaultPath()` 即它）；
   `dir_picker.dart:3-11` 明示任意目录必须 all-files（POSIX 列举）。**「其他实现办法」定稿 = 方案 B**：
   **SAF 选目录（`ACTION_OPEN_DOCUMENT_TREE` + 持久授权）→ 递归拷贝进 App 专属工作区 → 作为工作区**，
   UI 明确「一次性拷贝、不同步」，并列明代价（双份磁盘/不同步/大目录耗时）。**实现待下一轮**（需 Kotlin + 真机验证）。
3. **P3 决策**：官方两套的「非默认亮度变体」（22 亮 / 21 暗）**沿用现状语义**（判据①不白屏已过：非白 0.280 / 0.999）。
4. **P4 决策**：内置 npm 资产**不瘦身**（保留 `docs/`+`man/`，放弃约 0.57 MB 体积收益）。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §22（`pw5.txt` + `phone_*` 截图）。

### 2026-10-10（六十六期）— **A7 全补：可点节点语义从 7/73 降到 0/79**（**v1.2.29 / 218**）

1. **审计口径修正（FACT）**：`hint` 计入「可朗读」⇒ 两处 `EditText`（composer / 会话搜索框）**带 hint**，TalkBack 会朗读，**不重复加标签**；
   真正无标签的是 **1 个 `View`（聊天「＋」附件键，连 hint 都没有）+ 4 个 `Switch`**。
2. **落地（3 文件 5 处，无视觉改动）**：`PiSwitch` 新增可选 `semanticLabel`（设置页 `_switch(title,…)` 与工具开关两处传名）；
   会话「只看当前工作区」开关补标签；聊天圆钮 helper 新增 `semanticLabel`（＋ / 发送 / 停止生成）。
3. **真机复扫（FACT）**：4 页 **79 可点 / 无标签 0（0.0%）**（此前 73 / 7 = 9.6%）。
4. **未验证**：本机无 TalkBack ⇒ 未做端到端朗读复核；语义焦点顺序未单独设计（均已登记）。
5. 闸门：analyze 0 / 逻辑测试 **42/42**（+`a11y_semantics_test` 15 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 装机 1.2.29。
6. 交付记录 [VERSIONS-v1.2.29.md](pipocket/releases/VERSIONS-v1.2.29.md)；证据 §21。
### 2026-10-10（六十八期）— **A8 换实现落地：SAF 选目录 → 递归拷贝进 App 专属工作区**（**v1.2.30 / 219**，真机 E2E 通过）

1. **结论（FACT）**：工作区必须是真实路径 —— 引擎是 App 的子进程、做裸 FS I/O，SAF 的内容 URI + 一次性授权对 `open()`/`spawn` 无效
   （`lib/dir_picker.dart:3-11`）⇒ 「SAF 单目录授权」按字面不可行；可行替代 = **把选中目录拷成真实路径**。
2. **落地（零新依赖）**：Kotlin `ACTION_OPEN_DOCUMENT_TREE` + `takePersistableUriPermission` + `DocumentsContract` 递归拷贝到
   `<appExternal>/imported/<源目录名>/`（后台线程、上限 **5000** 文件、同名**整目录替换**、单文件失败跳过；
   **不引入 `androidx.documentfile`**）；Dart `WorkspaceManager.importDirectoryViaSaf()`（走既有 `pipocket/picker` 通道）；
   目录浏览器**未授权横幅**新增入口「免授权：导入系统目录」+ 二次确认弹窗（明示一次性拷贝/不同步/整目录替换/上限）。
3. **真机 E2E（FACT，平板，全程 `appops --uid MANAGE_EXTERNAL_STORAGE deny` 未授 all-files）**：入口出现 → SAF 选
   `Download/saf-import-test` → 拷贝结果 `{a.txt,b.txt,sub/c.txt}` **完整**、内容逐字一致、`du` 两侧一致 → 回前台**工作区已切换**并自动种会话；
   负例（`force-stop` 选择器）= 取消且不建目录 ✓。
4. **现场恢复**：`appops --uid allow` 复原；用本地命令 **`/cd …/pi agent/default`**（不出网、零计费）切回原工作区；
   删测试目录与会话（剩 5 条用户会话）；引擎运行；`accel=1`；手机同步装 v1.2.30。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **43/43**（+`a8_saf_import_test` 23 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 平板 + 手机装机。
6. **残余**：大目录（>5000 文件）无进度条；导入目录不进「最近」；手机侧未复跑导入 E2E。决策留痕 [DECISIONS.md](DECISIONS.md) D24；
   交付记录 [VERSIONS-v1.2.30.md](pipocket/releases/VERSIONS-v1.2.30.md)；证据 §23。
### 2026-10-10（六十九期）— **A13 继续：候选复核（v1.2.30 新基线 + 结构级/元素级两层）**（零成本；**无代码改动 ⇒ 无版本变更**）

1. **新基线（FACT）**：v1.2.30 重拍 10 套 × 2 布局。主色覆盖率：dense 96/100%、vaporwave 95/82%（较旧基线 **改善**）、
   aurora 94/90%、organic 93/92%、memphis 90/87%、flat 90/85%、dimensional 89/88%、neubrutalism 88/83%、bento 88/74%、
   **skeuomorphic 74/47%（最差）**。**两布局均 <90% 的稳定候选** = bento / flat / dimensional / neubrutalism / skeuomorphic。
2. **结构级复核（在真机图内搜同族色块，Δ≤40）**：**skeuomorphic（Δ11）与 aurora（Δ34）有同族块**（⇒ 背景纹理/渐变色调差，**不是元素缺失**）；
   **bento / flat / dimensional 无同族块**（缺大块强蓝/宝蓝）；neubrutalism / memphis / vaporwave 同族块占比 ~0–0.6%（真机几乎无该大色块）。
3. **元素级复核尝试失败并记录教训（LESSONS L52）**：用「顶部最显著饱和块」当「遥测条首格」比对，
   neubrutalism 出现**稿选黄、真机选品红**（Δ178）——两图三格面积/饱和度排序不同 ⇒ 比的是**不同元素**。
   ⇒ 元素级 Δ **必须先在同一元素上建立锚点**（结构/网格定位）。**同族块足够大时可用**：bento 遥测首格 稿 `#0050D8` ↔ 真机 `#2850C8`（**Δ43**，同族偏暗）⇒ 可辨非缺失。
4. **下一步**：为 5 套稳定候选建**元素锚点表**（遥测三格/hero/日志区/徽标 的 bbox）再逐元素 Δ≤10；skeuomorphic/aurora 归「背景色调差」。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §24（`pxg`–`pxk`）。
### 2026-10-10（七十期）— **A13 元素锚点表 + 口径控制实验（含一次自我更正）**（零成本；**无代码改动 ⇒ 无版本变更**）

1. **元素锚点表（结构配对）**：两图各自**自适应定位遥测条**（逐行饱和度高带）→ 跳 rail → 带内按颜色跳变切格 → **按序号配对** → 取**众数色**。
   结果：**Δ≤10 命中 3/24**；**中性锚点全中**（memphis rail Δ8、条下背景 Δ0、flat rail Δ11），**高饱和格全偏**，
   且**格宽结构一致**（flat 28/32/32% ↔ 30/30/30%）⇒ 配对正确、非错位。
2. **口径控制实验（自我更正）**：先用「稿按 sRGB 直读」比，平均 Δ 67.3→37.7，我一度判「偏差来自色彩管线」；
   随后用**已知锚点**（pipoc π logo，真机实测 `#E8704E`）做对照：**P3→sRGB = `#E8704E`（Δ0 ✓）**、sRGB 直读 = `#D97757`（Δ18.8 ✗）
   ⇒ **既有 P3→sRGB 口径正确**，前一条结论**作废**。
3. **更正后的结论（FACT）**：候选主题的高饱和**格子填充确实比稿浅**（Δ29–129），是**真实差异**：
   neubrutalism 格2 **129**、memphis 格2 **97**、flat 格2/1/3 **92/67/67**、vaporwave 格1 **76**、bento hero 蓝 **43**、skeuomorphic 格1 **40**。
4. **下一步（需拍板）**：按稿把这几套遥测格填充改为**实色**（或去掉导致变浅的叠加层）——超出 ① 已批准范围（18/04/15），请确认。
5. 复用规则入 [LESSONS.md](LESSONS.md) **L53**（先钉管线 + 已知饱和色锚点控制实验；众数取色；结构证据排除错位）。证据 §25。
### 2026-10-10（七十一期）— **A13 竖屏抽样完成 ⇒ 平板可比 66/66；候选收敛为 bento / neubrutalism / skeuomorphic**（零成本；无版本变更）

1. **竖屏标定（FACT）**：平板竖屏仍用**左侧 rail**（非底部导航）；选择器两列网格、亮度分段 `y≈581..633`；官方主题按 AGENTS §5.3 ⑤ **先选亮度再点卡片**。
   踩坑：选择器开着时 rail 点不动（每轮先「关闭」）；「选择主题」可能折叠在下（改**滚动查找**后 22/22 成功）。
2. **覆盖度**：竖屏 22/22 ⇒ **平板可比 3 布局 × 22 套 = 66/66 抽齐**；42 项已测样本**中位 93%**、最低 47%。
3. **候选收敛（三布局 <90%）**：**bento（88/74/88）、neubrutalism（88/83/87）、skeuomorphic（74/47/51）**；
   竖屏单布局 <90% 仅 glass 89%、vaporwave 88%；flat 91%、dimensional 95%、memphis 93%、organic 96%、aurora 95% ⇒ 偏差**不跨布局稳定**。
4. 与元素级结论一致：中性锚点吻合、高饱和元素系统性偏浅 ⇒ 若要按稿补绘，**优先这三套**；超 ① 范围，**待用户拍板**。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §26（`pz1`–`pz6` + `a13p_*_portrait.png` 22 张）。
### 2026-10-10（七十二期）— **A13 补绘三套（bento/neubrutalism/skeuomorphic）+ 设备侧色彩空间更正**（**v1.2.31 / 220**）

1. **补绘三套（FACT）**：bento accent `0xFF1E56D0`→**`0xFF0054D8`**；neubrutalism 遥测三格 →**`#FCDC30`/`#00E4E8`/`#FC54C8`**；
   skeuomorphic 条带渐变 →**实色 `#63381C→#522C14`**（旧值均为**稿的未转换直读值**，见 §27）。测试 `theme_repaint_test` 11 条 ⇒ 逻辑测试 44/44。
2. **真机终验（两侧都 P3→sRGB，Δ≤10）**：bento **Δ0.0**、neubrutalism **0.0/0.0/4.0**、skeuomorphic **0.0/0.0/5.7/9.8** ⇒ **三套 PASS**。
3. **更正（第二个自我更正，FACT）**：真机截图是 **Display-P3**（代码常量→截图 = sRGB→P3：黄 B+37、蓝 R+34；中性色不变故长期未发现）
   ⇒ §25/§26 的「高饱和元素系统性偏浅」「候选主题缺失大色块」**作废**；更正后覆盖率**中位 96%**（原 93%），
   skeuomorphic 74/47/51→**96/100/97**、neubrutalism 88/83/87→**100/96/95**，**仅 bento 仍 88/74/88**。
4. **规则**：入 [LESSONS.md](LESSONS.md) **L54**（比对前两侧都要钉死色彩空间；中性锚点会掩盖错误；高饱和色才能判别）。
5. **残余**：bento engine 缺 `#0050D8` 9%（疑为设计里第二处蓝色块）；bento 的 accentStrong/Soft 未单独取稿。
6. 交付记录 [VERSIONS-v1.2.31.md](pipocket/releases/VERSIONS-v1.2.31.md)；证据 §27 + §25/§26 作废标注。
### 2026-10-10（七十三期）— **A8 残余：导入进度反馈**（**v1.2.32 / 221**；「最近」核实证伪；进度窗口未取证）

1. **改码（FACT）**：Kotlin 同一 `pipocket/picker` 通道**双向**回推 —— `copyTree` 每 **25** 个文件在 UI 线程
   `invokeMethod("importProgress", {copied})`；Dart `WorkspaceManager.onImportProgress` + 幂等处理器；
   `dir_picker` 显示**不可点掉**的「正在导入…／已拷贝 N 个文件」（300ms 刷新，结束取消 timer 并解绑回调）。
   契约 `a8_import_progress_test` 17 条 ⇒ 逻辑测试 **45/45**；闸门 analyze 0 / 单包构建 / 产物双读 + zip + 镜像一致 / 装机 1.2.32。
2. **「最近」核实（FACT）**：dump 浏览器页可见 `最近：default / saf-import-test / Download` ⇒ 导入目录**本来就会进「最近」**
   （`setCurrentPath()` 已写 `_kRecent`）⇒ 先前 §23.7 的「不进最近」**登记有误，已更正**。
3. **未取证（如实）**：**进度弹窗真机截图未拿到** —— 三次尝试都卡在 **SAF 选择器残留态**（保留上次视图、目标名匹配不到），
   未到「允许」步、App 未回前台。**不声称 PASS**；下一步：先 `force-stop` 选择器再干净重跑，并考虑给
   `ACTION_OPEN_DOCUMENT_TREE` 加 `EXTRA_INITIAL_URI`（同时改善 UX 与自动化确定性）。
4. **App 回归**：装机后前台正常、**v1.2.32**、引擎运行中、**5 条用户会话**、`accel=1`；设备已彻底恢复。
5. 交付记录 [VERSIONS-v1.2.32.md](pipocket/releases/VERSIONS-v1.2.32.md)；证据 §28。
### 2026-10-10（七十四期）— **A8 进度反馈最终版 + `EXTRA_INITIAL_URI` 实验证伪回退**（**v1.2.33 / 222**；进度窗口不可自动化取证）

1. **回退实验代码（FACT）**：v1.2.32 里加的 `Intent.EXTRA_INITIAL_URI`（root URI 与文档 URI `primary:` 两种形式都试过）
   在本机 MIUI 的 DocumentsUI 上**完全不生效**（视图不变、停在选择器根层级、按钮显示「无法使用此文件夹」）⇒ 按
   「只留能追溯的改动」**移除**，源码留注释 + 契约断言（`不再挂 extra`、`回退留痕`）防复活。
2. **进度窗口取证结论（如实）**：8 次尝试（force-stop 选择器 / 长等待 / 文本优先→坐标兜底 / 逐级进入）**全部失败**；
   根因（FACT，§29）：本机树选择器在根层级只把工具栏/表头暴露为带标签节点，**内容条目标签 `clickable=false`、可点容器无文本、
   坐标点击不导航** ⇒ 节点式自动化不可达。**不声称 PASS**；导入链路本身在 v1.2.30 已有完整真机 E2E（§23）。
   人工验证路径已写入 [VERSIONS-v1.2.33.md](pipocket/releases/VERSIONS-v1.2.33.md) §5。
3. **闸门**：analyze 0 / 逻辑测试 **45/45**（契约 16 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 装机；
   App 回归：v1.2.33、引擎运行中、**5 条用户会话**、静置引擎页、`accel=1`。
4. **两条工具规则入 [LESSONS.md](LESSONS.md) L55**：① `adb shell` 必须**整条命令作单参数**（否则 `sh -c` 被拆参，夹具静默不全）；
   ② 含 `$`/引号/括号的 python **必须落盘为 .py** 再跑（PowerShell 内联插值，本环境第 4 次）。
5. 交付记录 [VERSIONS-v1.2.33.md](pipocket/releases/VERSIONS-v1.2.33.md)；证据 §29。


### 2026-10-10（七十五期）— **A13 色彩管线复核更正（稿直读）+ skeuomorphic VU 表盘按稿**（**v1.2.34 / 223 → v1.2.35 / 224**）

1. **起因（FACT）**：复核「bento engine 缺 `#0050D8`」时发现 v1.2.31 把**设计稿也做了 P3→sRGB**（二次转换）——
   稿文件（`UI-Design-Gemini/renders/*.png`，无 ICC）是 **sRGB**；三条逐字节控制实验：bento hero 原像素 = 规格 §二 `#1E56D0`、
   neubrutalism 三格 = `#FFDE59`/`#5CE1E6`/`#FF66C4`（= v1.1.49 原实现值）、skeuomorphic 面板基体 = 规格「马鞍棕皮革基底」`#3A2312`。
   ⇒ **正确管线 = 稿直读 + 真机 `screencap` P3→sRGB**；v1.2.31 的六处取值系过度饱和误读，且**用同一错误转换自证**（闭环陷阱）。
2. **更正（FACT，v1.2.34 起）**：bento accent `#1E56D0`、neubrutalism 三格回稿值、04 徽标 `#FFDE59`、15 徽标 `#606C38`、
   aurora 主键晕 `#00F5A0`、skeuo 面板渐变 `#5A3821→#3A2312→#341F10`（三段）；v1.2.35 另修 **skeuomorphic VU**：
   表盘 `#F7F3E8`（规格「VU Meter Face」）+ 指针 `Color(t.spec.error)`（`#D01414`，规格「VU Needle」）+ 刻度/小字 `#3A2312`。
3. **设备复核（FACT，qv1–qv5，平板 v1.2.35 3200×2136 横屏）**：qv2 逐元素 Δ（真机 P3→sRGB vs 稿直读）= bento hero **2.8**、
   neubrutalism 三格 **3.7/2.2/3.6**、04 徽标 **3.7**、15 徽标 **4.0**、skeuo 面板 **5.0**、21 pipoc 独立对照 **5.7** ⇒ **全部 ≤10**；
   qv3 剖面：skeuo 顶/中/底带对稿 Δ≈1/5/3（v1.2.31 中带 Δ≈30）；qv5：设备截图 `#F7F3E8` 命中 26,179 px ⇒ VU 修复生效。
4. **覆盖率重算（FACT，qq5 正确管线）**：平板 3 布局 × 22 套 **中位 100%、最低 86%、三布局均 <90% 的主题 = 无**
   ⇒ 原「候选收敛（bento/neubrutalism/skeuomorphic）」**作废**（原低值是二次转换造成的伪缺失）；bento engine 缺失仅 `#E8E0D0` 3%（边界量化），非大块缺失。
5. **闸门**：`dart analyze` **0 issues** / `tools/run-logic-tests.ps1` **45/45 通过** / 单包构建 / 产物**双读 + zip + 镜像一致** /
   装机；**三处同哈希** = 构建镜像 20:39 = `releases/` 20:40 = 设备 `pm path` 拉回 `base.apk`：`118D02C9…CF9D6FD`（72,330,606 B）。
   v1.2.34 / 223 为**中间构建**（产物被覆盖，未入 `releases/`）⇒ 交付物 = v1.2.35 / 224。
6. **教训与规则**：升格 [LESSONS.md](LESSONS.md) **L56**（同一转换不能既当目标又当标尺；判编码先查 ICC + 规格 hex 逐字节对照）
   + [AGENTS.md](AGENTS.md) §5.3 新增硬规则；本批证据 §30–§31；残余：aurora 卡面晕为增量向量近似、
   bento 日志块「稿蓝 / 规格深」维持规格（如需按稿改 `codeBg` 需单独拍板）。
7. 交付记录 [pipocket/releases/VERSIONS-v1.2.35.md](pipocket/releases/VERSIONS-v1.2.35.md)；证据 `_scratch/paid-batch-a-2026-10-10/README.md` §30–§31（+ `qv2.txt`/`qv3_profile.txt`/`qv4_pill.txt`/`qv5_vu_check.txt`）。

### 2026-10-10（七十六期）— **A13 bento 日志块按稿 + A3 压缩停止键**（**v1.2.36 / 225**；用户拍板后落地）

1. **前置拍板（用户 2026-10-10）**：① A13 残余「bento 日志/思考块：稿 hero 蓝 vs 规格 §二 `#1E2220`」选**按稿**；
   ② A3 残余「手动压缩期间无停止按钮」选**现在就做**；③ C2（IME 态 24dp 点击区）选**接受并关闭**；
   ④ A1/C1「410 友好归因」选**不做，结案**。
2. **A13 改码（FACT）**：bento `codeBg` `#1E2220→#1E56D0`、`codeHead` `#2A2E2B→#1C4FC0`
   （稿 `bento_tablet_wide_engine.png` 直读；文字走既有亮度自适应）⇒ 真机日志卡众数 `#1C54D0`（**Δ2.8**），旧值不再出现。
3. **A3 改码（FACT）**：`_compacting` 状态位（`finally` 复位）+ 压缩中输入区停止键可见
   （`streaming: _streaming || _compacting`；`PiComposer.stopSemanticLabel` = 停止压缩/停止生成）+ 纯函数
   `compactFailureText()`（`Compaction cancelled`/aborted ⇒「已取消压缩（上下文未改动）」）；停止走**既有 `abort` 链路**
   （pi 1.0.4 `rpc-mode.js:327` → `session.abort()` → `abortCompaction()`）。
4. **真机（FACT，零计费）**：黑洞代理 `127.0.0.1:9` + 空闲超时 30 秒 + `/import` 30.6k 夹具 ⇒ 点「压缩」后 **t=2.3s**
   dump 出现 `content-desc=停止压缩`（box `(2285,1899,2375,1989)`）→ 点击 ⇒ **`已取消压缩（上下文未改动）`** + 停止键回屏为「发送」。
5. **闸门**：analyze **0** / 逻辑测试 **46/46**（+`compact_stop_test`：4 纯函数 + 8 契约）/ 单包构建 `√ Built 69.0MB` /
   产物双读 + zip + 镜像一致 / **三处同哈希 `7CA6D310…F57EB200`**（72,330,910 B）/ 装机 1.2.36。
6. **设备还原**：代理回「默认」、空闲超时回「5 分钟（默认）」、主题回 21 pipoc、删夹具会话（**5 条**）、
   `/sdcard/Download/a3big.jsonl` 删除、`accel=1`、引擎运行。
7. **残余（如实）**：真实 provider 压缩场景未复跑（机理 + UI 已验）；「上下文未改动」未做字节级 diff；手机侧未复装本版。
8. 交付记录 [pipocket/releases/VERSIONS-v1.2.36.md](pipocket/releases/VERSIONS-v1.2.36.md)；证据 `_scratch/paid-batch-a-2026-10-10/README.md` §32（+ `pw1_bento.txt`/`pw2_compact_stop.txt`/`pw3_cleanup.txt`）。

## 2026-10-11 v1.2.49 / 238：模型选择固化 + 中止卡片保持现状（用户拍板）

1. **模型固化（需要固化）**：回源根因 = RPC `set_model` 未带 `{persist:true}`（`rpc-mode.js:371`），
   pi 读的是 `settings.json` 的 `defaultProvider`/`defaultModel`。实现 = 新增纯逻辑 `model_default.dart` +
   `_pickModel` 成功后走 `SettingsManager.writeSettings` 合并写回（AGENTS §5.1）+ 提示「已切换并设为默认模型…（重启后仍生效）」。
   真机：选 flash → `am force-stop` → 重启 ⇒ 芯片与引擎行仍是 flash（截图 `211`）。`model_default_test` 10 断言；逻辑测试 **49/49**。
2. **中止卡片保持现状（保持现状）**：不改 `chat_reducer` 的「失败轮替换」语义 ⇒ 中止后仍只显示中止提示；
   灰「已中止」徽标维持「不可达（有证据）」；`markRunningToolsAborted` 与 4 断言保留。决策 D29。
3. 产物 `8DAD7FE5…FFAA`（75,170,262 B）；平板 1.2.49/238；`dart analyze` 0。

### 手机侧补装 v1.2.49（2026-10-11，暂停点）
- ✅ 手机 OPPO PMA110 覆盖安装 v1.2.49 / 238（设备拉回 `base.apk` 哈希 = releases）；冒烟：引擎运行中 + 自检 1.8s ✓。
- ⚠️ 卡点：手机引擎资产仍 `assetVersion 7`（内嵌 9）⇒ 扩展加载（jiti）与 B8/ISSUE-065 复测待人工点一次「重装引擎资产」；
  窄屏引擎卡把按钮合并进单节点、`ready==false` 时不渲染「停止引擎」（`ui/engine_page.dart:617-627`）⇒ 自动化点不到（候选缺陷已登记 TODO）。
- ⏸️ 用户取用手机 ⇒ 手机端暂停，不再做自动化操作。

### 手机端 B8 / ISSUE-065/066 闭环 + 资产升级（2026-10-11，v1.2.49 / 238）
- ✅ 引擎资产 v7 → v9（引擎页「重装引擎资产」+ 强制重启；横幅消失）。
- ✅ **ISSUE-066**：安装对话框 helper 逐字断言（不含 `npm:@foo/bar`）。
- ✅ **ISSUE-065**：`/uidemo2` ⇒ `uidemo2: 这是 warn` → 再发 ⇒ `已请求清除 status/widget，结束` → **停引擎后引擎卡残留 = `[]`**。
- ✅ **ISSUE-098 手机侧闭环**：扩展真加载（`扩展 ×1`、`扩展命令 ×3`、命令表含 `/uidemo2`）⇒ jiti 不再缺失。
- ✅ 设备还原：撤登记 + 删夹具 + 重启 ⇒ `扩展 ×0 / 扩展命令 ×2`。
- 🔎 发现：窄屏引擎卡在 `ready==false` 时把按钮合并进单节点，**「重装引擎资产」真实热区在 y≈1650–1750**（非卡片底边）——靠纵向扫描 + 状态文本判据定位（LESSONS L69）。
