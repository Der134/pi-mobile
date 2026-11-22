# DS6 完整续做提示词：平板采集恢复与同包设备验收

**INFERENCE 推断｜模型设置建议**：DeepSeek V4.1 Flash 1017，思考开启；若入口支持档位，建议 high；必须有实际图像观察能力。这是本任务执行建议，实际模型/档位须自行记录，不宣称已独立验证。

**任务输出目录**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16/。若目录已有交付，新建有唯一后缀的子目录并在首份INPUTS登记；不覆盖旧文件。

## 本轮具体工作与验收

直接前置：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/tablet/全证据、CLEANUP.json、DEBUG-SEMANTICS.json、DEBUG-SEMANTICS-INVOKE-CALLS.json、MEMINFO-before-input.txt及FINAL16/APK.json。APK：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk，SHA256=59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a，192885617 B，包名com.pipocket.pipoc.lead.debug。这是debug验证包，不是正式release。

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

