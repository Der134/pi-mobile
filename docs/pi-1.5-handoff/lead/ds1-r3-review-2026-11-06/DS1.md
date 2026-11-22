# DS1：DS1 R3复审后的完整续做（2026-11-06）

本节最新任务覆盖下文已完成范围和旧接收状态，原完整安全/证据/构建约束继续有效。建议DeepSeek V4.1 Flash 1017，思考开启，最高可用档；实际不可见写UNKNOWN。不另派worker、不自批、不改共享产品或原封存。

每条命令用 `D:/PiAndroidDispatch/pi-1.5-ds1-r3-review-20261106/Run-DS1.cmd`（内部AGENTS §5.8官方入口）；先运行本包Verify-Environment.py。TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，工作树=D:/PiAndroidTemp/workspaces/DS1-<本轮唯一nonce>，复杂操作写D盘脚本再经入口运行。F盘固定输入/历史证据只读，最终新交付按任务回F盘handoff。当前审查见本包REVIEW.md；下文旧候选小修只作历史，不是本轮完整通过。

## 当前具体步骤与验收

输出DS1-after-lead16-R4唯一新交付，R3封存只读。leader接受“安装类标准调度无可证Job即拒绝”政策，但R3实现未接收；只补本轮真实阻断，不重复旧统计调查或无限压力测试。
1. 读本包REVIEW.md、CORRECTION.json、JOB-GATES-CHECK.json、HANDSHAKE-CHECK.json。先复现原判据错误，再check/apply本包DS1-job-result-gates.patch到R3隔离副本；该候选只修出口，Parser与六组尾部状态已测，尚非完整入口修复。
2. Job配置要在启动runner之前硬验证：Create/SetInformationJobObject/必要limits全部成功，kill-on-close真实设置确认；失败不得启动业务。分配失败与赋值失败分别记录返回值/原错误码，不吞错后只写summary。正确释放自身句柄/非托管缓冲，异常也不能丢生命周期控制。
3. 每次使用唯一nonce信号及启动目录，不依赖秒级Phase文件名。清除/拒绝自己的旧信号，根只在本次ready且成功纳入本Job之后收到本次go；未ready、未纳管、等待超时均退出拒绝，launcher不能goto run兜底。补同Phase同ResultDir连续/并发或预放旧go的受控反例，证明旧信号不能启动新业务。安装标准模式无Job即启动前拒绝，诊断树模式不准承载安装用例或输出标准通过。
4. 纳管前写文件/查询/ready失败、Assign失败、运行中观察失败、正常结束遗留、硬超时和主入口异常分别走有证据的自身收尾。不能通过末尾非零掩盖业务已经在未纳管时执行；只处理本次持有句柄/同代可证的进程，不按未知PID杀其他进程。
5. 把TerminateJobObject返回值和最终ActiveProcesses作为权威硬门，所有0/已处理124之前都须确认最终Job计数为0且观察一致。查询null/失败不等于0；终止失败或仍活非通过。用现有CleanupGraceSec有界重复查询，不靠固定睡500ms后猜结束，也不无限等待；根进程非零/缺值仍拒绝。
6. 精确API故障门验证：创建/配置失败、ready丢失/等待超时、纳管失败、Job查询失败、Terminate失败/仍活、正常结束留子清理失败，以及已有正常/非零根/硬超时/短父场景。故障注入明确标记，核确切原因、无业务启动或无后续写入；不能任意异常计绿。原八场景在最终字节上回归，不改名称/原断言/120秒门、不用增加240预算消掉缺口。
7. 对入口自身被强杀的kill-on-close只做自己新建的无用户数据受控进程验证，记录Job/叶子身份、文件前后hash与+8秒采样。自然PID耗尽、损坏CIM权限不要求制造；构造/注入可保留范围，不为了UNKNOWN做全机破坏性试验。
8. 用最终字节真实安装单例和之后新进程受害者验证；全9文件套件/设备墙钟继续单列，不把入口通过当产品性能通过。交窄工具补丁、后像、完整命令/信号/Job状态/文件证据和精确DS5调用范围，最终清单绑定后再清理自有D树。没有产品补丁就明示，不改共享App、不设备、不自批。

## 完整继承任务与共用规范（接收范围以首部为准）

# DS1：DS1/DS2 R2复审后的完整续做提示词（2026-11-06）

本节是最新任务与接收决定，覆盖下文已完成范围和旧阶段判断；继承任务中的其余硬门继续有效。原封存只读，不自批、不另派worker。建议DeepSeek V4.1 Flash 1017，思考开启，有档位时最高可用，实际不可见记UNKNOWN；DS6须能看真实截图。

本次审核见本包REVIEW.md与INPUT-VERIFY.json。每条实际命令经 `D:/PiAndroidDispatch/pi-1.5-ds1-r3-review-20261106/Run-DS1.cmd`，内部调用AGENTS §5.8指定Use-ProjectTemp.cmd。先用本包Verify-Environment.py核当前及子进程落点。TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，隔离任务根=D:/PiAndroidTemp/workspaces/DS1-<唯一nonce>；F盘输入/历史证据只读，最终交付归F盘各worker新handoff。复杂命令写D盘自有脚本再经入口启动，原命令/期望值不得随路径迁移改变。

