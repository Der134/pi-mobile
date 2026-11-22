# DS6 当前完整派发提示词（2026-11-06）


**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启；入口有档位时选最高可用，未显示就记 UNKNOWN，不虚构 high。DS6 必须具备真实图像查看能力。

本文件是本 worker 当前唯一完整任务正文；替代旧提示词中的任务顺序与接收状态。原证据只读，成功标准/原断言不因重写提示词降低。先读本包 REVIEW.md 与 INPUT-VERIFY.json，再读自己直接前置。

本派发包也作为耐久只读输入；带输出的检查脚本/官方构建必须先复制到自己的 D 盘任务根再执行，不能覆盖本包或原封存的 JSON。Verify-Environment.py 可由入口直接执行，它只创建并删除自己的环境探针文件。

每次新命令/新 shell 都使用 `D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Run-DS6.cmd <程序及参数>`。先执行 `Run-DS6.cmd python -X utf8 -B D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Verify-Environment.py`。入口调用 AGENTS §5.8 的官方 Use-ProjectTemp.cmd；TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，自己的唯一任务根建在 D:/PiAndroidTemp/workspaces/DS6-<nonce>。旧脚本先复制到本轮 D 树，核旧路径及 env 赋值，复杂命令用脚本参数列表执行。F 盘固定输入/SDK/证据只读保留，最终新交付回 F 盘 handoff，不覆盖封存。


## 本轮立即执行：DS6平板阶段A，不等DS2完成

以下阶段安排覆盖旧正文中对“何时开始”的表述；旧正文的安全边界和最终同包验收门保持。你是唯一实体设备操作者。若本会话已完成相同身份的准备，核源后复用，避免重复装包或改用户设置。只将目前平板作为可用条件，手机保持UNKNOWN；实时检查不推断断开。

1. 检查当前设备可见性及独占/使用状态：用户已允许切换到目标应用；只操作已核身份的平板，自有任务包和自有端口。验收：明确设备标识、前台精确包名、当前方向的截图实际尺寸和任务包归属；发现设备由别的worker使用或目标包归属不明时停该动作、记录，不抢设备、不重启共享ADB。
2. 核FINAL16阶段A debug的路径、hash/ZIP/ABI/包名，作为采集探针的旧身份。仅在目标独立包不存在或确为自己任务所有时使用；不卸载/覆盖不明debug或正式包。若需要安装自己的测试包，安装后立即force-stop，再布置自己的假配置、owner/nonce，确认未启动引擎/业务后明确启动。验收：实装base.apk回读hash与输入一致；全部结果标旧身份/阶段A。
3. 解决真实UI采集链：沿现有AndroidCLI/uiautomator与Flutter语义桥定位只有5个节点的问题；每次点击前新dump、精确前台相等，截图用实际尺寸并目视；禁系统BACK/目测坐标/伪造节点/VM直接触发业务。验收：真实dump同时可识别引擎导航、composer、发送控件，提供原始dump/截图/观察。模型若不能实际看图，暂停该图像判据并将原图与hash交leader，不把OCR当目视；其他离线准备继续。
4. 采集可用后，在自有独立包中做本地/probe-state新nonce往返：核本地faux provider/model、session/leaf、空自有会话和无旧草稿，再做受控输入；工作区只走应用内选择器或/cd并回读真实cwd。验收：localProbe与modelSend分列，斜杠命令不外发，凭证/真实用户配置/付费模型不读不触碰。
5. 提前在自己的D根核已接收DS3 R3b 51脚本后像和accepted-fixtures，复制到自己树并审查脚本的设备、输出与清理路径；按SCRIPT-IDENTITIES和DS6-RUNBOOK-R3准备可执行的逐项检查表。验收：新旧脚本/ID、expected、截图审批与case轮次一致；early仍只可OPEN，工具已完成后的follow-up截断不冒称运行中取消。旧R1b/R2 C/D/E停用。
6. 整理阶段B实际取证模板：DS1页面首保存/共同锁/失败可见及恢复；DS2真实pi入口的13工具、LSP/诊断及reset canary；DS3 512000三卡/图片/取消/生命周期/status.json；DS4六包与配置重开消费。验收：每行需最终source/APK/assets/证书/ABI/会话/原始帧/截图/真实状态来源和失败/UNKNOWN关闭条件，手机与平板分列。
7. 同轮只清自己新增的探针配置、测试包、文件与端口并复读，若改IME则还原复读；不清别人的配置/历史/正式App。交REPORT/INPUTS/OPERATIONS/逐步原图与hash/OPEN-ITEMS/完整manifest，阶段A只声明采集可达性；未到的步骤写明确阻断与下一动作。

## 阶段A后的依赖门

DS2正式交付且关键实现经leader/DS-R复审，DS5将其与已接收输入合并并产生唯一最终source/APK/assets/证书/ABI及恢复配对；leader接收该冻结清单后，DS6才切换全套身份启动阶段B。重新核实包、session/leaf、脚本、截图和设备归属；旧16/preflight或DS2 R3重打包结果不转为最终包证据。正式覆盖及恢复依照既有同签名、高版本恢复配对门；缺手机时手机项目保持UNKNOWN，不阻塞在平板上能安全进行的独立采集。


