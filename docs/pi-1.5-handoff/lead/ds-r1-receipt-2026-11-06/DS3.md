# DS3 本轮审查后完整续做提示词（R1接收，2026-11-06）

本节为最新工作范围，覆盖下文已完成部分和原阶段判断；下文完整约束继续有效，原封存只读。建议DeepSeek V4.1 Flash 1017，开启思考，有档位时最高可用，实际不可见写UNKNOWN；DS6须能实际查看图片。不另派worker、不自批交付。

每条实际命令经 `D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/Run-DS3.cmd`（内部调用AGENTS §5.8的Use-ProjectTemp.cmd），TEMP/TMP/TMPDIR固定D:/PiAndroidTemp/temp，工作树在D:/PiAndroidTemp/workspaces/DS3-<本轮唯一nonce>。先运行本包Verify-Environment.py；复杂命令写D盘自有脚本，不穿过cmd拼管道。F盘输入及证据只读，最终新交付仍在各worker的F盘handoff唯一目录。

当前审核：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md；输入及小修在本包对应文件。下文旧报告只作历史，不能绕过本节的新关闭条件。

## 本轮具体工作与每步验收

输出新DS3-after-lead16-R2唯一目录，保留R1b。当前C/D/E仍不能交DS6作验收门；468成员已核不等于判据通过。
1. 从37ae+R1b双补丁重建51个精确后像，每步check/apply/hash；先运行本包repro-ds3-r1b.py同判据反例，再修。旧原running/binding、重复卡的判据已会拒绝，不把它们误报为仍假通过；修测试让它们到达目标门，不以缺记录/AttributeError/任意异常算绿。
2. leader不接受把图片/label未知标check=true再整体PASS。旧空arguments/no toolResult的早截断仅能记狭窄运输观察，原工具已启动/图片保留/取消后恢复项保持OPEN。精确定义截断发生阶段，分别采集已开始工具后的中断、图片原值/终态与后续轮；不改变原expected、不用新协议契约偷换场景。有必要字段不可判定就输出OPEN/BLOCKED及非通过exit，不能被总PASS吞掉。错非空arguments必须拒绝。
3. 修cases._next_round：阶段已经发送但phaseIndex尚未推进时中断恢复，应复用该逻辑阶段既有记录，不分配r03重新发送。加入恰在“sent持久化后、阶段提交前”跨进程断点，恢复后总发送仍恰一次；保留同轮防重放、nonce/APK/会话绑定，不清状态绕过。
4. D/E _terminal超时不得返回末快照供_accept通过；D11/E7和截图恢复也需连续稳定观测，超时/单次偶合不得PASS。补terminalTimeouts存在却PASS的真实入口反例并按相同目标原因转拒绝。
5. 停止要针对已知旧PID+startTime/argv/归属原身份证明不再存活；不能在ps过滤掉非App子进程后就宣布停止。保留完整ps/原PID查询，旧PID reparent成PID1子进程仍活必须拒绝。恢复及E7同PID但startTime/argv改变也必须重核整身份，不能只比PID。操作只限自己进程，不碰其他App。
6. C4 stable.cardHashes与_reobserve读取层级统一；截图审批前后/暂停恢复对同一轮卡片数量、内容、图片和身份重新核。补截图后换另一组三卡的反例，同一sha不能批准不同状态；缺图应在该断流目标门拒绝，不靠后续成功轮缺图失败冒充目标门测试。
7. 重做9项红→绿记录并核确切拒绝原因；运行37原负例+真实CLI跨进程正向/暂停续跑/所有新增负例，SIMULATED明确标记。人工审批协议模拟不声称真的人工目视。再验证元数据真实Node链和不留正文/凭据。
8. 交baseline窄补丁与新增文件分开、可复跑源、完整raw、后像/输入/hash及更新DS6手册。E已完成轮重启隔离不能关闭设备旧代晚帧；512K语义开销、subagent status.json及设备实测继续OPEN。

## 继承的完整任务、D盘入口与共用规范

# DS3 最终派发版（2026-11-06，D盘执行）

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，开启思考；有档位时用最高可用，实际不可见写UNKNOWN。DS6须具备真实图像查看能力。

## 先执行的路径与身份规则

