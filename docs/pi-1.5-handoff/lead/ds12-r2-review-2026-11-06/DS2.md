# DS2：DS1/DS2 R2复审后的完整续做提示词（2026-11-06）

本节是最新任务与接收决定，覆盖下文已完成范围和旧阶段判断；继承任务中的其余硬门继续有效。原封存只读，不自批、不另派worker。建议DeepSeek V4.1 Flash 1017，思考开启，有档位时最高可用，实际不可见记UNKNOWN；DS6须能看真实截图。

本次审核见本包REVIEW.md与INPUT-VERIFY.json。每条实际命令经 `D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106/Run-DS2.cmd`，内部调用AGENTS §5.8指定Use-ProjectTemp.cmd。先用本包Verify-Environment.py核当前及子进程落点。TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，隔离任务根=D:/PiAndroidTemp/workspaces/DS2-<唯一nonce>；F盘输入/历史证据只读，最终交付归F盘各worker新handoff。复杂命令写D盘自有脚本再经入口启动，原命令/期望值不得随路径迁移改变。

## 当前步骤与验收

输出DS2-after-lead16-R3唯一新交付。当前根因、直接CLI能力、夹具归档和文本收集已局部接收；实际pi-lens调用仍未修。
1. 你已获在自己D盘副本修复本任务产品路径的授权，无需再为是否能改隔离代码请求确认。先读本包REVIEW.md及R2原始证据；不是要求重复给两条建议。优先验证既有PIPOCKET_LENS_TOOLS_DIR受管路径是否真被SgRunner消费；若现有链能用，做最小安装/路径接入；若不读取，做仅Android范围的绝对路径窄适配，沿用现有tools目录和安装链，不新增通用配置UI、全局env、依赖或旁路引擎。
2. 必须从实际pi主入口→lens工具层复现bare名红例，修后同schema/data下ast_grep_search、replace预览不写、真实apply/回读/恢复、outline有实际预期结构输出都绿。直接shell命令成功不能代替工具绿，outline空数组不能冒称已过；不存在/不可执行/不信任项目范围保留原安全负例。
3. 先在自己App workspace根内创建合法项目并用应用内选择器或/cd进入，回读真实cwdOverride/会话cwd和持久状态；在该cwd布置run-id/nonce/sample再加载原未预激活夹具。目录不存在拒绝和run-id缺失exit3是测试前置问题，不拿作产品故障或成功证明；不绕过WorkspaceManager/EngineService/SessionManager链。
4. 运行完整13工具，等待word index及review graph实际终态，原definition请求与documentSymbol fallback分列。定位运行中激活后loop未恢复：原未预激活夹具、diag帧、实际请求/响应/agent事件关联，保持绑定门；不能用session_start预激活关闭。异常/中止也要finally恢复样本并有restored、fixture_final及settled或相应明确终态。
5. 默认堆606MB OOM仍开放。基于真实六包冷启/加载与进程内存证据实施必要的App局部策略，限定引擎子进程及所有实际CLI/RPC通道；不做全局NODE_OPTIONS，不直接把R2内存分档建议视为获批规格。1536MB+4GB只作诊断条件，资源不足应有准确结果，不以降功能/隐藏OOM称可用。向DS5/DS6交测量与实际代码，不只方案。
6. leader决定：将已按实际分发路径核实的grammar NOTICE加入对应候选分发，交DS5最终核验/统一版本。不新增运行依赖；每个wasm hash→实际来源/版本/许可文本/notice位置明确，区分tree-sitter-wasms构建条目与bash/yaml override，17/18不能凭未使用lock条目凑数。全APK非lens仍归DS5。没有最终包NOTICE就不称打包闭合。
7. 隔离改动形成App/扩展源码、生成运行包、NOTICE资产的分开窄补丁与后像。DS5负责最终assetVersion>16，不是阻止你构造和验证候选的理由；你不自行同号替换共享资产、不正式装机。若改pi bundle相关模块列清官方重建输入；若仅独立lens资产单列版本/manifest/hash。
8. 探针把外层ADB退出码与实际二进制子码分开，禁止管道吞错。R2 red_search报错却打印exit0须标采集限制，原raw保留，补原始argv/子码/文件前后hash。所有最终夹具耐久归档，完整工具/工作区/激活/恢复和资源结果按行报告。
9. 专用模拟器由你独占，实体平板/手机只交DS6。只能取必要官方来源；不读真实凭证、不调用付费模型、不操作用户文件。若遇实质环境阻塞，保留具体错误并完成其余独立实现，不再仅封存调查就声称实现完成。

## 继承的完整任务和共用规范（当前接收状态以首部为准）

# DS2 本轮审查后完整续做提示词（R1接收，2026-11-06）

本节为最新工作范围，覆盖下文已完成部分和原阶段判断；下文完整约束继续有效，原封存只读。建议DeepSeek V4.1 Flash 1017，开启思考，有档位时最高可用，实际不可见写UNKNOWN；DS6须能实际查看图片。不另派worker、不自批交付。

