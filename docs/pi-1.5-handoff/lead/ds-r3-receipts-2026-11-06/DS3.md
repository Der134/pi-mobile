# DS3 当前完整派发提示词（2026-11-06）


**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启；入口有档位时选最高可用，未显示就记 UNKNOWN，不虚构 high。DS6 必须具备真实图像查看能力。

本文件是本 worker 当前唯一完整任务正文；替代旧提示词中的任务顺序与接收状态。原证据只读，成功标准/原断言不因重写提示词降低。先读本包 REVIEW.md 与 INPUT-VERIFY.json，再读自己直接前置。

本派发包也作为耐久只读输入；带输出的检查脚本/官方构建必须先复制到自己的 D 盘任务根再执行，不能覆盖本包或原封存的 JSON。Verify-Environment.py 可由入口直接执行，它只创建并删除自己的环境探针文件。

每次新命令/新 shell 都使用 `D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/Run-DS3.cmd <程序及参数>`。先执行 `Run-DS3.cmd python -X utf8 -B D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/Verify-Environment.py`。入口调用 AGENTS §5.8 的官方 Use-ProjectTemp.cmd；TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，自己的唯一任务根建在 D:/PiAndroidTemp/workspaces/DS3-<nonce>。旧脚本先复制到本轮 D 树，核旧路径及 env 赋值，复杂命令用脚本参数列表执行。F 盘固定输入/SDK/证据只读保留，最终新交付回 F 盘 handoff，不覆盖封存。

## 当前任务、步骤及每步验收


延续已经派出的 DS3-after-lead16-R2，不重复建立另一条并发任务。若当前会话已在做则用本提示词核漏，不覆写旧封存。输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R2/` 唯一新交付；无产品修改、无设备操作。直接前置为 DS3 R1b 及 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md`。

1. 固定脚本基线 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate-script-source.zip`，SHA256=37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd；原件只读，复制本轮D树。按R1b双补丁逐步check/apply核51后像，先复现该次leader的repro-ds3-r1b.py。验收：原37负例保留，目标门的实际错误通过须用同判据转拒绝，不用缺记录/AttributeError或任意异常计绿。
2. Case C 原三卡无终态/无图/会话绑定失败不得PASS；工具已开始后的中断、图片/参数/同toolCallId真实终态、同会话后续成功轮是硬门。旧早截断空arguments/no toolResult仅狭窄运输观察，图片/label未知不能check=true吞进总PASS。必要字段不可判定输出OPEN/BLOCKED及非通过退出码，不用新协议契约替换原场景。验收：缺卡图、错参数/工具名、每卡串FINAL-A/B/C、7张重复旧卡均在对应目标门拒绝，卡数量不被set去重掩盖。
3. 对每逻辑轮区分scenario/round/mode并持久化，保留同轮重发拒绝。修cases._next_round在sent已写而phaseIndex未推进时分配新轮的问题；跨进程恢复复用原记录。验收：D3/D8、E3/E5两轮各发送一次，断点恢复不重发、不清sends/换nonce绕过，旧轮不被新轮覆盖。
4. D/E终态与截图恢复都需连续稳定观察；D11/E7超时不得拿末快照_accept通过。C4 stable.cardHashes与_reobserve层级一致，截图审批前后/暂停恢复重核同轮卡数量/内容/图片以及nonce/APK/run/会话/逻辑轮全部身份。验收：terminalTimeouts却PASS、截图后换另一组三卡、错非空arguments均拒绝，同截图sha不能批准不同状态。
5. HOME操作前紧邻输入重核精确前台；进程查询失败/超时/空输出不标known=True，不凭任意node/libnode子串识别引擎。停止须原PID+startTime/argv/所属路径/归属实际消失，旧PID reparent到PID1仍活拒绝，同PID不同代重核完整身份。验收：D恢复后新轮与E最终轮有终态截图/暂停确认；真实CLI正反例记录零错误输入。
6. E已完成轮重启只证明已完成轮隔离；设备旧代迟到帧无实证继续UNKNOWN，不将宿主注入改称设备。faux仅加不含正文/凭据、绑定本轮的deliberateDisconnect/响应长度/hash/结束标志元数据；字段缺失/跨轮错序拒绝。原始JSONL与脱敏投影分标，仅受控自产且确认无凭据的原始夹具可回放，损坏JSON的脱敏文本不得冒充协议证据。验收：真实Node链与CLI兼容，不以手写JSON冒充整链。
7. 重做9项红→绿并核确切拒绝原因，运行37原负例、真实CLI跨进程正向/暂停续跑/新增负例。SIMULATED与真实分层，模拟人工审批不称目视；555记录应标554事件+1RPC响应。验收：全CLI与持久状态门，不只单函数局部绿。
8. baseline必要窄修与新增C/D/E分开补丁，不强求add-only保留旧漏检；交可复跑源、输入/后像/hash、原raw、更新DS6手册。512K语义开销、subagent真实status.json、实体large/取消恢复仍OPEN。设备只有DS6，脚本经leader接收前旧C/D/E继续停用；不改产品脱敏或截断语义内容。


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