## 当前步骤与验收

输出DS1-after-lead16-R3唯一新交付，R2原封存只读。已接收清单绑定与八场景局部证据，不重跑原数字/缓存归因调查。入口仍未批准作DS5标准调度。
1. 先复现本包check-ownership.ps1与check-root-exit.ps1。根exit99仍Emit0的小门已由leader另存DS1-root-exit.patch/候选，Parser0及相同尾部99/null→6、0→0；你须check/apply到R2副本并用真实根进程非零/缺值验证，不能只靠事件成功。
2. 修Add-OwnedDescendants的首次所有权判断：必须核父PID当前CreationDate与登记同代，且子代时序可证；历史PID在字典中不等于当前父是同一个进程。复现旧父PID复用+无关新子进程，证明既不纳入owned也不对其kill；保留无关哨兵及PID重用反例。
3. 进程查询失败、根创建时间缺失、空/不完整观察与确实消失必须分开。Get-ProcRows不能吞错后当空进程表，获取身份失败不得cleanupVerified=true；失败要非零和明确证据，异常路径也收尾自身已启动进程，不能直接throw后遗留活根。
4. 补“短命中间父在轮询间隔内退出、子仍存活”的受控真实进程场景，证明终止自身子树或明确拒绝未受控的运行范围。优先评估Windows已有Job Object/等价生命周期控制，不加第三方依赖；若需挂起或握手直到进程纳管，保持最小实现。不能只加快轮询就宣称所有后代受控，也不要求对任意恶意逃逸程序无限保证。
5. 根/后代身份和清理不明时不得调用范围不明的taskkill /T；PID检查与实际终止之间的竞态应有明确控制。仅处理自己创建、同代可证的进程；保护自己、祖先和无关进程。
6. 旧八场景原结果保留，新加root非零、查询失败/身份缺失、父PID复用、短父/叶子存活、cleanup失败出口7；断言确切原因和进程状态，不能任意异常算绿。+8秒写入观察要归档被观察文件/前后哈希与采样时刻，而非仅stdout自述。原120秒门、真实资产单例与后续新进程受害者保持，整套/单例分列。
7. 小文案更正：矩阵受害者原machine为67ms，173ms另一次真实资产受害者；七个启动场景cleanup真，空名未启动为null，八场景不等于出口5/7均覆盖。R2清单绑定已正确，不重复制造中间封存；最终写完后重新绑定最终清单。
8. 交仅测试工具窄补丁、后像、完整argv/原始进程/门检查与DS5使用范围；不要因需要新一轮改动而只回调查建议，也不要改共享App/设备/原封存。

## 继承的完整任务和共用规范（当前接收状态以首部为准）

# DS1 本轮审查后完整续做提示词（R1接收，2026-11-06）

本节为最新工作范围，覆盖下文已完成部分和原阶段判断；下文完整约束继续有效，原封存只读。建议DeepSeek V4.1 Flash 1017，开启思考，有档位时最高可用，实际不可见写UNKNOWN；DS6须能实际查看图片。不另派worker、不自批交付。

每条实际命令经 `D:/PiAndroidDispatch/pi-1.5-ds1-r3-review-20261106/Run-DS1.cmd`（内部调用AGENTS §5.8的Use-ProjectTemp.cmd），TEMP/TMP/TMPDIR固定D:/PiAndroidTemp/temp，工作树在D:/PiAndroidTemp/workspaces/DS1-<本轮唯一nonce>。先运行本包Verify-Environment.py；复杂命令写D盘自有脚本，不穿过cmd拼管道。F盘输入及证据只读，最终新交付仍在各worker的F盘handoff唯一目录。

当前审核：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md；输入及小修在本包对应文件。下文旧报告只作历史，不能绕过本节的新关闭条件。

## 本轮具体工作与每步验收