每条实际命令经 `D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106/Run-DS2.cmd`（内部调用AGENTS §5.8的Use-ProjectTemp.cmd），TEMP/TMP/TMPDIR固定D:/PiAndroidTemp/temp，工作树在D:/PiAndroidTemp/workspaces/DS2-<本轮唯一nonce>。先运行本包Verify-Environment.py；复杂命令写D盘自有脚本，不穿过cmd拼管道。F盘输入及证据只读，最终新交付仍在各worker的F盘handoff唯一目录。

当前审核：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md；输入及小修在本包对应文件。下文旧报告只作历史，不能绕过本节的新关闭条件。

## 本轮具体工作与每步验收

输出新DS2-after-lead16-R2唯一目录。新输入为DS2-after-lead16-R1；其82列明成员已核，真实RPC与局部诊断证据接收，但13调用不是13成功。
1. 读本包REVIEW.md、DS2-SUMMARY-CORRECTION.json和MATRIX-SUMMARY-corrected.json。原工具结果中5个只有错误，8个至少成功；call6/16/18两条诊断均属原响应blocking，6133不是该响应advisory；导航是documentSymbol fallback，不能报告原definition成功。先改新报告与派生汇总，原raw不改。
2. 真实固定APK/引擎/包版本下定位CLI发现层：bin可直接执行而lens找不到的差异，回源搜索实际发现逻辑、PATH/env/绝对路径及Android权限；只修实际缺口，禁止把错误结果改成预期失败以凑绿。产品侧改动经EngineService/既有安装链，不另起旁路引擎或添加未授权依赖。补AST搜索/outline/replace预览与真实修改/回读/恢复同判据红→绿。
3. 在真实项目workspace进入会话，验证WorkspaceManager→EngineService.cwdOverride→SessionManager链及项目样本，恢复symbol_search/project_report的实际索引与graph终态，不在home空跑。验证真实LSP定义/诊断来源；fallback可以按范围记录，不能替代必须的能力。
4. 定位mid-run激活后agent loop未恢复及phase5缺settled/restored/fixture_final；不能靠session_start预激活证明运行中惰性激活。补完整结束与文件恢复哈希，包括中止/异常后的finally恢复；每工具正向、必要错误对照、阶段和最终终态分别核。
5. 默认堆约606MB OOM是保留红例；1536MB堆+4GB模拟器只作定位条件，不能宣称手机/平板默认稳定。按真实资源证据提出最小App局部env/安装策略；不设全局NODE_OPTIONS、不无条件将大堆用于所有设备。交DS5/DS6冷启动、六包和资源回归边界。
6. 补归档最终matrix-faux.ts及相对原件的精确diff，证明阶段/断言未被降低。若自有旧任务根因删除失败仍在且身份可证，仅允许只读取回缺失文件到新交付，禁止执行/复用/清理旧根或绕过拒绝；取不回就记UNKNOWN并从固定输入重建，不能拿hash代替源码。
7. lens范围的13个per-grammar notice和上游per-grammar版本等缺口仍归DS2；按实际18分发路径逐项核映射。APK非lens总闭包归DS5。修正文档owner及清单排除口径（自身+POST-SEAL-VERIFY），不改原封存。
8. 专用模拟器你可独占，实体设备只归DS6。补完整工具矩阵/激活/恢复/资源及许可证据后交窄增量；若改运行字节列清bundle重建输入，最终assetVersion由DS5分配>16。

## 继承的完整任务、D盘入口与共用规范

# DS2 最终派发版（2026-11-06，D盘执行）

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，开启思考；有档位时用最高可用，实际不可见写UNKNOWN。DS6须具备真实图像查看能力。

## 先执行的路径与身份规则