本文件为DS3当前完整执行提示词。D盘耐久派发目录：`D:/PiAndroidDispatch/pi-1.5-r1-review-20261106`。每个新命令使用 `D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Run-DS3.cmd <实际程序及参数>`；该入口调用AGENTS §5.8指定的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`。每次新shell也通过入口启动，不能假定前一次设置会传给另一个工具进程。

首次用 `Run-DS3.cmd python -X utf8 -B D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Verify-Environment.py` 核验当前及Python/Node/PowerShell子进程落点。之后在 `D:/PiAndroidTemp/workspaces/DS3-<唯一nonce>` 创建隔离任务根，解包、构建镜像、专用模拟器数据、测试输出均在其下；TEMP/TMP/TMPDIR为 `D:/PiAndroidTemp/temp`。不要新建C盘临时工作树，不覆盖共享构建镜像。

F盘项目/只读固定输入/既有SDK和最终证据位置保留；它们不属于要迁移的临时工作目录。下文所有TEMP/系统临时/隔离镜像均按本节解释。根AGENTS固定F盘镜像规则在本轮隔离工作中按更新的§5.8落实为D盘任务镜像，签名材料只读原位置，不移动或清理。

本文件的本目录测试补丁与TEST-PATCH-VERIFY.json均指D盘派发目录；原审核证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md`，DS4证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md`。重复叙述的旧目录仅作历史来源。执行中需复用旧脚本时，复制至自己的D盘任务根，去除C盘Temp及覆盖TEMP/TMP的旧赋值，保留原断言并归档精确差异。

## 当前增量与优先级

封存脚本基线固定为 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate-script-source.zip，SHA256=37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd；解到本轮D盘任务根，原文件不改。新补丁可对隔离基线作必要窄修正，旧C/D/E仍禁用于设备验收，待leader接收。

# DS3-R1 最新任务：补齐重复轮次、进程和截图验收门

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，最高可用档；不可见记UNKNOWN。

本节与下文合并执行，新交付目录仍使用自己的 DS3-after-lead16-R1 唯一新目录；不要覆盖任何封存。任务只修采集/测试工具，不操作设备。

1. 除既有Case C假通过红例，必须先复现D/E第二次success的编号冲突：CaseRunner._send_mode以tag+mode生成case_id，D3/D8与E3/E5共享mode，Device.send_blockers及StateStore均拒绝重复。给每一逻辑轮独立且可持久重放核对的身份，区分scenario/round/mode；保留同一轮重发拒绝，暂停恢复不能换新ID再发一次。不能通过关掉防重复门、清sends或换整个run nonce绕过。
2. 对D和E用真实CLI实际send路径验证两轮恰好各发送一次、记录不被mode覆盖、暂停续跑不重发，旧轮绑定不被新轮替换；同时验证重复同轮必拒、错轮/旧nonce必拒。
3. E的stopped/running页面字样只证明UI；增加实际引擎进程身份的硬断言（PID并结合启动身份/所属路径，或现有可验证代号），证明停止后原进程消失、重启后新身份。不可只记录ps输出而不判定。无法可靠读取时BLOCKED/UNKNOWN，不据页面文字通过。此项仍不能自动证明旧代迟到帧拒绝。
4. E增加实际终态页面截图暂停/人工目视确认阶段，与C/D相同绑定APK、run、轮次、截图哈希。未审图片、旧图片或暂停后身份变化都不得PASS；为此补真实CLI正反例，不仅调用单个方法。
5. 新增Case C同会话后续轮时沿用上述独立轮身份；稳定观察的超时必须失败，不得将末次快照降级成settled。不能把三卡无终态无图片、会话绑定异常或空/不全图片当通过。
6. 对原始JSONL和脱敏投影分别标类型。仅受控自产且确认无凭据的原始夹具帧可供回放；不得以损坏JSON的脱敏文本冒充协议证据，更不得因需回放改为收集用户原始敏感帧。本轮不要求改产品脱敏策略；若实际遇到敏感信息泄露，保留脱敏反例并交leader单独立项。
7. 512K参数导致语义label极长只是待测风险，交DS6记录UI dump大小/耗时与大样本时间线；没有设备证据不归因为185秒问题，也不自行截断产品内容。
8. 下文第3步的图片/终态判据沿原runbook与固定夹具，不得自行降为可选来消掉leader红例。确有协议冲突则交精确矛盾并保持该项OPEN，等leader裁定；其余独立修正继续。
9. 补真实成功判据反例：工具ID后缀A/B/C相同但工具名错误或arguments.label/mode错误；每卡同时含FINAL-A/B/C；旧三卡+新三卡+重复旧A共7卡。均须由原真实verify_round/CaseE入口先复现错误通过，再按同一轮真实工具调用、参数、对应终态输出精确绑定修正；每个toolCallId恰一张卡，内容不得串入其他工具终稿，旧卡数量/内容保持，不用set(card_hash)吞掉重复。无完整消息或页面证据就保持UNKNOWN。
10. _process_snapshot对ps失败/超时/空输出不能标known=True，不能通过任意node/libnode子串认作该App引擎；校验返回码、包/路径及父子归属。D恢复后的新轮、E最终轮都要增加终态截图/暂停确认，不能只有恢复前一张图片。
11. 缺陷涉及旧baseline expectations/cases/state时，可在隔离副本做必要的最小窄补丁，与新增C/D/E文件补丁分开交；原37ae封存字节不改，不强求add-only而保留旧漏检。保留旧37负例并新增本轮反例；全CLI正向/暂停续跑/负向契约一起验证。

## 完整C/D/E返工任务与共用规范

# DS3-R1：修复 C/D/E 设备采集脚本的验收门

建议模型：DeepSeek V4.1 Flash 1017；开启思考，有档位选最高可用，实际不可见则标 UNKNOWN。

输出新目录 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R1/`；若存在用新后缀，不改原交付。完整执行规范见本文件末尾。此任务不操作任何设备。

