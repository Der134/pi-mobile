# C1-R3 局部协议交付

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

**FACT（收尾回读）**：双仓HEAD均与开工一致，共享App跟踪输入无字节变化。发现4项非主基线证据文件变化：C2模拟器日志/工具矩阵、C3续做报告/变更清单；完整前后hash与当前快照见END-STATE.json和INPUT-DRIFT-COMPARISON.json。不认定写入者，不覆盖这些材料。

**FACT**：C3较新续做记录已有其候选手机局部证据；本轮直接从candidate-source.zip读出的归并器SHA为426bf156e8ccffff887f5683caa9752fdf7148a6bc3a28bb09d184de3183d1c9，与本候选24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391不同，所以不能把其APK运行当成本候选通过。C2的两份Android lens补丁已单独记录完整hash，未应用到C1。

**FACT**：BASELINE-CHAIN.json另存七步check/apply及每步manifest/资产完整hash；final-files仅含逐项核对的七文件，不能以全量覆盖方式混入startup。Dart实际解析的64个包目录、2269个源/元数据/工具文件另存FINAL-DART-DEPENDENCIES.json。

**FACT（清理完成）**：本轮新建系统临时根目录已在归档和绝对范围核验后删除，退出0，复读不存在；原C1/C1-R2/C3拒绝清理目录未重试。详见CLEANUP.json。
