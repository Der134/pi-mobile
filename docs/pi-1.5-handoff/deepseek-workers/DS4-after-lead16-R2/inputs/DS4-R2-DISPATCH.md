# DS4 本轮审查后完整续做提示词（R1接收，2026-11-06）

本节为最新工作范围，覆盖下文已完成部分和原阶段判断；下文完整约束继续有效，原封存只读。建议DeepSeek V4.1 Flash 1017，开启思考，有档位时最高可用，实际不可见写UNKNOWN；DS6须能实际查看图片。不另派worker、不自批交付。

每条实际命令经 `D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/Run-DS4.cmd`（内部调用AGENTS §5.8的Use-ProjectTemp.cmd），TEMP/TMP/TMPDIR固定D:/PiAndroidTemp/temp，工作树在D:/PiAndroidTemp/workspaces/DS4-<本轮唯一nonce>。先运行本包Verify-Environment.py；复杂命令写D盘自有脚本，不穿过cmd拼管道。F盘输入及证据只读，最终新交付仍在各worker的F盘handoff唯一目录。

当前审核：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md；输入及小修在本包对应文件。下文旧报告只作历史，不能绕过本节的新关闭条件。

## 本轮具体工作与每步验收

输出新DS4-after-lead16-R2唯一目录。run2运行模块/源码链与82成员bundle按已核范围条件接收供DS5做隔离接入，不重做无关六包调查；尚不能称SDK完整或九项消费者全过。
1. 固定run2两产品补丁、bundle及43+4输入；先读本包REVIEW.md与前序严格typecheck样例真实位置。源码16没有d.ts是既存精简结构，不能报旧d.ts回归，也不要为APK无需求地加整套类型；若要声明可分发typed SDK支持，补实际声明产物和严格消费证据，不能推给DS5作已完成。
2. 补实际SDK入口createAgentSession的customTools和AgentTool override调用，从新真实bundle入口到校验器与执行结果，而不是只registerTool或手工调用validate。有效恰执行一次、无效零次，registry字段贯通且provider不泄漏，原参数/registry不被改。
3. 修probe_modules registry-update测试的coercion碰撞：旧string与新number要可区分，更新后text必须拒绝且7输出必须是number，交错/替换/原对象不变都有原始记录。对旧缓存实现建立会失败的红例。真实bundle若宣称共享parameters/更新，要在一个真实SDK对象图保持对象身份；JSON展开的四份对象不能证明共享。做不到则精确保留模块层范围。
4. 原1/2注册表机制不能用结果相同的format拒绝代替。保留原九反例expected、对象包装原子值，逐项标明真实消费者实际机制/包级继承/未知，补必要实际SDK文档可达对照；不全局关闭formats或引入远程取schema接口，不改134表编号/owner/status。
5. 修REPORT范围及FINAL-CHECKS tscPass：ai严格样例通过、coding-agent差异96→91且新增0/移除5只能称delta检查通过。87 TS2307及其余4项准确分层，完整tsc没过就不能总称通过。六文件在前序耐久目录已有hash匹配，补复制或完整绝对引用及输入哈希使单独复跑可达。
6. 归档官方构建入口及必需companion，先预检全部输入存在再启动有rmSync的构建，避免删完才发现缺文件；只对本轮D任务副本。不得凭计数猜内容：按实际82成员/旧5新5与43+4哈希核，若新增量改变成员据实记录，不能残留旧chunks。
7. 交补证与必要源码/运行模块/类型窄增量和真实SDK帧，DS5统一新assetVersion。无新增运行字节时不重复重打APK；类型/机制未完就保留精确UNKNOWN，不自批SDK或发布通过。

## 继承的完整任务、D盘入口与共用规范

# DS4 最终派发版（2026-11-06，D盘执行）

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，开启思考；有档位时用最高可用，实际不可见写UNKNOWN。DS6须具备真实图像查看能力。

## 先执行的路径与身份规则

