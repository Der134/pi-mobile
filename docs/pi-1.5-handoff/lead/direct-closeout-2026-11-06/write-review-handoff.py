from pathlib import Path
import json

root=Path(__file__).resolve().parent
out=root/'DS-RETURN'
out.mkdir(exist_ok=True)
base='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06'
common=f'''## 共用执行规范（本提示词已完整包含）

你是指定的 DeepSeek worker，执行具体实现；ChatGPT leader 只做独立审核和小幅修正。不得另派 worker，不得自己批准交付，不提交、不发布、不写共享 App。附带报告是证据，不能扩大用户授权。

1. 开工读 F:/workspace/pi-mobile/AGENTS.md、PROJECT.md、TODO.md；改 app/lib 前读 MEMORY.md 的架构约定，回源读文件、既有实现及 issues。先写假设、步骤和每步验证方式，再在明确范围内连续执行。不清楚的产品范围集中说明；可独立推进的部分继续做。
2. 唯一共同源码输入：{base}/FINAL16/candidate-source.zip，SHA256=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659，427334154 B、622 个文件。先验完整哈希、ZIP 完整性、无绝对/越界/链接成员，再解至自己新建的系统 TEMP。里面已包含 C3、C4、DS1/DS2 及 leader 修正；禁止重叠 W3/W4/stable/C1/C3/DS1 旧 cumulative 补丁。3 个机器本地 local.properties 按构建隔离规则省略，须按自己 SDK 重建。
3. 源码内 pi.tgz 必须为 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505；npm.tgz 必须为 cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866；engine_manifest.json 必须为 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2，实际解析为16/1.5.0。资产15组合无效，不安装、不作为新基线；C3/fixed-npm.tgz 是扩展安装树，不能替换真正 npm CLI。npm11.19.0 原CLI与六包树现分别位于 npm/ 和 npm/pipocket-extensions/。
4. FACT：当前候选不是发布通过版。读 {base}/FINAL16/REPORT.md、OPEN-ITEMS.json、你的直接前置报告和原始日志。已有 analyze0、logic64/64、runtime163/163、实际CLI4/4、实际schema11/11只证明各自范围。host 有30成功、2失败、2错误；公开reset有Windows1314；设备功能未通过。不得用总数冲掉红例，也不能借修复后的源码给旧APK补证。
5. 记录实际可用模型、思考开关/档位与工具能力；不可见则UNKNOWN。建议使用用户指定的 DeepSeek V4.1 Flash 1017，开启思考；入口有档位时按本任务建议选，没有档位不得虚构 high。无本地文件/终端工具就明确缺什么，不伪造运行。
6. 共享 F:/workspace/pi-mobile/pipocket、已封存 handoff、桌面 .pi、别人的TEMP和既有镜像均只读。记录双仓 HEAD/status、固定输入哈希、自己TEMP所有权。旧被拒删或归属未知的目录一律不碰。输出只进指定的新交付目录，不覆写旧证据；长实验把原始日志及时固化到该目录。
7. 每步先 git -c core.autocrlf=false apply --check 再 apply，核后像哈希；禁止忽略空白强合、改 expected、删失败项/合并编号凑通过。原始失败留存，产品与测试补丁分开，保留行尾。禁止没坏就重构、加入新开关、新编辑器、新供应商或未获明确许可的第三方运行依赖。
8. EngineService 唯一管理引擎及受控辅助进程；配置走 SettingsManager，ConfigStore职责不扩张；工作区链路不漂移；CLI与RPC不混用；/本地命令不发模型。MCP exposure 按AGENTS D23只写全局配置、项目配置只读。真实多写者必须回源证明，不凭文件名加锁。
9. 不读用户 auth.json/真实凭证配置，不拷密钥、不上传用户文件、不真实付费、不OAuth授权或输密码。用自产假配置、固定本地faux、可回源样本。测试文件与真实用户文件严格区分；sk-、Bearer及JSON凭证字段三层遮盖。不得把faux称真实供应商通过。
10. 除DS6，禁止任何手机/平板命令、安装、输入、切前台、run-as、转发、停止App。可做自己的宿主实验；专用模拟器须明确独占，不能重启共享ADB或杀全部Java/Gradle。环境失败只做必要的不同调用确认，不再只核哈希重建一轮就交付。
11. DS6 当前仅可用平板；手机没有当轮使用条件。设备状态实时查，不能由一次ADB失败判整机离线。用户已允许切换需要的App。每阶段精确包名和截图实际尺寸；每次点击前新dump，不能目测坐标；禁系统BACK。截图后先实际目视再继续；模型不具备图像能力时暂停该截图步骤，交原图与哈希给leader，不能用OCR/像素比例冒充目视。采集失败禁止发送，不通过放松节点门补救。
12. 仅新建、身份已核、无用户数据的独立debug包可写。已有debug归属不明不得覆盖。正式包不卸载、不清数据、不覆盖；正式安装等待经leader审核的同签名高版本恢复方案。DS6须先force-stop自己新包再布置夹具，确认无引擎/业务请求，布置后明确启动，避免安装后被提前打开的冷启动歧义。
13. Android文件传输不要依赖Windows ADB stdin承载二进制：本轮观察65,792字节序列只落26字节，PNG只落15,360字节。用新nonce传输根+adb push，再复制进自己的新包，逐字节回读。远端删前核owner、canonical路径和全成员，禁止通配整前缀删除；端口只处理自己创建的映射，禁remove-all。
14. 同轮清理自己的设备配置、夹具、独立包和转发并复读空态；记录IME原值，改变后还原复读。HOST TEMP清理只用本机原生方法，先核解析后的绝对路径严格在自有系统TEMP内；被自动审批拒绝即停该删除，记录原理由，不改壳/工具/改名/拆分/重试/委托绕过。
15. 先红例再最小修正再同判据绿例。产品变更后 analyze须No issues found，跑未改原 tools/run-logic-tests.ps1及受影响实际入口/runtime。当前完整逻辑实跑1098.3秒，按实际资产量给足整套进程时间；单测试原有120秒门不能未经说明改大或删掉。不要把测试超时、资源慢、权限错误、产品归因混在一起。
16. 本地进程退出0≠Android、工具注册≠主功能、服务端完成≠App收帧/终态。subagents以真实status.json为终态来源，并单列父界面。4层本地/模拟器/手机/平板分别报。134行coverage保留原编号、owner、数量；不自行改C1封表状态。
17. 交 REPORT.md、INPUTS.json、CHANGED_FILES.json、OPERATIONS.jsonl（完整argv/cwd/时间/退出码/原始日志路径）、checks、OPEN-ITEMS.json、独立产品/测试补丁、后像及不自包含的SHA256.json。哈希完整64位，交付后双读；无产品改动就明确无产品补丁。耐久归档后才清TEMP，不只给TEMP链接。
18. 每条实质结论标FACT/INFERENCE/ASSUMPTION/UNKNOWN，FACT带原始来源，UNKNOWN给所缺证据与补证者。失败和归因分开；任何能力或权限阻塞保留精确错误。收尾复盘失败与可复用教训，建议给leader，不自行改长期记忆、AGENTS、pi-agent-feature-book.md、_scratch或根进度文档。
'''
(out/'COMMON.md').write_text(common,encoding='utf8')
jobs={
'DS1':('首次安装时限与共同锁续做','high/最高可用',f'''直接前置：{base}/DS1/REPORT.md、{base}/FINAL16/host-RESULT.json、host.stdout.jsonl、FIXTURE-PREP.json，以及源码中两个失败测试。

1. 核共同输入和原34项逐项结果。判据：把17/18/46/47及其测试名、120秒原门和实际时序列清，不说“4个锁缺陷”。
2. 单独复现 ds1_r2_exception_host.dart 的fresh、leader_settings_closeout_test.dart 的first-save。保留真实最终资产；每个case用新进程与新目录，记录提取进度、文件数/字节、CPU/墙钟、安装guard和完成/失败时间。判据：区分真正超过预算、异步任务在超时后继续、随后case受guard污染，不能先增大timeout。
3. 回源 EngineSetup、EngineAssetTransaction、EngineService、SettingsManager 和真实档案，确认首保存在准备运行时前后均未裸写、未驻留启动、未模型请求。判据：实际持锁进程仍活时字节不变，失败可见；恢复后双方字段都在；helper取锁预算/收尾预算仍分别验证。
4. 如确认产品解包存在可修的重复读写或错误等待，只做有红例支撑的最小修正。不得裁掉真实资产、改成假小包或提前预装后声称首次保存通过。若只是测试运行预算问题，交明确的“门本身是否产品要求”分析和独立预算修改建议，未经leader接受不把原120秒改绿。
5. 查取消/失败后的安装guard是否按真实Future结束再释放；若有实际产品残留，先独立红例，再修；不为Flutter test超时一概重写安装器。判据：后续新case不被上一未完安装污染，原异常分类保留。
6. 用最终字节复跑真实pi/powerline/App共同settings及auth/MCP相关交错，保留auth30s stale与settings/MCP10s区别；不改已通过的bundle补丁。判据：现有4个实际CLI合同及原红例仍绿。
7. 有产品修改则完整检查；只有实验/预算建议则不无故重建APK。交给DS5窄增量、受影响模块、是否需重建实际bundle、是否需更高assetVersion。Android首次保存和资源归DS6，Windows慢不当Android通过。

关闭：原34项按原合同无未解释失败，预算决策明确；真实持锁/恢复证据完整。若仍有120秒红例，交可复现原因和最小产品修复，不能自己批准预算放宽。
'''),
'DS2':('lens公开重置、13工具与许可闭包','high/最高可用',f'''直接前置：{base}/DS2/REPORT.md、REPLAY.md、PATCH-VERIFICATION.json，{base}/FINAL16/reset-RESULT.json，固定lens资产/原C2许可证据。

1. 核最终source内lens tgz=de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563，native libast_grep.so=ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def。判据：成员/版本/ABI/构建与许可来源可逐字节追到，不把配置声明当运行。
2. 读FINAL16公开reset失败：真实Link.createSync在Windows errno1314。判据：把权限失败与保留/恢复逻辑分开；不改Windows全局策略、不提权、不把Link换成假成功。用已有可运行Linux宿主或独占Android模拟器跑同一个实际公开reset入口，保持原canary和状态保留断言；不可达就给精确能力条件。
3. 复用DS2封存R2+direct窄补丁，严格按REPLAY重建完整脚本；files/不是可直接运行的全树。判据：8文件补丁check/apply后像匹配，原安全负例/真实卡语义/nonce和owner门仍成立。
4. 在专用模拟器执行实际pi主入口与App托管路径，验证独立lens根优先、包选择范围、冷安装/缺文件修复/重置/再装。保留新旧隔离既定策略，不无界保留所有历史副本。判据：相同输入用户/项目状态不丢、不是PATH碰巧找到别的版本。
5. 真正执行13工具矩阵，每项记参数schema、请求/响应、文件前后哈希、定义/诊断来源、LSP确认和终态；写操作仅限自产样本并恢复。真实TS2322、defer、suppress以及AST/WASM必须在Android成立，no_server/未确认文件不得填零问题。
6. 核15个缺常见许可证文件的crate及全部实际分发closure，锁源码提交、license表达式、必要文本/NOTICE和依赖关系；网络只取官方/原项目来源。判据：固定实际APK/资产里的每个分发成员都有合法来源映射，未取到写UNKNOWN，不凭crate声明完成许可审查。
7. 把13工具和公开reset设备步骤交DS6；本worker不碰平板。若改引擎模块，交DS5源码级增量+需要真实bundle重建的清单；若改独立lens资产，单列版本/manifest/hash，不覆盖schema9修正。

关闭：可执行路径、13实际工具、真实语言服务/诊断、重置状态保留、许可闭包分别有证据；实体平板层等待DS6同一冻结包，手机保持未验证。
'''),
'DS3':('large、取消与生命周期续做','high/最高可用',f'''直接前置：{base}/DS3/REPORT.md、candidate-script-source.zip（SHA256=37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd）、FINAL16/runtime-RESULT.json、tablet/DEBUG-SEMANTICS.json与C3-R4既有large原始证据。

1. 以FINAL16源码复原自己的候选，DS3脚本用已封存direct版，不用旧R2直接上机。判据：37ae脚本档案成员吻合；localProbe与modelSend分开计数，只有新nonce、实际App当前session/model/leaf允许发送，不能扫描历史猜当前。
2. 先阅读已有真实宿主large约8秒完成及设备185.17秒未完成，两者各自SKU与源码哈希单列。判据：不重复堆旧修复，不以Windows通过抹掉手机失败，也不把当前平板安装验证当large通过。
3. 在自己的可运行宿主用真实Node→EngineService→SessionManager→ChatReducer及固定HTTP/流式夹具复现512000参数；逐段测首帧、参数拼接、解析、工具开始/更新/结束、终稿归并、图片持有、页面布局/语义。保留原帧和响应hash且脱敏，性能观测不改载荷。判据：三卡/各自FINAL/各图/耗时与同一会话toolCallId绑定，迟到/串卡/截断不得计通过。
4. 若出现卡点，先最小红例定位到具体阶段，再改必要行；不关闭诊断、删除图片、缩小参数或把并发改串行凑完成。诊断保真代码已在候选，不重叠旧patch。判据：同载荷绿例与原304回放/相关runtime不退化。
5. 准备取消direct和底部停止、服务端断流、显式停止引擎/重启、旧代帧、后台/恢复脚本。每种终态单列父端卡片、subagent真实status.json、进程与持久数据，不能只看runner exit。判据：取消后三卡仍可关联，后续新会话/新代不被旧帧修改。
6. 当前UI采集失败只交DS6修；禁止绕开采集门直接VM调用业务发送或目测点击。debug语义handle只属于测试观察，不是业务功能证据。脚本要保留首次发送前空会话门、续跑身份/安装身份/PNG门、未知草稿保护。
7. 交DS6本地faux与精确场景/时限/原图要求，交DS5只基于FINAL16的产品与测试窄增量、源码后像和需回归项。没有新红例时无产品补丁；不要为收数重写会话系统。

关闭：large与取消/恢复均须同一冻结APK真实设备帧、当前会话和可见页面对应；本worker可关闭本地缺陷，不自行关闭手机/平板层。
'''),
'DS4':('六包主功能与配置消费者核验','high',f'''直接前置：W1/W4、C4-R1/C4-R2原始消费者证据，{base}/FINAL16/REPORT.md、{base}/ASSET16-SOURCE-CHANGES.json、{base}/NPM-V2-REPACK.json、{base}/BUNDLE-V2/ROUTE-POLICY.json，以及lead/schema-nine-fix/REPORT.md与原九项watched结果。

1. 从真正的npm.tgz检查CLI与nested extensions双闭包；六包精确版本及powerline最终index.ts hash=ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973。判据：不退回未加共同writer锁或未加RPC出口的原powerline。
2. 建FEATURES.json：每包核心操作、加载、真实调用、帧、App可见、Android、物理设备分层。第7magpie不扩入；现有包注册24工具/42命令历史不是此包功能通过。
3. 真正验证powerline的模型/上下文/成本/cwd/git widget、独立key队列、禁用后不复活、切会话/重启及stash/editorText往返。判据：真实扩展出口对应实际消费者，App自带统计不能替代；保留用户偏好与草稿，不覆写DS1锁。
4. 检查models/engine_args/mcp等实际写者与消费者，逐个回源证明跨进程竞争是否存在；已修settings/auth/MCP共同事务先继承，不另造writer。判据：不是“文件名像配置”就加锁，也不能以进程内队列代替确有的跨进程合同；需改共同写入口时先交DS1接口。
5. 沿C4原44路径及两行原编号，用自产假provider/model字段做原值→UI保存/清除/选择→落盘→重开消费。已有provider/model组件fixture已改为实际passthrough写入，不能改回skip以假过。判据：具体消费者真实读到新值；没有消费者的范围如实登记，不新增编辑器凑数。
6. web-access真实包做web_search/fetch_content/source_check与实际RPC可见性，受控本地源和无需凭证公开网络分别报；/curator只是workflow，/websearch可能triggerTurn，只用faux。ask四类对话框、并发/timeout、todo自有probe CRUD均给帧→应答→结果；subagents/lens由DS3/DS2，不拿guide顶主功能。
7. schema九反例的包级4213套件证据与本轮CLI11是两种范围，不能说11涵盖九个原反例。原1/2 format和3 vocabulary需要外部meta注册表；pi-ai实际compile调用不暴露schemas注册表，原报告已明确。先逐原编号映射到本轮实际输入/已继承哈希；沿真实动态MCP/outputSchema消费者调查该注册表能否按现有接口到达。如果存在接口，做实际三项红绿；如果不存在，交精确接口缺口和最小方案给leader，不添加远程自动取schema、注册编辑器或虚构支持。其他九项原expected不改，不能扩大成“全部JSON Schema规范通过”。134行原owner/状态由leader接收证据后决定，你只交逐行证据补丁。
8. 向DS6交页面与组件验收步骤，向DS5交只基于16的窄增量和按包回归清单；不碰设备、不自动启用用户包、不新增依赖或供应商。

关闭：六包各层与配置消费者有真实证据，缺真实外部授权的项列UNKNOWN；第二期文档预览与明确进模型仍保留，不能借一期把它删去或改成只读。
'''),
'DS5':('最终组合、构建与恢复方案','high/最高可用',f'''直接前置：{base}/FINAL16/REPORT.md、SOURCE-ARCHIVE.json、CHANGED_FILES.json、APK.json、product-code-PATCH-CHECK.json、tests-PATCH-CHECK.json，BUNDLE-V2/BUILD.json及实际CLI/schema证据。

1. 先只核并隔离重建16，不叠旧累计patch。判据：622成员、pi/npm/manifest hash与本提示一致；13产品文件、31测试文件累计patch仅供对原C3审阅，不能再apply到16。
2. 复核资产15无效事件与修正。npm CLI原2406成员保留，六包只加到npm/pipocket-extensions；最终17286 tar成员，CLI11.19.0及bin/npm-cli.js/lib/cli.js必须实际存在。判据：归档成员字节/权限/链接无无意变化，两个依赖闭包无覆盖。
3. 实际产品入口是dist/bundle/cli.js，不是只改dist/core或node_modules。任何引擎增量必须用已归档官方build脚本与固定esbuild重建真实bundle，保留43个schema输入与四个锁/route模块；对最终tar核精确82成员或说明新数量，删旧chunks不能混包。判据：官方规则/外部包规则不漂移，重建后实际CLI4、schema11及Android路由都按最终字节验证。
4. 等leader接受DS1/2/3/4窄增量后逐步check→apply→后像比对；重叠由回源三方归并，保留所有公开合同，不整文件覆盖。EngineService重叠点为双通道env、settings helper、lens、debug query；powerline RPC和共同writer不能互相覆盖。
5. 在最终冻结源码只跑必要完整检查：analyze0、原logic64、新host缺口、相关runtime、真正资产恢复。当前64套件1098秒，不能缩超时后猜失败。30/34 host及Windows reset1314不自动豁免；需要环境修复或经leader明确接受的测试预算解释。
6. 用新隔离构建镜像、分步同步与前台构建；显式SDK/JDK22/PUB_CACHE。现有记录的用户AndroidStudio .home问题用作用域LOCALAPPDATA解决，不改全局配置。只有exit0和Built build才复制，再验与上一有效/无效包不同、ZIP、ABI、实际assets、签名和源码身份；不能复制残留旧APK。
7. 资产16已经作为候选消耗。pi/npm实际字节再改则更高assetVersion，禁止同号换字节。独立lens版本按其manifest管理；App-only改动明确不伪装资产更新。正式包与恢复包versionCode均应高于各自前置，恢复assetVersion高于候选，签名同源；禁止把降版本或asset13/14历史恢复探针当最终恢复APK。
8. 准备具体可审的正式候选/恢复配对方案与实际恢复包，按已有明确版本约定填写；未获版本决策的值只作建议，不虚构“用户已批准”。在隔离数据集验证候选→失败交换→旧资产/会话/配置保全，再把同签名覆盖/设备部分交DS6；不读取或复制用户auth。
9. 向DS6交唯一最终source/APK/asset/证书/ABI哈希和场景矩阵；每个改变后的APK使旧设备结果只归旧包，不能串SKU。根进度/覆盖表/十文档当前值只交窄补丁给leader，不直接改共享仓或提交。

关闭：最终字节所有阻断明确关闭、正式恢复对可验证，设备证据由DS6同源返回。当前独立debug包仅验证材料，不可包装成正式发布。
'''),
'DS6':('平板采集恢复与同包设备验收','high；必须有实际图像观察能力',f'''直接前置：{base}/FINAL16/tablet/全证据、CLEANUP.json、DEBUG-SEMANTICS.json、DEBUG-SEMANTICS-INVOKE-CALLS.json、MEMINFO-before-input.txt及FINAL16/APK.json。APK：{base}/FINAL16/pipocket-engine16-lead-debug.apk，SHA256=59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a，192885617 B，包名com.pipocket.pipoc.lead.debug。这是debug验证包，不是正式release。

阶段A可先行，仅为解决采集，不代表设备功能验收：
1. 现查平板与独占条件。本轮曾见serial02888C1205441540、3200×2136横屏；当前要重读。leader本轮独立包、nonce传输树、18886 reverse、VM forward及本地server均已清除。判据：原com.pipocket.pipoc和.debug仍只读，.lead.debug应不存在；若意外已存在则查归属，不能直接覆盖。
2. 安装前重验APK/ZIP/hash/ABI，安装后拉base.apk核三处相同。立即force-stop自己新包，再布置自产假provider、固定六包与probe-owner，确认未有引擎/业务请求，再明确启动。判据：不再使用“安装后肯定未启动”的假设；本轮实际app进程早于部分夹具布置，冷启动因果未证明。
3. 先恢复无输入采集：AndroidCLI layout实际只有5个外层节点，native uiautomator dump曾无XML；截图有实际页面。Flutter绑定semanticsEnabled实读原本true，持有既有ensureSemantics handle后仍未恢复，因此不能再把“语义没开”写成根因。VM evaluate另有无编译服务错误，和业务错误分开。判据：精确目标包、真实尺寸、当前新dump含引擎导航及composer/发送按钮；原DS3节点/前台/PNG门保持。
4. 从自己新包干净停止→启动、现有AndroidCLI/UiAutomation会话、原始Flutter语义与Android虚拟节点桥接逐层取证，不修改系统无障碍全局设置、不停止不明归属服务。优先最小生命周期/工具会话修正；若需App代码，先红例与必要行说明交leader。禁止目测坐标、伪造dump、降低5节点门、VM直接触发业务以绕过不可达UI。
5. 采集成功后先只做本地/probe-state新nonce往返：证明实际App当前model/provider/session/leaf、空自有会话与无遗留草稿；localProbe不是modelSend。模型必须是新包自有本地faux。此阶段得到的资产16结果只归本包，不提升最终发布状态。

阶段B等DS5最终包与leader明确接收后执行：
6. 一次只占一台平板；手机尚不可用，不伪造手机通过。固定最终APK/source/assets/证书及设备ABI，建立新owner/session/nonce。使用已修DS2与DS3完整脚本；截图每张先目视，暂停恢复重验APK与当前会话身份。
7. 按DS1验证首次保存/共同锁冷启动/恢复与helper实际预算；按DS2执行13工具、真实LSP诊断/defer/suppress、公开reset保留canary、版本/原生路径/资源；按DS3做512000 large、三卡图片终态、取消两入口、断流、停止/重启/旧代帧/后台恢复；按DS4执行六包主功能和真实配置消费者。每项用例绑定同一APK/真实会话/帧与页面，不能只看工具注册或服务端完成。
8. 测慢启动与峰值/稳态内存、父进程/子进程，单位与采样方式固定。dumpsys meminfo与VM进程虚拟内存不同指标不混；debug与正式性能分别标记。发现OOM/权限/后台限制记录实际错误，不自改系统策略。
9. 只有DS5经leader接受的恢复配对与范围才可做正式覆盖；否则只独立包，正式数据一律不动。实测候选/恢复的同签名、更高code/asset与前后会话/配置保全，不能从本地恢复推断设备可回滚。
10. 同轮精确清理自己新增配置、测试包/目录/转发、恢复IME并复读；不删正式历史或别人probe前缀。交原图/目视记录、逐步命令、真实帧、设备状态、源/APK/会话绑定表与每个UNKNOWN关闭条件。

关闭：阶段A只关闭采集可达性；阶段B才能关闭相应设备项。没有手机条件的行继续UNKNOWN。不可达时交“具体哪层缺证据+最小下一步”，不再重复若干只核哈希的交接轮次。
''')}
for key,(title,level,body) in jobs.items():
    text=f'''# {key} 完整续做提示词：{title}

**INFERENCE 推断｜模型设置建议**：DeepSeek V4.1 Flash 1017，思考开启；若入口支持档位，建议 {level}。这是本任务执行建议，实际模型/档位须自行记录，不宣称已独立验证。

**任务输出目录**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/{key}-after-lead16/。若目录已有交付，新建有唯一后缀的子目录并在首份INPUTS登记；不覆盖旧文件。

## 本轮具体工作与验收

{body}

{common}
'''
    (out/(key+'.md')).write_text(text,encoding='utf8')
