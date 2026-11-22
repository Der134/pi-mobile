# DS3 当前完整派发提示词（2026-11-06）


**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启；入口有档位时选最高可用，未显示就记 UNKNOWN，不虚构 high。DS6 必须具备真实图像查看能力。

本文件是本 worker 当前唯一完整任务正文；替代旧提示词中的任务顺序与接收状态。原证据只读，成功标准/原断言不因重写提示词降低。先读本包 REVIEW.md 与 INPUT-VERIFY.json，再读自己直接前置。

本派发包也作为耐久只读输入；带输出的检查脚本/官方构建必须先复制到自己的 D 盘任务根再执行，不能覆盖本包或原封存的 JSON。Verify-Environment.py 可由入口直接执行，它只创建并删除自己的环境探针文件。

每次新命令/新 shell 都使用 `D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/Run-DS3.cmd <程序及参数>`。先执行 `Run-DS3.cmd python -X utf8 -B D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/Verify-Environment.py`。入口调用 AGENTS §5.8 的官方 Use-ProjectTemp.cmd；TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，自己的唯一任务根建在 D:/PiAndroidTemp/workspaces/DS3-<nonce>。旧脚本先复制到本轮 D 树，核旧路径及 env 赋值，复杂命令用脚本参数列表执行。F 盘固定输入/SDK/证据只读保留，最终新交付回 F 盘 handoff，不覆盖封存。

## 当前任务、步骤及每步验收

输出 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3/` 唯一新交付。本轮只修测试工具和证据门，不重做产品功能、不设备、不另派worker。R2封存不改；已测宿主范围继续有效，不能自行关闭设备或early原语义。

1. 核本包DS3-INPUT-VERIFY.json及REVIEW.md。R2的397列明文件、37ae→R2双补丁→51后像完整链作为输入，先check/apply后像，不重叠R1b累计补丁。验收：原expected/37负例不变，重放只在新D任务根，禁止直接运行会硬编码删除旧任务目录的原repro_r2.py。
2. 在自己的R2 tests副本check/apply本包DS3-repro-owned-directory.patch，核CORRECTION中的后像，保留所有测试判据。任何带输出的脚本先复制D任务树，不写F封存。验收：复跑r2全部原门、输出路径在本轮根；只创建/清理唯一自有子目录，旧根零访问，预置相邻哨兵字节不变，子目录已消失；不要复用旧绝对路径或按前缀批删。
3. 首先修真实请求合同：faux每HTTP请求递增serial，工具请求与follow-up是两次不同请求，不能要求两行serial相等。按现有roundId/caseId/sentAtMs、第一行index+serial和会话真实toolCallIds关联；followup已有toolIds应精确对应首请求实际生成的三ID，并核mode/followup/时间边界/追加次序，不放松为任意后续行。K3须在现有有界等待内等本轮follow-up真正到达，缺失超时非通过，不能刚发送就要求两行同步存在。FakeWorld模拟必须采用真实逐请求序号及延迟，不再复用同serial掩盖冲突。验收：真实本地Node服务取得两请求元数据后喂入真实verify_tool_started_truncation/CLI路径，同判据从旧拒真转绿；错轮、迟到旧行、反序、无follow-up均拒绝，不用只写手工同serial JSON当整链证据。
4. 修CLI恢复测试的真实出口与进展门：driver必须正常达到指定持久化边界且输出DRIVER-STOPPED-AFTER-SEND、round/phase/send身份一致，resume须到预期PAUSED_FOR_VISUAL_REVIEW和指定phase/pending截图，而非任意错误后sends仍1就算通过。repro_same_phase不能吞任意execute异常仅凭发送数报绿；核具体允许的暂停/进展或拒绝原因。另在实际_send_mode已持久化sends但round记录尚未保存的更早断点验证恢复领养；现driver完整方法返回后才退出不能覆盖该分支。验收：driver提前失败、resume在恢复前失败、无进展、错误状态、缺/错持久项分别必须使对应测试失败；两个边界恢复均恰一次发送。正常退出构造的持久化断点只称跨进程边界模拟，不称真实进程被杀。
5. metadata测试按客户端实际响应而非仅服务端预写flags断言：每次status200、实际arrayBuffer长度/SHA256、实际SSE DONE/截断状态与本次mode/followup/serial逐行对应，保留只含派生元数据/无正文凭据的约束。验收：真实loopback正常五次成立；HTTP500、错误hash/长度、缺/错结束标志或错序必须被目标门拒绝，不能只验证64hex形状。不能把服务器发送前写日志当作客户端已收到。
6. 等价测试必须两边都200、客户端实际字节一致，并耐久记录10对各自status/bytes/SHA256/结束标志，不落正文。验收：原五模式两轮仍相同；两边同500、单侧错正文/hash、缺一对均拒绝。复跑前在D副本从固定输入生成work/fixtures，不能假定已删除旧work可用；不在脚本对任意argv目录直接rmSync，使用本轮唯一自有目录并核归属。
7. 对以上测试门先保留原错放反例再同判据转拒绝，真实响应与显式故障注入分标，不将异常一律算通过。新JSON汇总必须参与整体exit；记录完整argv/cwd/退出码及原始输出。测试总数可因新增门增长，原37/41/9/10的历史数量不改，未跑项单列。
8. C阶段的范围和名字如实说明：early永不PASS，原tool_started/image_kept/cancel_recovery保持OPEN；当前interrupt-tools是工具成功结束后在follow-up响应截断，只能证明该已完成工具子场景，不冒称工具运行中取消/旧代晚帧已通过。保留ABC唯一卡/图/参数/toolResult/终态和后续轮原硬门，不为命名改expected。runbook中宿主模拟transport标SIMULATED；若未来真实模拟器有实测另列Android模拟器，不一律伪称SIMULATED或实体设备。
9. 保留并回归R2已有修复：唯一nonce/APK/run/会话/逻辑轮、sent先持久与同阶段领养、超时不降级、停止显式旧PID/代身份、截图前后稳定活页面与卡片绑定、HOME紧邻前台、无正文/凭据及可回放类型。原37负例、重放目标门、跨进程CLI、两份Node检查均在最终字节执行；不要用更多无关正常绿例代替故障门。
10. 交仅测试/文档窄补丁（必要原工具代码修复单列）、精确后像、完整重跑入口、报告/OPEN/DS6手册、实测退出和完整清单。无产品字节改动就明示，assetVersion不由本worker变更。DS5可继续不依赖脚本的源集成；DS6仍等脚本与最终包经leader接收，设备层、真实人工目视、512K与subagent status.json继续UNKNOWN。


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