本文件为DS2当前完整执行提示词。D盘耐久派发目录：`D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106`。每个新命令使用 `D:\PiAndroidDispatch\pi-1.5-ds12-r2-review-20261106\Run-DS2.cmd <实际程序及参数>`；该入口调用AGENTS §5.8指定的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`。每次新shell也通过入口启动，不能假定前一次设置会传给另一个工具进程。

首次用 `Run-DS2.cmd python -X utf8 -B D:\PiAndroidDispatch\pi-1.5-ds12-r2-review-20261106\Verify-Environment.py` 核验当前及Python/Node/PowerShell子进程落点。之后在 `D:/PiAndroidTemp/workspaces/DS2-<唯一nonce>` 创建隔离任务根，解包、构建镜像、专用模拟器数据、测试输出均在其下；TEMP/TMP/TMPDIR为 `D:/PiAndroidTemp/temp`。不要新建C盘临时工作树，不覆盖共享构建镜像。

F盘项目/只读固定输入/既有SDK和最终证据位置保留；它们不属于要迁移的临时工作目录。下文所有TEMP/系统临时/隔离镜像均按本节解释。根AGENTS固定F盘镜像规则在本轮隔离工作中按更新的§5.8落实为D盘任务镜像，签名材料只读原位置，不移动或清理。

本文件的本目录测试补丁与TEST-PATCH-VERIFY.json均指D盘派发目录；原审核证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md`，DS4证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md`。重复叙述的旧目录仅作历史来源。执行中需复用旧脚本时，复制至自己的D盘任务根，去除C盘Temp及覆盖TEMP/TMP的旧赋值，保留原断言并归档精确差异。

## 当前增量与优先级

已收到 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16`。先核完整清单身份 `17540e3a4530288c8926324308091b0db18714f4419749905f30920a569357a1` 并回源；其自述关闭不等于leader已接受。
新输出DS2-after-lead16-R1唯一目录。下文原1/2/3/6只核来源与必要缺口，不重复已取得证据的整套调查；当前重点为专用模拟器实际pi主入口/RPC早退的原始日志及包选择范围，再完成固定本地faux下全部13工具、真实LSP/TS2322/defer/suppress和AST/WASM。不要把这项整体推给DS6；DS6只接最终冻结包的实体平板层。补12+2个实际分发语法wasm来源/版本/hash/许可证映射，lens范围归DS2，APK非lens总闭包交DS5。Windows1314仍保留，Linux/Android逻辑绿只在已测范围接收，不宣称Windows全支持。复跑REPLAY脚本时其旧TEMP/TMP赋值必须适配本节D盘统一值，其他合同不改。
Android隐藏old/staging保留及installedAt更新的原始回读不足，按本包DS2-RECEIPT.md补证或更正文案；不能拿Linux日志或文件修复成功推断Android隐藏目录/marker更新时间。历史报告仅追加勘误，不改封存。
许可映射按实际分发路径逐项核，不继承旧compileSetCount=0、inquire既linked又notLinked等中间字段。14个待回源语法应分清：pi-lens中10个来自tree-sitter-wasms，web-tree-sitter额外c/cpp两个，bash/yaml两个override；不能写成pi-lens12个再加override两个，避免漏c/cpp并重复算override。另有运行时3项及vendor cue独立来源，以原grammars.json路径/hash为准，详见本包勘误。

# DS2 完整续做提示词：lens公开重置、13工具与许可闭包

**INFERENCE 推断｜模型设置建议**：DeepSeek V4.1 Flash 1017，思考开启；若入口支持档位，建议 high/最高可用。这是本任务执行建议，实际模型/档位须自行记录，不宣称已独立验证。

**任务输出目录**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R1/。若目录已有交付，新建有唯一后缀的子目录并在首份INPUTS登记；不覆盖旧文件。

## 本轮具体工作与验收

直接前置：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/REPORT.md、REPLAY.md、PATCH-VERIFICATION.json，F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/reset-RESULT.json，固定lens资产/原C2许可证据。

1. 核最终source内lens tgz=de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563，native libast_grep.so=ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def。判据：成员/版本/ABI/构建与许可来源可逐字节追到，不把配置声明当运行。
2. 读FINAL16公开reset失败：真实Link.createSync在Windows errno1314。判据：把权限失败与保留/恢复逻辑分开；不改Windows全局策略、不提权、不把Link换成假成功。用已有可运行Linux宿主或独占Android模拟器跑同一个实际公开reset入口，保持原canary和状态保留断言；不可达就给精确能力条件。
3. 复用DS2封存R2+direct窄补丁，严格按REPLAY重建完整脚本；files/不是可直接运行的全树。判据：8文件补丁check/apply后像匹配，原安全负例/真实卡语义/nonce和owner门仍成立。
4. 在专用模拟器执行实际pi主入口与App托管路径，验证独立lens根优先、包选择范围、冷安装/缺文件修复/重置/再装。保留新旧隔离既定策略，不无界保留所有历史副本。判据：相同输入用户/项目状态不丢、不是PATH碰巧找到别的版本。
5. 真正执行13工具矩阵，每项记参数schema、请求/响应、文件前后哈希、定义/诊断来源、LSP确认和终态；写操作仅限自产样本并恢复。真实TS2322、defer、suppress以及AST/WASM必须在Android成立，no_server/未确认文件不得填零问题。
6. 核15个缺常见许可证文件的crate及全部实际分发closure，锁源码提交、license表达式、必要文本/NOTICE和依赖关系；网络只取官方/原项目来源。判据：固定实际APK/资产里的每个分发成员都有合法来源映射，未取到写UNKNOWN，不凭crate声明完成许可审查。
7. 把13工具和公开reset设备步骤交DS6；本worker不碰平板。若改引擎模块，交DS5源码级增量+需要真实bundle重建的清单；若改独立lens资产，单列版本/manifest/hash，不覆盖schema9修正。

关闭：可执行路径、13实际工具、真实语言服务/诊断、重置状态保留、许可闭包分别有证据；实体平板层等待DS6同一冻结包，手机保持未验证。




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
