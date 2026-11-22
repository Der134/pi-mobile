# DS1 最新任务：更正证据并验证宿主测试的超时隔离

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，有档位时高；实际不可见记 UNKNOWN。

先读本目录 REVIEW.md。本节补足下文任务；原件只读，新输出使用 DS1-after-lead16-R1 的唯一新目录。证据更正本身无需再解整份源码；需要真实新实验时才在自有系统 TEMP 重建固定输入。

1. 不采用关闭 staged flush 的产品 RFC。240 秒只是候选宿主测试等待预算；不能把加大门限称作修复超时污染，更不能作为产品性能通过。
2. 用实际测试框架与最小可复现入口验证：单用例 timeout 后底层异步操作仍未结束时，下一项是否读取同一安装状态。保留已有120秒失败证据，新增大于所选预算/未完Future的受控反例；新测试允许以真实入口的受控测试缝缩短等待，但必须明确其是框架时序证据而非真实资产耗时。
3. 若不能保证超时后就地等待/取消完成，不删除失败断言、不改产品锁状态，给需要安装的场景提供最小的独立进程调度，或让首次超时使该进程停止且不继续下一项；只处理自己记录的进程及后代。证明逾时样本不影响后续新进程、无遗留活进程/写入。避免为此建立新测试框架或增加依赖。
4. 原整套运行与单例隔离运行分别报告，不以挑选用例的绿代替整套通过。对完整真实资产保留实际墙钟、原门限、选定测试预算与设备未知；未经测量不要写热/冷缓存归因。若原完整host套件仍超时则如实失败/未完，保留其日志。
5. 新版测试候选补丁改用本目录 tests-host-fresh-budget.patch 与 tests-host-first-save-budget.patch；哈希见 TEST-PATCH-VERIFY.json。它们相对v1仅改注释，name=fresh范围及修复括号保留；本轮只做严格内存应用和可执行代码不变核对，最终git应用/编译/运行仍由执行者在隔离副本完成。不要同时叠加v1/v2两个版本。
6. 向DS5交明确的超时隔离入口和原套件状态，再按下文逐项补证、封存；共享App及旧交付不改，不操作设备。

## 完整补证任务与共用规范

# DS1：证据更正与清单说明

建议模型：DeepSeek V4.1 Flash 1017；开启思考，有档位选高，实际不可见则标 UNKNOWN。

在新目录 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1/` 交付；若已存在则使用新后缀。不要覆盖原交付。完整执行规范见本文件末尾。

1. 回源读取 DS1-after-lead16 原报告、事件原始日志、`checks/EXTERNAL-DELETION.json` 及 leader 的 `REVIEW.md`、`HANDOFF-VERIFY.json`。按原始事件逐条区分全套相对时间与用例耗时，重算 17/18 与 46/47，标记观测和因果推断，保留原红例。
2. 精确修订 533/90087 的比例，核查是否真有冷热缓存状态的采集；无独立观测则列 UNKNOWN。外部删除、重建是否发生与归因必须分别列证据；目前上述 JSON `rebuildNeeded=false`，不得靠文件名断言。找不到当时日志就标 UNKNOWN，不补造证据。
3. 明确原清单 182 成员之外还有清单自身及 `checks/SHA256-VERIFY.json`，分别标完整哈希；不修改原封存。重新核实自述和文件计数口径。
4. 不做产品 fsync 改动；leader 暂不接受该 RFC。leader 两个修正版仅是待最终组合复跑的宿主测试补丁，并不证明设备性能；报告 120 秒的原始结果。无需仅为证据更正重复解压慢测试，确有必要时说明依据。
5. 交证据定位、必要的更正说明、完整哈希、残余 UNKNOWN；不得自称审核通过或改产品/共享文件。按共用规范封存、清理。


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
