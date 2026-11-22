# DS5 当前完整派发提示词（2026-11-06）


**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启；入口有档位时选最高可用，未显示就记 UNKNOWN，不虚构 high。DS6 必须具备真实图像查看能力。

本文件是本 worker 当前唯一完整任务正文；替代旧提示词中的任务顺序与接收状态。原证据只读，成功标准/原断言不因重写提示词降低。先读本包 REVIEW.md 与 INPUT-VERIFY.json，再读自己直接前置。

本派发包也作为耐久只读输入；带输出的检查脚本/官方构建必须先复制到自己的 D 盘任务根再执行，不能覆盖本包或原封存的 JSON。Verify-Environment.py 可由入口直接执行，它只创建并删除自己的环境探针文件。

每次新命令/新 shell 都使用 `D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Run-DS5.cmd <程序及参数>`。先执行 `Run-DS5.cmd python -X utf8 -B D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Verify-Environment.py`。入口调用 AGENTS §5.8 的官方 Use-ProjectTemp.cmd；TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，自己的唯一任务根建在 D:/PiAndroidTemp/workspaces/DS5-<nonce>。旧脚本先复制到本轮 D 树，核旧路径及 env 赋值，复杂命令用脚本参数列表执行。F 盘固定输入/SDK/证据只读保留，最终新交付回 F 盘 handoff，不覆盖封存。


## 本轮立即执行：DS5阶段A，不等DS2完成

以下阶段安排覆盖旧正文中对“何时开始”的表述；旧正文中的安全边界和最终验收门保持。按自己唯一的新任务目录交阶段A，不覆盖既有交付；如果本会话已有同字节成果，核来源后复用，不重复做耗时构建。

1. 核输入和当前工作归属：读本包REVIEW/INPUT-VERIFY/FIXED-INPUTS/SCRIPT-IDENTITIES、DS1接收、DS4接收和DS3接收；记录每项源、补丁、实际bundle、测试后像完整hash及各自已接收范围。DS2可能已有在制/阶段材料；无作者正式交接与leader复审不得将其称为已接收。验收：先check再apply，冻结16基线不叠旧累计补丁；列出DS2待接收的具体文件、缺口、冲突点及责任人。
2. 在自己的D隔离树准备DS4已接收增量：固定两窄补丁与82成员运行包，按原任务的官方构建入口、43 schema、4个本地模块及外部依赖规则核验；确认npm CLI和六包独立闭包、powerline共同锁后像。验收：源码与实际dist/bundle/cli.js映射、前后文件hash及保留项可回源；已验证且字节相同的旧结果引用原证据，不重新声称执行。
3. 对已变更字节执行必要宿主入口：实际CLI/schema、涉及的SDK consumer、锁/配置及受影响runtime。DS1采用已接收Job-required工具后像，一安装用例一进程；不要把该入口通过当完整九文件/产品性能通过。验收：原判据、退出码、日志、失败和UNKNOWN分列；不缩120秒单用例门、不用240秒预算冒充产品性能。
4. 准备真实构建和最终组合：在自己的D任务根检查SDK/JDK/pub缓存、构建配置、候选证书/ABI及现有签名材料是否可用（只读签名材料，不输出口令/密钥）；设计最终APK内engine/lens/NOTICE/manifest/证书与源码的逐项绑定检查。验收：命令、参数、必要输入与缺失项可运行/可复核；不用正式设备，不覆盖共享构建镜像。
5. 若上述输入已足以提供新的有价值证据，可前台构建明确标记的隔离预检debug包，记录真实源码、所有资产、ABI、包名、签名、构建成功与ZIP/hash。任何引擎资产字节变化分配高于16的临时唯一assetVersion，避免重用版本号；预检身份保留在自己的任务树，不能交DS6作最终包或覆盖正式包。失败保留原日志，不复制旧残留APK冒充新包。无需仅为消磨等待构建重复包。
6. 用自产隔离canary准备失败交换、会话/配置保全和恢复方案的可执行骨架，核现有版本/证书；恢复配对的确切最终字节、版本、签名和实际失败交换必须等DS2和最终组合后重验。验收：可审的输入/步骤/证据表与目前未证项，不读用户auth或真实配置，不声称最终恢复包已完成。
7. 阶段A交REPORT/INPUTS/OPERATIONS/OPEN-ITEMS/完整hash与可复跑增量，清理自己独立D根并复读；产品补丁如无就明示。输出给leader/DS-R后暂停依赖DS2的冻结步骤，不阻塞已能做的工作。

## 阶段A后的依赖门

DS2正式交付后，由leader/DS-R回源复核其具体源码、资产与设备/宿主证据；只有必要修复与宿主门经leader接收，才能逐补丁check→apply、处理EngineService/资产重叠、完成最终源/资产/版本冻结。DS2的13工具或资源项若仍未闭环，逐项记录其实际状态与是否阻断，不可自行改为PASS/N/A。DS5完成最终构建与具体恢复配对并由leader接收后，交DS6唯一最终身份；不要等DS6全部验收后才冻结，避免循环依赖。


## 原完整任务：阶段A后按依赖门继续

**FACT 事实｜DS1当前接收更新**：DS1宿主Job必需入口接收保持；采用D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/IDENTITIES.json及其中files/entry/Run-IsolatedHostCase.ps1锁定的leader后像。所有运行必须Job，不用tree-only。该包与本包分别封存，不能用DS3脚本或元数据替代DS1入口。完整九文件/设备/性能仍缺相应证据。