输出新DS1-after-lead16-R2唯一目录，原R1只读。原数字/归因更正和Future污染实验已局部接收，不重复整套调查。
1. 先核本包INPUT-VERIFY.json并读REVIEW.md。R1隔离入口未接收；可从本包DS1-exit-gate.patch/Run-IsolatedHostCase-exit-fix.ps1小修候选继续，不能把它当完整修复。其Parser与空筛选启动前拒绝已验证，子进程失败/硬超时/真实后代范围仍须你实测。
2. 明确只运行一个完整名称用例，拒绝空值、未命中和多匹配。输出summary后按测试/框架/缺终态/超时/清理失败返回非零，验证成功、失败、缺done、错名称和硬超时的真实进程出口，不允许仅JSON写false而总exit0。
3. 以本入口实际创建的进程身份和后代关系限制操作，核启动身份防PID复用；不要以系统所有dart/flutter_tester差集判归属，不杀无关进程。taskkill等命令与等待结果必须检查。补一次真正HardTimeoutHit=true的入口用例，证明根进程及自己的所有名称后代终止、之后无写入，且无关哨兵进程存活；测试中的受控进程不是产品性能证据。
4. 一个安装触发用例一个进程；任何timeout必须完成自身收尾才开始后项。保留120秒原失败，不用240秒当性能通过。用真实资产的目标病例验证正常运行与受害者新进程，整套/单例结果分列；不用只跑两个受害者称原9文件整套全绿。
5. R1 SEAL-FINAL绑定旧aggregate不能当现清单凭证；重封输出并让核验记录绑定最终真实清单。首次清理原因缺原始stderr/审批回执就写UNKNOWN，不补造占用或审批结果、不重试旧删除。空间差额原因无分配测量只能推断。
6. 交窄测试工具补丁、后像、原断言、真实命令/进程原始证据和DS5隔离入口；无产品改动就明说。共享App、设备和旧封存不写，不另建不必要抽象或依赖。

## 继承的完整任务、D盘入口与共用规范

# DS1 最终派发版（2026-11-06，D盘执行）

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，开启思考；有档位时用最高可用，实际不可见写UNKNOWN。DS6须具备真实图像查看能力。

## 先执行的路径与身份规则

本文件为DS1当前完整执行提示词。D盘耐久派发目录：`D:/PiAndroidDispatch/pi-1.5-ds1-r3-review-20261106`。每个新命令使用 `D:\PiAndroidDispatch\pi-1.5-ds1-r3-review-20261106\Run-DS1.cmd <实际程序及参数>`；该入口调用AGENTS §5.8指定的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`。每次新shell也通过入口启动，不能假定前一次设置会传给另一个工具进程。

首次用 `Run-DS1.cmd python -X utf8 -B D:\PiAndroidDispatch\pi-1.5-ds1-r3-review-20261106\Verify-Environment.py` 核验当前及Python/Node/PowerShell子进程落点。之后在 `D:/PiAndroidTemp/workspaces/DS1-<唯一nonce>` 创建隔离任务根，解包、构建镜像、专用模拟器数据、测试输出均在其下；TEMP/TMP/TMPDIR为 `D:/PiAndroidTemp/temp`。不要新建C盘临时工作树，不覆盖共享构建镜像。

F盘项目/只读固定输入/既有SDK和最终证据位置保留；它们不属于要迁移的临时工作目录。下文所有TEMP/系统临时/隔离镜像均按本节解释。根AGENTS固定F盘镜像规则在本轮隔离工作中按更新的§5.8落实为D盘任务镜像，签名材料只读原位置，不移动或清理。

本文件的本目录测试补丁与TEST-PATCH-VERIFY.json均指D盘派发目录；原审核证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md`，DS4证据见 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md`。重复叙述的旧目录仅作历史来源。执行中需复用旧脚本时，复制至自己的D盘任务根，去除C盘Temp及覆盖TEMP/TMP的旧赋值，保留原断言并归档精确差异。

## 当前增量与优先级

下文已知缺陷及门禁继续有效；D盘迁移不提升任何功能或设备验收状态。最终身份切换及依赖顺序以本提示词及最新DS5清单为准。

# DS1 最新任务：更正证据并验证宿主测试的超时隔离

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，有档位时高；实际不可见记 UNKNOWN。

先读F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md。本节补足下文任务；原件只读，新输出使用 DS1-after-lead16-R1 的唯一新目录。证据更正本身无需再解整份源码；需要真实新实验时才在自有D盘任务目录 重建固定输入。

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

1. 回源读取 DS1-after-lead16 原报告、事件原始日志、`checks/EXTERNAL-DELETION.json` 及 leader 的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/REVIEW.md`、`F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-2026-11-06/HANDOFF-VERIFY.json`。按原始事件逐条区分全套相对时间与用例耗时，重算 17/18 与 46/47，标记观测和因果推断，保留原红例。
2. 精确修订 533/90087 的比例，核查是否真有冷热缓存状态的采集；无独立观测则列 UNKNOWN。外部删除、重建是否发生与归因必须分别列证据；目前上述 JSON `rebuildNeeded=false`，不得靠文件名断言。找不到当时日志就标 UNKNOWN，不补造证据。
3. 明确原清单 182 成员之外还有清单自身及 `checks/SHA256-VERIFY.json`，分别标完整哈希；不修改原封存。重新核实自述和文件计数口径。
4. 不做产品 fsync 改动；leader 暂不接受该 RFC。leader 两个修正版仅是待最终组合复跑的宿主测试补丁，并不证明设备性能；报告 120 秒的原始结果。无需仅为证据更正重复解压慢测试，确有必要时说明依据。
5. 交证据定位、必要的更正说明、完整哈希、残余 UNKNOWN；不得自称审核通过或改产品/共享文件。按共用规范封存、清理。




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