## 原完整任务：阶段A后按依赖门继续

**FACT 事实｜DS3当前接收更新**：R3b已按本包REVIEW.md接收为宿主测试工具；采用SCRIPT-IDENTITIES.json锁定的51后像和accepted-fixtures/faux-server-r2.mjs，不再等待DS3-R3/R3b返工。旧R1b/R2 C/D/E继续停用；本次接收只把R3b作为设备验收输入，不给设备盖章。DS1宿主入口接收保持；DS2产品实现、最终APK/恢复配对及设备原门不解除。




输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16/` 唯一新交付。你是唯一实体设备操作者；当前仅平板条件，手机保持 UNKNOWN，不把模拟器或旧包结果代替它。

1. 阶段A先核设备可见性/归属、自己独立包状态和采集入口，不因一次ADB失败判全机离线，不重启共享ADB/他人服务。用户已允许切所需应用；切后精确前台包名相等、真实截图尺寸、每次点击前新dump。验收：实际目视截图，不用OCR/比例替代；没有图像能力停对应步骤交leader。
2. 原FINAL16阶段A APK路径与hash见FIXED-INPUTS.json，仅归旧包；核ZIP/ABI/包归属，不能覆盖不明debug/正式包。自己的新包安装后立即force-stop，再布置假provider/owner/nonce和夹具，确认无引擎业务后明确启动。验收：pm path拉base.apk与归档/镜像hash对应，APK中读pi/npm/lens/manifest，支持目录只核active marker/实际展开文件，不造tgz。
3. 恢复真实导航/composer/发送控件采集；原5节点、semanticsEnabled真但Android桥未出节点的问题不能当已修。沿App生命周期/UiAutomation/虚拟节点逐层定位，只修必要局部或交具体红例。验收：不目测坐标、不伪造dump、不降低节点门、不用VM直接业务调用绕过不可达UI、禁系统BACK。
4. 先做/probe-state新nonce本地往返，核实际自有本地faux model/provider/session/leaf、空会话与无旧草稿，再允许受控消息。目录选择或/cd必须通过真实workspace链，核cwd存在/nonce。验收：本地命令不当模型发送，真实用户配置与历史不读不改。
5. 阶段B严格等DS5新冻结与leader接收，将源码/APK/assets/版本/证书/ABI/脚本/配置期望整体切换。DS2 R3旧kernel重包、坏tgz不能用于新功能验收；DS4 SDK局部接收不能给设备盖章。验收：每个场景绑定同一冻结身份，恢复/暂停后重验实际包/会话；旧16结果仅旧身份。
6. DS1设备矩阵：真实设置页面首次保存及可见等待/错误/重试，helper冷启/共同锁预算、被杀回收、reset/再装/会话配置canary。验收：真实Future结束与UI链同时取证，不把Windows90秒或240秒预算当手机规格；失败可见，不宣称等待即成功。
7. DS2设备矩阵：实际引擎RPC与包选择、全部13工具、AST/原生路径、真实LSP确认/TS2322/defer/suppress、索引/graph终态、运行中激活及异常恢复、公开reset-canary。验收：工具层请求/响应/文件hash/终态与页面对应，不用直接shell成功、预激活或fallback冒充原请求；默认堆与六包冷启/峰值/稳态资源分测。
8. DS3设备矩阵：512000 large真实三卡各图/自己的FINAL/同toolCallId终态，无串卡；底部停止与显式停止、断流后同会话新轮、停止重启/后台恢复/真实PID启动代与旧代晚帧、subagent真实status.json及父页面。验收：使用本包SCRIPT-IDENTITIES指定的R3b已接收脚本，R1b/R2旧C/D/E继续停用；case_id/同轮防重发、启动后再取消、超时不降级、即时HOME前台、截图到确认无换卡、真实status均硬门。无真实迟到样本该行UNKNOWN。
9. 测512K语义label真实dump大小/耗时与页面，不先猜手机185秒原因、不截短产品/样本凑通过。DS4六包：powerline独立widget/queue/stash/偏好、ask四类与todo真实CRUD、websearch边界/受控联网、C4配置保存/清除/选择后重开消费；最终schema接口按DS5真实faux夹具测，不把包4213/CLI11当动态MCP全部支持。验收：帧、状态、页面同包对应，register不当功能通过。
10. 父/子进程内存/慢启动固定单位和采样，debug/正式分列；OOM/权限/系统限制保留原错，不改全局策略。正式覆盖须leader接受具体同签名高code/asset实际恢复配对与范围，当前不卸载/清数据/覆盖正式包。验收：debug不能代表正式升级恢复，手机仍缺当轮实证。
11. 测试同轮删除精确自有配置/夹具/包/转发并复读空态，若改变IME还原复读，不删他人probe或正式历史。二进制用nonce远端根+adb push并回读，禁Windows stdin二进制/forward remove-all。交原图目视、每次dump/动作、真实帧/会话/源包绑定、文件与资源数据。采集不可达停对应业务而继续独立离线工作，不只重复核哈希或放宽判据交差。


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