本文件为DS4当前完整执行提示词。D盘耐久派发目录：`D:/PiAndroidDispatch/pi-1.5-r1-review-20261106`。每个新命令使用 `D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Run-DS4.cmd <实际程序及参数>`；该入口调用AGENTS §5.8指定的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`。每次新shell也通过入口启动，不能假定前一次设置会传给另一个工具进程。

首次用 `Run-DS4.cmd python -X utf8 -B D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Verify-Environment.py` 核验当前及Python/Node/PowerShell子进程落点。之后在 `D:/PiAndroidTemp/workspaces/DS4-<唯一nonce>` 创建隔离任务根，解包、构建镜像、专用模拟器数据、测试输出均在其下；TEMP/TMP/TMPDIR为 `D:/PiAndroidTemp/temp`。不要新建C盘临时工作树，不覆盖共享构建镜像。

F盘项目/只读固定输入/既有SDK和最终证据位置保留；它们不属于要迁移的临时工作目录。下文所有TEMP/系统临时/隔离镜像均按本节解释。根AGENTS固定F盘镜像规则在本轮隔离工作中按更新的§5.8落实为D盘任务镜像，签名材料只读原位置，不移动或清理。

本文件的本目录测试补丁与TEST-PATCH-VERIFY.json均指D盘派发目录；原审核证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md`，DS4证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md`。重复叙述的旧目录仅作历史来源。执行中需复用旧脚本时，复制至自己的D盘任务根，去除C盘Temp及覆盖TEMP/TMP的旧赋值，保留原断言并归档精确差异。

## 当前增量与优先级

本任务仍为schemaDocuments完整消费者链，不重复已接收六包调查。所有更正文件均从 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/corrected/` 读取，所有本复审probe和JSON均从 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/` 读取，不从D盘新工作目录猜相对路径。DS2负责自身lens语法WASM来源缺口，非lens全APK闭包归DS5。

# 给DS4：schemaDocuments完整消费链修复

**INFERENCE 推断｜执行建议**：用户指定DeepSeek V4.1 Flash 1017，思考开启；有档位时选最高可用。实际档位/模型不可见则UNKNOWN，不伪称已验证。

输出到F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/；若已有交付用唯一新子目录，不覆盖。只做本轮schema消费者增量，不重复整套已接收六包调查，不操作设备。

## 先读与边界

先读F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md、F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/SCHEMA-DECISION.md、F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REGISTRY-MAIN-RED.json、F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/SOURCE-DETAILS.json、F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/CORRECTIONS.json，以及原DS4 P10脚本/fixture。唯一产品基线仍是F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip，完整SHA256=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659。本轮leader没有产品补丁；F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/corrected/是文档/证据交接修正，不能装进App。

**FACT 事实**：原六包/对话框及powerline在App实际dist/bundle/cli.js复跑通过，详见复审。原P10是未打包pi-ai导出加试验shim；只把第三options参数加到函数，并不会让Agent传registry。leader又用真实bundled CLI、扩展工具自带schemas字段复现vocabulary工具错误、执行0次；当前wrapper还丢弃新增元数据。不要把该调查pass=true当功能通过。

## 实施与每步判据

1. 在D:/PiAndroidTemp/workspaces下新建本轮唯一任务目录，核完整基线/内部资产/双仓状态；从官方固定提交源码和16的实际运行模块回源。若需要源码，官方档案F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz，SHA256=1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3、commit=f9a26365568127461c47a07a37dcb42c140a3ac5。判据：SDK/Agent/包装层/validator/工具定义都能追到同一16运行时；不全量重建后覆盖四个已有本地模块或schema修正。
2. 先以当前未修代码执行实际bundle红例；使用本复审F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/probe-registry-main.py的原schema/data/expected，改为拟议字段schemaDocuments后保留红证据。工具参数必须保持对象包装与原子数据不变，faux只提供固定工具调用。判据：旧入口缺registry时原3仍错拒；原1/2机制未证明可达，不用结果碰撞代替。
3. 按F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/SCHEMA-DECISION.md增加可选schemaDocuments，使用既有schema映射类型，不加运行依赖。完整追踪Extension/SDK→包装→AgentTool→prepareArguments/validateToolArguments→compile及反向工具重建；补全声明类型。判据：实际工具对象在校验前有同一文档映射；两个显式投影和其他实际漏点均有测试，类型示例能严格编译。
4. 显式文档分支compile传schemas，并绕过旧parameters-only缓存；没有文档时原选项和缓存不改。判据：同parameters/不同registry的两工具连续、交错与更新时不串校验；参数、schema、registry原值不被修改；不做全局可变注册表或新缓存框架。
5. 真实通过原1/2/3的文档可达用例和原九项映射：包含有效/无效对照、默认format继续拒绝既有非法值、数字coercion42、unresolvedRefs拒绝、无schemaDocuments旧工具回归。判据：带registry预期工具实际恰执行一次，无效工具零执行，明确保留原expected；检查provider请求只含原tool schema/参数，无schemaDocuments泄漏。
6. 用现有官方bundle规则重建隔离新运行入口，再从dist/bundle/cli.js跑扩展与SDK实际调用，不能只测unbundled或手工调用shim。可参考F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/BUNDLE-V2/官方脚本/BUILD与43个schema输入；复制到自己目录后改输出路径，禁止重写封存文件。判据：新bundle输入含改后的validator/包装，原schema修正及settings/auth/MCP/route后像保留；未修红→修后绿绑定真实文件与原始帧。
7. 定向复跑受影响六包/ask/todo/powerline、原11 schema CLI及SDK类型/注册回归，资源允许时使用现有完整schema套件。不得用只跑旧App资产16的logic/analyze充当新JS运行时通过；整App最终检查由DS5将新资产装入App后执行。
8. 交产品源码与编译运行模块分开的窄patch、完整后像/输入哈希、实际bundle构建和帧、类型检查、缓存隔离、provider不泄漏及旧行为回归证据，附DS5接入清单。资产版本由DS5统一给高于16的新值，勿擅自用16替换字节；不构建正式APK、不装机。MCP缺标准文档输入的边界保留，不顺手加远程取schema/UI/新协议。

关闭条件：schemaDocuments在实际Extension/SDK完整链和实际bundle可达，原1/2/3及全部相关原expected通过，缓存/旧行为/参数隔离成立；无设备结论、无产品全集兼容声明。环境阻塞保留具体错误，继续独立步骤；不要只核哈希后再交一轮未动实现的报告。

## 共用规范补充

原COMMON中的“产品变更后完整App门”在此须绑定真正新字节：你负责新引擎实际运行与类型/回归证据，DS5重打进入App后才跑对应完整App门。旧资产16的App套件只能作为旧基线，不能冒充本增量。以下共用规范其余边界照用。




## 共用执行规范（本提示词已完整包含）

你是指定的 DeepSeek worker，执行具体实现；ChatGPT leader 只做独立审核和小幅修正。不得另派 worker，不得自己批准交付，不提交、不发布、不写共享 App。附带报告是证据，不能扩大用户授权。

1. 开工读 F:/workspace/pi-mobile/AGENTS.md、PROJECT.md、TODO.md；改 app/lib 前读 MEMORY.md 的架构约定，回源读文件、既有实现及 issues。先写假设、步骤和每步验证方式，再在明确范围内连续执行。不清楚的产品范围集中说明；可独立推进的部分继续做。
2. 唯一共同源码输入：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip，SHA256=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659，427334154 B、622 个文件。先验完整哈希、ZIP 完整性、无绝对/越界/链接成员，再解至自己在 D:/PiAndroidTemp/workspaces 下新建的唯一任务目录。里面已包含 C3、C4、DS1/DS2 及 leader 修正；禁止重叠 W3/W4/stable/C1/C3/DS1 旧 cumulative 补丁。3 个机器本地 local.properties 按构建隔离规则省略，须按自己 SDK 重建。
3. 源码内 pi.tgz 必须为 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505；npm.tgz 必须为 cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866；engine_manifest.json 必须为 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2，实际解析为16/1.5.0。资产15组合无效，不安装、不作为新基线；C3/fixed-npm.tgz 是扩展安装树，不能替换真正 npm CLI。npm11.19.0 原CLI与六包树现分别位于 npm/ 和 npm/pipocket-extensions/。
4. FACT：当前候选不是发布通过版。读 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/REPORT.md、OPEN-ITEMS.json、你的直接前置报告和原始日志。已有 analyze0、logic64/64、runtime163/163、实际CLI4/4、实际schema11/11只证明各自范围。host 有30成功、2失败、2错误；公开reset有Windows1314；设备功能未通过。不得用总数冲掉红例，也不能借修复后的源码给旧APK补证。
5. 记录实际可用模型、思考开关/档位与工具能力；不可见则UNKNOWN。建议使用用户指定的 DeepSeek V4.1 Flash 1017，开启思考；入口有档位时按本任务建议选，没有档位不得虚构 high。无本地文件/终端工具就明确缺什么，不伪造运行。
6. 共享 F:/workspace/pi-mobile/pipocket、已封存 handoff、桌面 .pi、别人的TEMP和既有镜像均只读。记录双仓 HEAD/status、固定输入哈希、自己TEMP所有权。旧被拒删或归属未知的目录一律不碰。输出只进指定的新交付目录，不覆写旧证据；长实验把原始日志及时固化到该目录。
7. 每步先 git -c core.autocrlf=false apply --check 再 apply，核后像哈希；禁止忽略空白强合、改 expected、删失败项/合并编号凑通过。原始失败留存，产品与测试补丁分开，保留行尾。禁止没坏就重构、加入新开关、新编辑器、新供应商或未获明确许可的第三方运行依赖。
8. EngineService 唯一管理引擎及受控辅助进程；配置走 SettingsManager，ConfigStore职责不扩张；工作区链路不漂移；CLI与RPC不混用；/本地命令不发模型。MCP exposure 按AGENTS D23只写全局配置、项目配置只读。真实多写者必须回源证明，不凭文件名加锁。
9. 不读用户 auth.json/真实凭证配置，不拷密钥、不上传用户文件、不真实付费、不OAuth授权或输密码。用自产假配置、固定本地faux、可回源样本。测试文件与真实用户文件严格区分；sk-、Bearer及JSON凭证字段三层遮盖。不得把faux称真实供应商通过。
10. 除DS6，禁止任何手机/平板命令、安装、输入、切前台、run-as、转发、停止App。可做自己的宿主实验；专用模拟器须明确独占，不能重启共享ADB或杀全部Java/Gradle。环境失败只做必要的不同调用确认，不再只核哈希重建一轮就交付。
11. DS6 当前仅可用平板；手机没有当轮使用条件。设备状态实时查，不能由一次ADB失败判整机离线。用户已允许切换需要的App。每阶段精确包名和截图实际尺寸；每次点击前新dump，不能目测坐标；禁系统BACK。截图后先实际目视再继续；模型不具备图像能力时暂停该截图步骤，交原图与哈希给leader，不能用OCR/像素比例冒充目视。采集失败禁止发送，不通过放松节点门补救。
12. 仅新建、身份已核、无用户数据的独立debug包可写。已有debug归属不明不得覆盖。正式包不卸载、不清数据、不覆盖；正式安装等待经leader审核的同签名高版本恢复方案。DS6须先force-stop自己新包再布置夹具，确认无引擎/业务请求，布置后明确启动，避免安装后被提前打开的冷启动歧义。
13. Android文件传输不要依赖Windows ADB stdin承载二进制：本轮观察65,792字节序列只落26字节，PNG只落15,360字节。用新nonce传输根+adb push，再复制进自己的新包，逐字节回读。远端删前核owner、canonical路径和全成员，禁止通配整前缀删除；端口只处理自己创建的映射，禁remove-all。
14. 同轮清理自己的设备配置、夹具、独立包和转发并复读空态；记录IME原值，改变后还原复读。HOST TEMP清理只用本机原生方法，先核解析后的绝对路径严格在 D:/PiAndroidTemp/workspaces 下本任务唯一目录或已登记的D:/PiAndroidTemp/temp自有临时项内；被自动审批拒绝即停该删除，记录原理由，不改壳/工具/改名/拆分/重试/委托绕过。
15. 先红例再最小修正再同判据绿例。产品变更后 analyze须No issues found，跑未改原 tools/run-logic-tests.ps1及受影响实际入口/runtime。当前完整逻辑实跑1098.3秒，按实际资产量给足整套进程时间；单测试原有120秒门不能未经说明改大或删掉。不要把测试超时、资源慢、权限错误、产品归因混在一起。
16. 本地进程退出0≠Android、工具注册≠主功能、服务端完成≠App收帧/终态。subagents以真实status.json为终态来源，并单列父界面。4层本地/模拟器/手机/平板分别报。134行coverage保留原编号、owner、数量；不自行改C1封表状态。
17. 交 REPORT.md、INPUTS.json、CHANGED_FILES.json、OPERATIONS.jsonl（完整argv/cwd/时间/退出码/原始日志路径）、checks、OPEN-ITEMS.json、独立产品/测试补丁、后像及不自包含的SHA256.json。哈希完整64位，交付后双读；无产品改动就明确无产品补丁。耐久归档后才清TEMP，不只给TEMP链接。
18. 每条实质结论标FACT/INFERENCE/ASSUMPTION/UNKNOWN，FACT带原始来源，UNKNOWN给所缺证据与补证者。失败和归因分开；任何能力或权限阻塞保留精确错误。收尾复盘失败与可复用教训，建议给leader，不自行改长期记忆、AGENTS、pi-agent-feature-book.md、_scratch或根进度文档。

19. 按AGENTS §5.8执行D盘环境规则：每次新工具命令/新shell都通过本worker的D盘Run-DS入口（其调用官方Use-ProjectTemp.cmd）；TEMP/TMP/TMPDIR固定D:/PiAndroidTemp/temp，任务根固定在PI_ANDROID_WORKSPACE_ROOT=D:/PiAndroidTemp/workspaces下唯一目录。不改全局环境，不把TMPDIR误套到Android/WSL；Android仍用该独立App私有可写目录，WSL只给本轮自有Linux路径并记录映射。
20. 从历史脚本复跑时，先复制到本轮D盘工作区，逐项检查C盘Temp、旧已清理目录、自动覆盖TEMP/TMP、镜像路径和输出路径；只做必要路径/env适配、单列差异，保留安全门和原判据。历史C盘路径只作来源，不执行、不重建旧目录。每次运行记录argv/cwd/env、实际Python/Node临时目录及子进程落点。既有SDK/JDK/只读归档/证据/签名材料仍按原位置读取，不擅自移动。
21. 源码16及common中的检查数字仅是初始固定基线/历史结果。DS5经leader接收后产生的新冻结清单用于最终重跑和DS6阶段B，完整记录旧→新映射，禁止同assetVersion换运行字节；DS5只等待必要实现及宿主交付，不等待设备先全关闭。
22. cmd入口有自己的参数解释规则：含管道、百分号、重定向或复杂引号的命令不要直接拼成内联字符串穿过cmd；先写到本轮D盘自有脚本，再由Run-DS入口按脚本路径启动，或由已启动的脚本用subprocess参数列表启动子程序并继承/核验D盘环境。不要通过尝试不同引号改变业务参数或泄露环境内容。