readme=f'''# leader资产16续做派发

**FACT 事实**：本目录把尚未关闭的工作交回不同DS worker；leader本轮已完成的资产/组合/验证包见[完整报告]({base}/FINAL16/REPORT.md)。当前不是发布通过；资产15无效，16是共同候选。每个DS文件已含完整共用约束，可分别完整复制，不需再拼接旧提示词。

| Worker | 工作 | 前置/并行 | 建议思考 |
|---|---|---|---|
| [DS1]({base}/DS-RETURN/DS1.md) | 首次安装120秒红例、共同锁 | 宿主先行，可与2/3/4并行 | 开启，最高可用 |
| [DS2]({base}/DS-RETURN/DS2.md) | lens reset/13工具/许可 | 宿主或独占模拟器；真机交6 | 开启，最高可用 |
| [DS3]({base}/DS-RETURN/DS3.md) | large/取消/生命周期 | 宿主定位；真机交6 | 开启，最高可用 |
| [DS4]({base}/DS-RETURN/DS4.md) | 六包和配置消费者 | 宿主先行，写者交1 | 开启，high可用时 |
| [DS5]({base}/DS-RETURN/DS5.md) | 组合/最终构建/恢复对 | 可先核16；等leader接收1–4增量后冻结 | 开启，最高可用 |
| [DS6]({base}/DS-RETURN/DS6.md) | 平板采集与设备验收 | A采集可先行；B等5最终包；唯一设备操作者 | 开启，须能看图 |

**FACT 事实**：当前用户只提供平板条件；本轮独立测试现场已释放，实际可用性由DS6开工现查。工作允许并行不等于自动创建会话；用户自行复制派发。

**UNKNOWN 未知**：手机、真实OAuth/外部授权、正式覆盖/恢复、文档第二期尚无完整新验收。DS7文档解析探针/DS8文档产品继续保留原目标（手机/平板、本地文字/图片预览、用户明确发送模型）；一期未通过前不混入App产品修改，第二期再按接受的冻结源码更新派发，不沿用资产13基线。

**INFERENCE 推断**：模型建议按任务风险取思考档，不据此断言模型已能访问本地工具或观察图像；缺能力须如实登记。
'''
(out/'README.md').write_text(readme,encoding='utf8')
print(json.dumps({'workers':list(jobs),'eachIncludesCommon':True,'directory':str(out)}))
