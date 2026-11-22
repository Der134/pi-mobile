# DS5 完整续做提示词：最终组合、构建与恢复方案

**INFERENCE 推断｜模型设置建议**：DeepSeek V4.1 Flash 1017，思考开启；若入口支持档位，建议 high/最高可用。这是本任务执行建议，实际模型/档位须自行记录，不宣称已独立验证。

**任务输出目录**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16/。若目录已有交付，新建有唯一后缀的子目录并在首份INPUTS登记；不覆盖旧文件。

## 本轮具体工作与验收

直接前置：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/REPORT.md、SOURCE-ARCHIVE.json、CHANGED_FILES.json、APK.json、product-code-PATCH-CHECK.json、tests-PATCH-CHECK.json，BUNDLE-V2/BUILD.json及实际CLI/schema证据。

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


## 共用执行规范（本提示词已完整包含）

你是指定的 DeepSeek worker，执行具体实现；ChatGPT leader 只做独立审核和小幅修正。不得另派 worker，不得自己批准交付，不提交、不发布、不写共享 App。附带报告是证据，不能扩大用户授权。

1. 开工读 F:/workspace/pi-mobile/AGENTS.md、PROJECT.md、TODO.md；改 app/lib 前读 MEMORY.md 的架构约定，回源读文件、既有实现及 issues。先写假设、步骤和每步验证方式，再在明确范围内连续执行。不清楚的产品范围集中说明；可独立推进的部分继续做。
2. 唯一共同源码输入：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip，SHA256=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659，427334154 B、622 个文件。先验完整哈希、ZIP 完整性、无绝对/越界/链接成员，再解至自己新建的系统 TEMP。里面已包含 C3、C4、DS1/DS2 及 leader 修正；禁止重叠 W3/W4/stable/C1/C3/DS1 旧 cumulative 补丁。3 个机器本地 local.properties 按构建隔离规则省略，须按自己 SDK 重建。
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
14. 同轮清理自己的设备配置、夹具、独立包和转发并复读空态；记录IME原值，改变后还原复读。HOST TEMP清理只用本机原生方法，先核解析后的绝对路径严格在自有系统TEMP内；被自动审批拒绝即停该删除，记录原理由，不改壳/工具/改名/拆分/重试/委托绕过。
15. 先红例再最小修正再同判据绿例。产品变更后 analyze须No issues found，跑未改原 tools/run-logic-tests.ps1及受影响实际入口/runtime。当前完整逻辑实跑1098.3秒，按实际资产量给足整套进程时间；单测试原有120秒门不能未经说明改大或删掉。不要把测试超时、资源慢、权限错误、产品归因混在一起。
16. 本地进程退出0≠Android、工具注册≠主功能、服务端完成≠App收帧/终态。subagents以真实status.json为终态来源，并单列父界面。4层本地/模拟器/手机/平板分别报。134行coverage保留原编号、owner、数量；不自行改C1封表状态。
17. 交 REPORT.md、INPUTS.json、CHANGED_FILES.json、OPERATIONS.jsonl（完整argv/cwd/时间/退出码/原始日志路径）、checks、OPEN-ITEMS.json、独立产品/测试补丁、后像及不自包含的SHA256.json。哈希完整64位，交付后双读；无产品改动就明确无产品补丁。耐久归档后才清TEMP，不只给TEMP链接。
18. 每条实质结论标FACT/INFERENCE/ASSUMPTION/UNKNOWN，FACT带原始来源，UNKNOWN给所缺证据与补证者。失败和归因分开；任何能力或权限阻塞保留精确错误。收尾复盘失败与可复用教训，建议给leader，不自行改长期记忆、AGENTS、pi-agent-feature-book.md、_scratch或根进度文档。