1. 固定读取 DS3-after-lead16 的报告、runbook、`device-scripts/ADDITIONS/tools/ds3r1/lifecycle_extra.py`、`cli_lifecycle.py`、实际被调用的 transport、layout、绑定和截图门，以及 leader 的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md`。核 37ae 封存基线和 FINAL16 脱敏夹具的完整哈希。先建立原补丁到隔离副本的 check/apply 和基线证据，不动封存文件。
2. 先复现 leader 红例：调用真实 `CaseC.c_accept()`，三张 `terminal=None`、无图运行中卡且 session 绑定失败，目前返回 PASS。写成独立可重跑测试，记录旧版错误通过；修复后同判据必须拒绝。单纯改报告不算修复。
3. Case C：把所要求的三张卡终态、图片、唯一工具身份、严格会话/轮次绑定、断流证据及连续稳定观测纳入硬门；绑定异常、超时、缺卡/图、单快照或摇摆状态不得 PASS。执行 runbook 要求的同一会话后续成功轮，并验证旧卡不串改、新轮独立。确认由协议决定图片是否为该场景硬门，如原夹具确实不保证，先在契约中精确定义并保留 UNKNOWN，不能放宽判据掩盖假通过。
4. 将受控 faux 的日志契约与现有 FINAL16 脱敏夹具对齐：可在隔离副本的 faux 服务器补 `deliberateDisconnect`、响应字节数/哈希与是否到达结束标志等派生元数据；脚本只消费明确绑定本轮的元数据。禁止记录原始请求/响应正文、用户数据或凭据。覆盖字段缺失、错误、跨轮/错序与真实入口兼容，不能仅用手写 JSON 证明完整调用。
5. Case D：HOME 输入前紧邻操作重新核实精确前台包，错误则零输入退出；恢复时核实包、页面、稳定性、同一会话及旧新轮身份。等待超时不能凭最后快照或卡集合偶然符合通过；需检查旧卡实际保留且新工具身份不串。
6. Case E：现有首轮结束后重启及 ID 不重复只支持已完成轮重启隔离，不足以证明旧代迟到帧。要么受控真实运行中停止/重启并取得设备原始旧代迟到帧与拒绝证据的安全采集设计，要么将该具体项明确 UNKNOWN、将现有场景命名和结论收窄；宿主注入不能冒称设备真实迟到帧。不得为了通过制造虚假设备数据。
7. 对实际 CLI 入口和持久状态/暂停续跑跑新增正反例，覆盖缺卡、缺图、会话异常、身份错配、稳定超时、未执行后续轮、断流元数据缺失/错轮、HOME 前前台不符、E 无迟到帧等；留原始输出和退出码。已有 37/37 只证明旧 negative，不可充当新 C/D/E 证据。确认脚本可在精确 37ae 基线上 check/apply、后像逐字节一致。
8. 修订 runbook 与 DS6 交接口径，原始 555 JSON 记录中 554 事件 + 1 RPC 响应；保留组件组合而非完整设备页面的界限。真实 `status.json` 仍属 subagent 终态来源；未执行子代理的具体场景可标不适用，但整体 subagent 验收保持 OPEN。输出补丁、可复跑测试、具体设备关闭条件、哈希及失败记录，禁止自批设备 PASS。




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
