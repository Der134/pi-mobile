# DS2 当前完整派发提示词（2026-11-06）


**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启；入口有档位时选最高可用，未显示就记 UNKNOWN，不虚构 high。DS6 必须具备真实图像查看能力。

本文件是本 worker 当前唯一完整任务正文；替代旧提示词中的任务顺序与接收状态。原证据只读，成功标准/原断言不因重写提示词降低。先读本包 REVIEW.md 与 INPUT-VERIFY.json，再读自己直接前置。

本派发包也作为耐久只读输入；带输出的检查脚本/官方构建必须先复制到自己的 D 盘任务根再执行，不能覆盖本包或原封存的 JSON。Verify-Environment.py 可由入口直接执行，它只创建并删除自己的环境探针文件。

每次新命令/新 shell 都使用 `D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/Run-DS2.cmd <程序及参数>`。先执行 `Run-DS2.cmd python -X utf8 -B D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/Verify-Environment.py`。入口调用 AGENTS §5.8 的官方 Use-ProjectTemp.cmd；TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，自己的唯一任务根建在 D:/PiAndroidTemp/workspaces/DS2-<nonce>。旧脚本先复制到本轮 D 树，核旧路径及 env 赋值，复杂命令用脚本参数列表执行。F 盘固定输入/SDK/证据只读保留，最终新交付回 F 盘 handoff，不覆盖封存。

## 当前任务、步骤及每步验收


输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R4/`，已有则唯一后缀。你已获隔离产品修复授权，无需再只交建议。当前 R3 不能接入，不能按“只补一次采集”执行。

1. 读本包 REVIEW.md、DS2-ARTIFACT-AUDIT.json、DART-CORRECTIONS.json，以及 R2/R3 封存原件。先把上轮运行/结束/清理原始日志耐久归档；只处理可证自己拥有的专用模拟器/包/转发，不接管其他人设备，不重试旧被拒清理。验收：当前 R3 无引擎/无工具结果如实保留，元数据错误追加勘误不改旧 raw。
2. 从 FINAL16 干净副本开始。leader 的 DS2-0001/0002 是相对 FINAL16 的替代候选，不叠加原 R3 0001/0002；先 check/apply，再核后像。它们仅修重复新增块、残缺声明和 dest/tools 对齐/普通文件占用拒绝，尚未接受堆实现。验收：先跑真实 dart analyze 零问题，不能用 node --check 或 Dart format 代替编译分析。
3. 沿既有 LensAssets→LensRuntime.environment→SgRunner 对齐唯一受管 tools 绝对目录，核 canonical/链接归属和 nativeLibraryDir 目标，拒绝已有普通文件/目录逃逸，不删除未知占用文件。leader候选的dest/tools只解决路径对齐：现有_matches拒绝资产树任意Link，必须补完整安装生命周期，不能全盘放松校验或接受任意链接。JS 原 0003 先回源再最小修正，不让相对/项目可控路径绕过信任过滤。验收：连续两次ensure不重复安装（安装次数/marker/成员字节有证据）、受管绝对路径工具发现正例、不存在/不可执行/项目不受信任等原安全负例，实际 lens 工具层红→绿，不以 shell 成功代替。
4. 资产生成恢复真实解包合同的统一 package/ 顶层，核成员路径/权限/链接/manifest 版本/哈希。跑实际 EngineAssetTransaction/LensAssets 冷装、修复、reset/再装与 canary 保留。验收：真实安装入口接受同一 tgz；不能只 tar 列表/写 marker 或 vm 直接解包冒充。
5. 按 R2 实际归档名映射13项目标 grammar 文本（TSX/TypeScript 可共用来源但逐分发路径说明），补齐当前12条 NOTICE_TEXT_MISSING，核全部18分发路径及 bash/yaml override。验收：逐 wasm hash→上游版本/提交→许可文本→最终notice成员；同一最终 tgz 的成员内容实际齐全，不能以17/18 lock或cue一份称13份完成。
6. 堆策略只限 EngineService 创建的引擎子进程，回源确认真实 RPC 和 CLI 两条通道，不用两个字符串锚点盲改。不引入任意整数新环境开关；保留用户显式 engine_args env 优先级，正确合并/保留合法既有 Node 参数和冲突规则。依据真实内存测量给必要最小默认策略，25%/512–1536只是待证候选，不自动获批。验收：两通道实际 env/argv、显式配置优先级、默认冷启/六包/峰值及资源不足准确终态；1536MB+4GB诊断条件不当设备规格。
7. 用修正后真实源码前台 Flutter 构建独立 debug APK，不在旧 APK 上只换 tgz。验收：analyze 零问题、原 logic 全套、受影响 runtime/安装用例；build exit0 且 Built build，源码/补丁后像、kernel或编译代码、lens tgz/manifest/native 与实际 APK 对应。APK 和精确源码/资产归档必须耐久列入清单，不只留 TEMP；签名成功不等于包含新 Dart。
8. 只用自有专用模拟器，先精确包/截图/新 dump 导航到引擎页，真实点击/回读状态并取得引擎进程与日志。启动失败分层定位安装、导航、引擎，不点击猜测的强制复位；需要重置只在自己的包且保持canary。验收：在业务发送前确认实际RPC主入口/包选择范围，不再把仅58字节事件文件作为工具证据。
9. 建真实合法项目，从实际应用 /cd 或选择器通过 WorkspaceManager→EngineService.cwdOverride→SessionManager.enterWorkspace，核 nonce/cwd/会话。原未预激活夹具在运行中激活，开受控诊断关联请求/响应/agent事件；不得用 session_start 预激活关旧缺口。验收：实际loop恢复、settled/restored/fixture_final，异常/中止 finally恢复样本且hash相同。
10. 在该实际 pi 主入口完成全部13工具：AST search、outline非空合理结构、replace预览不写/真实apply与恢复、symbol_search索引与project_report graph真实终态、LSP确认/TS2322/defer/suppress。导航 definition 与 documentSymbol fallback分列；6133按原blocking身份。验收：每行schema/请求/响应/isError/来源/写前后hash/终态，原wrong/no_server/五个只有错误红例保留，不降低expected。
11. 交App/扩展源码/生成资产与NOTICE分开窄补丁、最终字节、真实工具矩阵、资源原始数据、完整可复跑入口、REPORT/OPEN-ITEMS及封存。DS5统一引擎assetVersion>16；你可以用明确候选版本验证但不覆盖共享同号资产。实体平板归DS6，设备结果不由模拟器盖章，完整APK非lens许可交DS5。环境阻塞给具体错误并继续独立实现，不再仅核输入后称产品完成。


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