**FACT 事实｜DS3当前接收更新**：R3b已按本包REVIEW.md接收为宿主测试工具；采用SCRIPT-IDENTITIES.json锁定的51后像和accepted-fixtures/faux-server-r2.mjs，不再等待DS3-R3/R3b返工。旧R1b/R2 C/D/E继续停用；本次接收只把R3b作为设备验收输入，不给设备盖章。DS1宿主入口接收保持；DS2产品实现、最终APK/恢复配对及设备原门不解除。




输出自己的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16/` 唯一新交付。你负责最终组合、真实构建和具体恢复包；当前可以准备，不能绕过未接收实现直接冻结。

1. 核 FINAL16 622文件/完整hash/ZIP安全，基线内容不再叠旧 cumulative。逐项建立“输入→leader接收范围→补丁前后像→最终源/包成员”表。验收：DS1-R4宿主Job必需入口已接收，采用DS1接收包锁定后像；DS2 R3不可运行候选不能合入；DS4 R2相同运行字节及已测SDK条件接收；DS3脚本按最新leader状态。
2. 可立即在隔离树接入 DS4 已接收 R1 run2 运行/源码窄补丁。固定运行 ZIP SHA256=ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87；源码补丁=4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c，运行补丁=631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc。耐久路径见本包 FIXED-INPUTS.json。验收：先check再apply、82成员相等链、原43schema/四本地模块与官方external规则保留，不能把测试shim当产品。
3. 用D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/build/run-safe-build-corrected.py 连同官方 build-current-runtime-bundle.mjs/official-oauth-load.ts，复制到自己的 D 构建目录后执行。leader只验证20个直接输入及8个缺失拒绝，未真实构建；仍核固定esbuild、package/依赖和实际官方输入。验收：预检在删旧bundle前失败；在一次性可重建树实际运行、后像/成员核验；不承诺传递全闭包或在共享树运行rmSync。
4. 实际产品入口 dist/bundle/cli.js，用官方归档入口真实重建；dist/core修改不能替代。核最终精确成员、旧chunks移除、43schema与4本地模块，实际CLI4/schema11/真实SDK与六包回归绑定最终字节。复用customTools探针时在自己的副本check/applyD:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS4-sdk-assertion.patch，再适配已清理的旧ROOT与原封存输出路径，不能覆盖原R2。验收：DS4原case1/2机制/完整tsc/可分发声明仍单列，不宣称全规范或全部类型通过；不改134行owner/status。
5. DS1宿主工具门已接收；等 DS2-R4 必要产品实现及 leader 接收，逐步合并最小增量。EngineService双通道env/settings helper/lens/debug query、powerline共同写锁/RPC不能互相覆盖。验收：三方回源归并、每步check/apply/后像；DS2 malformed Dart、错根tgz或旧kernel重包不得作为输入。
6. 核npm双闭包：真CLI11.19.0、CLI2406成员与扩展独立pipocket-extensions树，六包固定版本与powerline共同锁后像保留；原总17286成员是基线，如新数量说明差异。验收：最终归档逐成员内容/权限/链接、包完整性/许可，不能把扩展树替代真正npm。
7. 最终字节跑 analyze 零问题、原逻辑完整套件、相关runtime、新host缺口及资产失败交换/恢复。完整套件给足真实总运行时间，原单项120秒不偷偷改。安装类用例调度采用DS1接收包锁定的工具后像，一安装用例一进程；240仅宿主候选预算、staged flush RFC不接受。验收：整套与单例分列，Windows reset1314与已接受Linux/Android逻辑范围明确，红例未覆盖不称全绿。
8. 新任务镜像在D专属树，分步同步与前台构建，显式SDK/JDK/PUB_CACHE和作用域环境，不改全局或共享Gradle。验收：exit0且Built build才取产物，核非旧包、ZIP/ABI/签名/源码、APK内pi/npm/lens/manifest及NOTICE；全APK非lens许可闭包归你。静态预检不代替真实构建。
9. 统一分配新的引擎assetVersion>16并锁最终输入；独立lens版本按其manifest单列。准备具体正式候选与实际同签名恢复APK，versionCode/assetVersion须满足既有高版本覆盖/恢复约定，未确认值标建议不冒充批准；候选→失败交换→恢复的会话/配置canary在隔离数据集验证，不读用户auth。验收：源码、包、证书、ABI、旧新版本映射和恢复步骤可审；不擅自覆盖正式设备。
10. 给DS6唯一最终SOURCE/APK/ASSETS/CERT/ABI/脚本清单及矩阵；leader接收后才开设备阶段B，避免等设备全通过才冻结的循环。包与构建产物、装机时base.apk三处hash/ZIP双读，任何换包旧证据只归旧身份。根进度与十文档当前值只交窄补丁，自己不改共享文档/覆盖表、不提交发布。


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
10. 除DS6，禁止任何实体手机/平板命令、安装、输入、切前台、run-as、转发、停止App。可做自己的宿主实验；专用模拟器须明确独占，不能重启共享ADB或杀全部Java/Gradle。环境失败只做必要的不同调用确认，不再只核哈希重建一轮就交付。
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
