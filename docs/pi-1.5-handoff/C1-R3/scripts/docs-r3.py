from run import *
R2=SHARED/'docs/pi-1.5-handoff/C1-R2'
def doc(name,text):(OUT/name).write_text(text.strip()+'\n',encoding='utf8')
doc('REPORT.md','''# C1-R3 局部协议交付

**FACT**：C1仍未全部关闭。本轮从134行30本地满足/55部分/49未知推进为82 FACT_LOCAL / 23 FACT_PARTIAL / 29 UNKNOWN；52行新增达到表内本地关闭条件。完整W0为377条，两种口径不混算。逐条实际输入、入口、响应、计数、原始证据和负责人见COVERAGE-ROWS.json / COVERAGE.md；剩余条件见OPEN-ITEMS.md。FACT_LOCAL不等于真实厂商接受或最终Android验收。

**FACT**：App产品代码保持R2结果，七文件当前字节均与R2交付一致（SEVEN-FILES-VERIFY.json）。本轮新增两份范围很小的补丁：固定上游codemode README的AgentTool泛型参数修正；R2重建脚本对npm归档顶层目录的处理修正。补丁均有check/apply及前后字节验证，详见PATCHES.json、CHANGED-FILES.json、TYPES.md。没有新增App库、配置开关或EngineService实现。

**FACT**：真实调用新增覆盖：plain/MCP参数转换及拒绝执行；setActiveTools顺序；中日泰及组合字符工具搜索；默认256MiB exec上限；失败写会话回退和单句柄fork；grep lone-CR及忽略用户rg配置；MCP CLI -l/BOM；codemode并发上限、60秒等待失败及恢复；新增压缩指令/length恢复分支；grammar/Bedrock流状态；Agent身份覆盖；独立SDK的MCP/codemode链。逐项来源见PROTOCOL.md与覆盖表。

**FACT**：补充三种受控请求：OpenAI Completions空/CRLF/空白工具输出；HTTP400 upstream_error及HTTP/2 stream failure；数字1308。旧Responses/Google、Vertex刷新、Bedrock strict、LiteLLM/Copilot压缩等18组回源断言在existing-audit-r3.json，新增调用次数明确为0；未重跑原162次流式、304次重放或四案压缩来增加本轮计数。

**FACT**：最终冻结App源码后，真实多工具捕获帧6案通过，空重放目录退出255，dart analyze输出No issues found，完整逻辑套件63/63，源码前后未变（FINAL-CHECKS-r3.json、FINAL-FREEZE-VERIFIED-r3.json、logs/logic-final-r3.stdout）。63文件包含R2新增multi_tool_frames_test，外部协议/类型/SDK专项不计入63；本轮没有新增App测试文件。R2的63文件和本轮63文件均不含C3状态/startup或C2替换资产。

**FACT**：基线依次为共享跟踪内容→W3文本及候选pi.tgz→W4v2→lead stable→C1v1→空重放保护→R2产品delta→R2最终tests；各步先check再apply，资产13/1.5.0。未叠dialog-route，未全量覆盖含startup的files快照。完整输入/依赖/资产SHA在INPUTS.json、ALL-INPUTS.json、INPUT-MANIFEST-VERIFY.json、FINAL-DEPENDENCIES.json；开工C1 1894、R2 2955、W4-followup 130项全部匹配。

**FACT**：双仓开工HEAD分别为根69ec483749f2139a548b6e2de4df968ca04e81b9、App7182ed947b97aba909dd39858d0ac0455b53262f；原始status与收尾比较见logs和END-STATE.json。leader已归档旧C3-R2 README并核对前后SHA，此材料缺口已消除；原失败日志不覆盖、不改写（lead/C1-R2-review/readme-recovery.json）。文件变化只能按字节报告，本轮不认定写入进程。

**FACT**：C3状态补丁、lead startup和C3实验startup分别/顺序在另外副本check/apply，均退出0；只表示文本相容，不表示组合运行通过。C2-R4材料与C3-R3当前目录快照独立记录于COMBINATIONS.json，未并入本轮主候选。C3接入包及绑定哈希见C3-INTERFACE.md、C3-BINDING.json。

**FACT**：SettingsManager没有变化，本轮沿用R2应用真实实例的plain/BOM读改写、字段保留、损坏拒写及恢复证据，不重复低收益宿主测试；MCP CLI新增测试不是App设置写回替代品。历史partial当前没有上游持久化，候选修复仅保证已验证的实时界面状态；没有新增历史存储功能（SETTINGS-MANAGER.md、原R2 history-r2）。

**UNKNOWN**：最终含C3状态/startup/C2资产的运行、EngineService pending/代际、图文像素、6MiB/回显放大与设置页面仍需C3/W6-A；本轮无APK、无设备操作，不沿用历史在线状态。外部OAuth缺授权服务URL/metadata、账户同意、可达回调和受保护工具。尚有52行未全闭合，包括可独立本地执行的glob、包刷新失败、其余OAuth URL入口、堆保留、导出和部分压缩边界；逐条优先级与关闭判据见OPEN-ITEMS.md，不能以外部等待解释这些本地缺口。

**FACT**：测试只用自建假凭证与受控传输，无真实供应商请求或账户授权。SettingsManager宿主不代表Android，controlled SDK send不代表厂商wire接受。原C1/C1-R2/C3被拒清理目录未触及；本轮新临时目录的归档/清理结果单列CLEANUP.json。没有git提交。复盘见LESSONS.md，现有规则足够，不增加永久规则。
''')
doc('TYPES.md','''# C1-R3 类型与独立SDK

**FACT**：固定TypeScript7.0.2/native win32 x64、TypeBox1.3.27、@types/node22.19.19及Pi六包1.5.0。严格样例编译使用strict=true、NodeNext；skipLibCheck=true，所以没有声称对第三方声明自身做完整检查。源码/依赖全哈希在FINAL-DEPENDENCIES.json，npm tarball原件与SRI在upstream-types-r3及相邻R2/upstream。

**FACT**：expanded-r3.ts编译14个TypeBox输入形状、16个schema builder、readonly/optional、Record/Unsafe、prepareArguments/outputSchema、type guard和应失败赋值；host-six-r3.mts编译六个当前/旧名称模块消费者及七个工具factory。真实extension loader另证这些映射及models子路径（filesystem-r3-v2），并非named Type运行时导入替代编译。

**FACT**：独立SDK使用published pi-ai主入口；sdk-negative应退出1/TS2305。MCP README普通JSON AgentTool wrapper实际调用McpClient/StdioTransport。官方codemode README原AgentTool未传参数类型，精简正确ESM脚手架后仍TS2322；参数schema提取并传入AgentTool<typeof codemodeParameters>后编译0。原红/绿源、命令和日志全部保留。真实faux Agent4调用、MCP2次调用，包含codemode嵌套MCP；见sdk-r3与types/sdk-r3-{red,green}.mts。

**FACT**：C1-R3-upstream-codemode-readme.patch仅改固定commit f9a26365568127461c47a07a37dcb42c140a3ac5的packages/codemode/README.md；不改engine压缩包。维护方式：后续升上游时先对同一README编译样例复测，若上游已修则去掉此文档补丁；不扩大API实现。

**FACT**：原R2 bootstrap把@types/node归档错误假设为package/顶层，但实际为node v22.19/，首次TS2688保留。独立修复只剥除实际第一层，保留内部目录。新目录完整重建与类型/SDK复跑见REPRO-VALIDATION.json；R2旧脚本未修改。
''')
doc('SETTINGS-MANAGER.md','''# C1-R3 配置范围

**FACT**：本轮SettingsManager产品和宿主测试字节未变，见FINAL-SOURCE-r3.json、SEVEN-FILES-VERIFY.json。沿用../C1-R2/SETTINGS-MANAGER.md、settings-manager-final-v2/与logs/settings-host-final-v2.command.json的真实应用SettingsManager.instance调用；它覆盖plain/BOM settings/models/mcp/自建假auth，未知键/headers/env/url、四枚举、codemode删键、项目只读哨兵、损坏拒写与恢复。已核对R2完整2955项，无需机械重跑。

**FACT**：本轮mcp-cli-r3为引擎真实runMcpCommand，8次局部调用；项目BOM文件读前后hash相同。它补CLI -l/未知选项/拼写建议/BOM add/remove，不作为App写回正确性的替代证据。固定官方schema generator实际运行，Models参考及四schema逐字节匹配；字段说明的边界见reference-r3/descriptions.json。

**UNKNOWN**：Android设置页面点击→SettingsManager→落盘→页面复读与恢复，仍由C3/W6负责。没有新增或改动C4责任产品文件。具体所有字段编辑器提示并未全部覆盖，coding-agent-115仍部分覆盖。
''')
doc('PROTOCOL.md','''# C1-R3 真实链路与夹具来源

**FACT**：所有执行都绑定W3候选1.5.0资产及固定W1依赖，假凭证、独立home/agent/cwd/tmp、faux扩展加载见bootstrap日志。模块从真实候选dist导入，模型发送层受控；没有自写分类器返回值来证明上游行为。每次请求体/响应/事件在各目录，脚本入口见scripts/，命令/cwd/exit见logs/*command.json。

|证据目录|FACT 实际入口与计数|边界|
|---|---|---|
|local-r3|8解析输入切片；faux1调用/10delta；EIO1次后恢复1次；fork2002条/1open|故障只在真实fs边界注入，不改引擎实现|
|sessions-r3-v2|AgentSession28次model发送；普通工具1次、MCP tools/call1次；非法参数0执行；5查询×2搜索入口|同一实验按参数转换、工具顺序、排名、非ASCII四条件分行归因|
|workers-r3-v2|limit3并行3；limit1两个实际60s等待失败；下一任务恢复|Windows本地worker，不是Android进程验收|
|exec-default-r3|实际pi.exec输出258MiB计划流，保留268435456字节，杀子进程且非零|只断言Windows默认上限，POSIX SIGKILL仍开放|
|filesystem-r3-v2|真实grep1次+独立rg1次；path3例；extension loader1次|CR展示会净化，行号oracle来自独立rg|
|mcp-cli-r3|真实CLI8次，openUrl0，项目前后字节相同|不是外部OAuth，不是宿主SettingsManager替身|
|retry-r3|两种400 gateway各2次，数字1308仅1次|原数字ID/5242880 bytes/864503000及Vertex/代理记录单列|
|stream-state-r3|grammar3大小各1send；Bedrock2大小各1send，partial/终稿/加密reasoning/GC分配记录|Bedrock SDK send受控；不代表wire头或所有provider资源上界|
|adapter-extra-r3|Completions空白3次；真实Agent identity2次|Responses/Google旧调用经回源核验，不重做|
|sdk-r3|真实faux4次，MCP2次，包含codemode嵌套|独立published SDK，主入口和扩展映射分开|
|instructions-r3|multi-turn0/1/1，单turn0/0/1；每次保存实际prepareCompaction|前一summary存在且此后仅split turn的特殊边界仍开放|
|recovery-r3-v3|实际seed1send、resume1send、prepare1次|真实SessionManager fork到toolResult leaf，明确不是自然abort末帧|

**FACT**：压缩源为隔离真实引擎产生的会话，没有用户会话。instructions源只读来自C1/q-v3/seed-c1-litellm.jsonl；每案冻结模型、leaf、usage、compaction设置、扩展清单、prepare结果和完整本地响应。recovery源由本轮真实adapter生成，并用实际createBranchedSession选择leaf；源hash前后相等。它们不模拟用户真实历史的内容分布。

**FACT**：失败夹具保留：sessions-r3的noTools=all抑制自建工具；filesystem-r3错误期待显示CR；workers-r3缺codemode暴露；recovery-r3持续length响应造成反复续请求，已只停止本任务确切PID；recovery-v2的abort追加assistant终态不满足目标恢复前提。最终v2/v3分别修正夹具后重新执行，未把这些错误归因产品。大失败日志以无损gzip归档，原始长度/完整SHA和解压校验见COMPRESSED-RAW.json；不得自动运行失败脚本。

**FACT**：原304次重放继续保存在C1/R2；本轮只跑受影响6帧样例与空目录拒绝。捕获末帧交换只属于兼容性夹具；实时partial修复不承诺历史恢复。所有计数从实际记录而来，不能用表内期待值生成上游响应事实。
''')
doc('LESSONS.md','''# C1-R3 复盘

**FACT**：npm归档并不统一以package/开头。R2 bootstrap导致@types/node多一层，真实编译TS2688；按实际顶层剥除后新目录复跑验证。此教训由现有“读实现、实际重跑、逐字节交付”规则覆盖，无需新增永久规则。

**FACT**：官方README也需要类型检查：codemode样例泛型遗漏导致TS2322，最小文档修正后严格样例与独立SDK真实调用通过。不能以named import、类型擦除或运行时成功代替编译。

**FACT**：探针的tool暴露、停止条件、终态位置和显示净化都影响实验是否命中目标。错误版本与原日志保留；修正的是夹具前提，不据此认定引擎缺陷。旧材料失联应先查leader归档；旧C3 README材料缺口已恢复。

**INFERENCE**：按具体输入/调用路径拆分覆盖，可以减少族级日志导致的过度关闭；若原始证据不满足表中输入条件，应重新打开对应行。现有回源与FACT/UNKNOWN规则足够，本轮不修改AGENTS.md等永久文档。
''')
doc('REPRO.md','''# C1-R3 离线重建与重跑

**FACT**：正式交付依赖本目录、相邻归档C1/R2/W3/W4/lead stable，以及核对过的共享跟踪输入和Dart包缓存；不依赖任何旧临时目录。使用新系统临时目录，不复用旧输出。主App仍为R2候选，不自动并入C3/startup/C2。

```powershell
$packet = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R3'
$task = Join-Path ([IO.Path]::GetTempPath()) ('pipocket-c1r3-replay-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $task | Out-Null
Copy-Item -LiteralPath "$packet/scripts/bootstrap-r3.py" -Destination "$task/bootstrap-r3.py"
python -X utf8 "$task/bootstrap-r3.py" 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1' 'F:/workspace/pi-mobile' 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R2' $packet
if ($LASTEXITCODE -ne 0) { throw '基线不同，先比较，不覆盖' }
python -X utf8 "$task/rerun-probes-r3.py"
if ($LASTEXITCODE -ne 0) { throw '检查失败，保留新目录原始日志' }
```

**FACT**：bootstrap逐项验证共享源hash、输入归档/SRI、manifest13/1.5.0、七结果文件，并逐步check/apply；自己建立home/agent/cwd/tmp与固定W1 npm、解包W3/旧1.3引擎，放置faux扩展。launch.py清除继承的敏感凭证环境，设置W4_ROOT/W4_CLI/W4_NODE，只使用假值。

**FACT**：rerun-probes-r3.py仅列成功版本入口：local、sessions-v2、filesystem-v2、workers-v2、exec-default、instructions、recovery-v3、mcp-cli、retry、stream-state、adapter-extra、类型正负例、独立SDK、官方生成器和最终App检查。每一步外层检查退出码；已存在输出目录拒绝覆盖。worker有一次真实65秒hold/60秒等待超时，exec会产生约258MiB假文本，属于指定边界实验。不要自动运行名字相近的历史失败脚本，尤其recovery-r3.mjs。

**FACT**：单项入口为 `python -X utf8 <新目录>/launch.py <全新日志名> <脚本文件>`；类型入口为rerun-types-r3.py，预期依次0/0/1/0/1，其中红例必须TS2322、主SDK负例必须TS2305。final-checks-r3.py冻结App源码、跑6案/空目录/analyze/63文件，外部协议不混算。重新核验旧证据可运行audit-existing-r3.py，不发送模型请求。

**FACT**：REPRO-VALIDATION.json与logs/fresh-*记录本轮第二个全新临时副本的bootstrap、全部类型正负例和SDK实际执行；没有再次批跑已充分验证的整套协议。模型/资源输入源码见各冻结JSON，官方来源为upstream-r3/SOURCE.json固定commit。

**UNKNOWN**：跨机器需要对应Windows Node/TypeScript native和Flutter/Dart依赖；package_config/graph或共享输入hash变化会停止。设备最终组合、真实OAuth不在本地重跑入口内。压缩失败日志按COMPRESSED-RAW.json解压后必须校验原始SHA，不重跑其失败夹具。
''')
# Bind directly usable C3 fixtures to the immutable candidate, not to an old task directory.
binding={'task':'C1-R3','candidate':{'manifest':{'assetVersion':13,'piVersion':'1.5.0'},'piSha256':digest(ROOT/'baseline/app/assets/engine/pi.tgz'),'sourceManifest':'FINAL-SOURCE-r3.json','dependencies':'FINAL-DEPENDENCIES.json','sevenFiles':'SEVEN-FILES-VERIFY.json'},'patches':json.loads((OUT/'PATCHES.json').read_text()),'c3Fixtures':[{'path':p.relative_to(OUT).as_posix(),'sha256':digest(p),'bytes':p.stat().st_size} for p in sorted((OUT/'c3').rglob('*')) if p.is_file()],'mainSuiteExcludes':['C3 status','lead startup','C3 experimental startup','C2 replacement assets'],'deviceOwner':'C3-R3 / W6-A','deviceVerified':False}
save('C3-BINDING.json',binding)
s=(R2/'C3-INTERFACE.md').read_text(encoding='utf8');s=s[:s.index('**FACT**：本轮仅ADB')]
s=s.replace('# C1-R2 → C3','# C1-R3 → C3').replace('docs/pi-1.5-handoff/C1-R2/c3/','docs/pi-1.5-handoff/C1-R3/c3/')
s+='''
**FACT（R3绑定）**：上表产品/测试/资产均保持对应完整SHA，本轮没有App产品delta。可执行c3夹具逐文件hash及最终源码/依赖清单见C3-BINDING.json。C1_R2命名是保留的协议夹具输入，不改名造新输入。旧CLI自检证据来自../C1-R2/c3-fixture-*，本轮未重做、不能称设备验收。

**FACT**：C3状态、lead startup与C3实验startup在独立副本的check/apply均0，详见COMBINATIONS.json；主63文件套件未包含这些内容，也未替换C2资产。相容检查不关闭最终组合运行。C3可用REPRO.md建立最终C1候选，再按其责任集成，最终组合需重新冻结源码/依赖/资产/APK。

**UNKNOWN**：C3-R3负责EngineService每请求pending关联和恰好一次完成、stop/restart清空、旧代末帧隔离；上述success/error/abort/large/interrupt画面、6MiB/单条回显/放大可见、设置页面写入恢复均未有本候选设备证据。交接文字不关闭。W6-A负责正式覆盖及恢复。本轮没有检查设备在线状态或安装APK，不转引历史在线状态为当前事实。

**FACT（执行边界）**：实体队列C3→C2→C4，优先专用模拟器；使用设备前明确归属。用户已授权主动切App，切换后仍断言包名和截图尺寸、每次点按前重新dump，禁系统返回。只在独立测试支持目录配置假provider/扩展、禁止发送用户历史。测试结束按明确测试ID删除自建配置/图片/记录并复读恢复空态；不操作旧被拒清理目录。
'''
doc('C3-INTERFACE.md',s)
save('CHANGED-FILES.json',{'appProductChangesThisRound':[],'carriedR2Seven':json.loads((OUT/'SEVEN-FILES-VERIFY.json').read_text()),'upstreamDoc':{'path':'packages/codemode/README.md','before':digest(OUT/'upstream-types-r3/codemode-README.before.md'),'after':digest(OUT/'upstream-types-r3/codemode-README.after.md'),'patch':'patches/C1-R3-upstream-codemode-readme.patch'},'reproRepair':{'path':'scripts/bootstrap-r2.py','scope':'only delivered patch; original shared file untouched','patch':'patches/C1-R3-bootstrap-archive-root.patch'},'newProbes':'scripts/*r3*; external dedicated entries, not added to 63 App logic files'})
print('R3 documents written')
