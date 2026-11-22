# C1-R5：原范围核准、官方基准及外部任务包

**FACT**：完整134编号、原声明和当前原owner全部保留；本轮评估为121本地、11部分、2未知。原15行中2行按限定范围修订、13行继续开放，原15行仍完整列在INCREMENT-15.json/md；没有删行、合并或改成不适用。本地满足不等于最终设备/外部平台/厂商/全部规范验收。来源：COUNTS.json、COVERAGE-ROWS.json、COVERAGE.md、OPEN-ITEMS.json；最终只读验证见FINAL-VERIFY.json。

**INFERENCE（两项状态修订）**：ai-016由部分→本地，只核准固定版本四种有界错误片段的独立持有关系；schema-007由未知→本地，只核准固定官方完整比较入口已实跑完成。依据分别为ai016/AI016-CONTRACT.md的四真实路径及已有释放证据、benchmark-platform/完整六阶段结果。若四路径出现片段固定原文的反例，或固定输入/任一基准阶段核验失效，应撤销对应修订。这里是证据范围评估，不是用户接受新产品契约。

**FACT**：已读根AGENTS、PROJECT、TODO、MEMORY架构约定及指定R4/续做/leader材料，先检查当前会话和新成果。R4当前482项、续做185项、R3当前736项全部逐字节匹配；REPRO路径修正已应用且SHA等于leader记录，benchmark无来源“用户禁止”归因已修正，本轮不重复apply。旧件仍在leader before。来源：MANIFEST-CHECK.json、INPUTS-START.json、PATCHES.json、evidence/threads-snapshot.json。

**FACT**：固定C1资产pi 1.5.0/assetVersion13，pi.tgz SHA为`65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`。前代C3-R3 final-ui归档SHA匹配且7个C1文件均已含R2。资产完整清单25项，相对C1为23项字节匹配，engine_manifest.json/settings.json两项是既有CRLF/LF字节差异，不能写25项字节全匹配；两代C3全部25资产逐字节相同，两个JSON规范化LF后的哈希才与C1一致。首次汇报漏列2项已更正，原false和断言失败保留。来源：PRIOR-C3-SEVEN-ASSET-VERIFY.json、C3-R4-LATEST-BINDING.json、FAILURES.md。

**FACT**：接手期间有较新C3-R4真实产品成果，已另核其final冻结归档600/600源码成员、5处代码/测试变化及主APK（SHA `eec9bcfbe5175984016d3f56e28306b2e2fac609e6a1ca25d0bfcd00fdd0a771`，123066611B，ZIP正常、pi.tgz匹配）。其日志实际为analyze零问题、逻辑63/63、runtime70，源码前后无漂移；这些是C3本轮检查的回读，不冒充C1重跑，也不关闭C3设备矩阵。新取消接线优先，未重复叠加R2或自行改EngineService。C2-R5仍在执行，最新输入快照单列，未覆盖其资产/源码。来源：C3-R4-LATEST-BINDING.json、LATEST-PEERS.json、evidence/threads-latest.json。

**FACT（ai-016）**：四入口为telemetry span、Mistral截短provider body、pi-messages诊断body、Radius gateway错误；固定changelog及实际发布ownedSlice调用均已回源，各自有真实候选入口证据。完整diagnostics由调用者主动保留message/stack（可解析JSON另有details.error），这些字段仍大不证明有界body仍引用原文；仅保留details与whole/none的真实HTTP实验、撤引用后的WeakRef/GC结果分别保留。原R4、续做和leader已充分执行的HTTP/GC均未重做。来源：ai016/四路径矩阵、RESULT.json、INPUTS-SHA256.json。

**UNKNOWN（独立可选预算契约）**：整个诊断对象是否需要总预算、计量单位/数组或字段范围、保留时间、完整message/stack/parsed-error展示与导出兼容，尚缺经核准的产品契约。该项单列CONTRACT-REGISTER.json，不新增第135行，不默认截断、删堆栈或更换错误展示；若以后明确要求，先定验收反例及上游版本策略。

**FACT（schema-001）**：9项真实expected/actual差异完整保留，分别为4个可选content、3个vocabulary/format策略、2个跨draft；固定README支持范围及原规范结果均不反向算通过。实际工具参数经pi-ai的pi-schema compile（显式formats/coerce/unresolvedRefs），models.json则TypeBox Compile；六包固定源码904文本文件与原依赖清单匹配，subagents存在任意outputSchema实际入口。静态未找到某关键词不能断言从不使用。支持范围、实际消费者、动态输入风险及目标建议见schema001/SCHEMA001-SCOPE.md及KNOWN-DIFFERENCES.json。

**UNKNOWN（schema-001仍部分）**：需要明确接受固定范围适用于本次迁移，或指定哪些反例需要上游修复；建议未当用户拍板。要求全规范零差异时，须真正expected==actual，并独立核准新版本/锁/依赖/资产身份/恢复影响。当前没有新增content解析、文档解析器、完整JSON Schema或修改固定引擎包。

**FACT（schema-007）**：固定官方`npm run bench`完整入口实际启动两次：Windows前五阶段有输出，size路径错误退出1；真实WSL Linux x64原样源码完整六阶段退出0，wall4:41.87，maxRSS706728KiB（不是并发进程树总峰）。Node24.21.0、npm11.19.0；原锁SHA `802adbf0a5e093830226723f37b8971ce42eee442181a1471e0b70b1396b244a`，Linux71依赖包/5532文件哈希，Windows70包；两个平台各2949官方源码文件不变。所有比较器精确版本/来源/integrity、默认15轮×30ms、setup1000/memory3200、正常/no-eval速度、设置、内存和体积结果见benchmark-platform/BENCHMARK.md、RESULT.json及完整JSON。依赖仅进本轮系统临时开发环境，不进App。

**FACT（规范与比较分列）**：Linux benchmark的pi-schema真实结果4204/4213，core2222/2223，9差异仍在；这是官方入口附带比较，未另外重跑9例。Windows路径分区/format传参问题使其规范汇总不适用，原输出保留，未修上游脚本。机器共享且运行有重叠，只报告本次样本，不宣称跨平台提速、全局复杂度或稳定排名。来源：benchmark-platform/完整原始日志和结果。

**UNKNOWN（033/038）**：当前真实Windows/WSL x64不具备目标ARM32/macOS，两个编号保留未知。已交可执行任务：固定pi-apk/Node22.19.0及官方包SHA、原守卫+rg伴随入口、真实身份前置、每入口60秒外层、PID/PPID/PGID、告警/零下载、sentinel及后代退出判据。未在错平台运行制造失败数量，未注入平台或ps。缺对应执行环境及原输出，原owner不变。来源：benchmark-platform/PLATFORM-TASKS.md、run-external.py。

**FACT（四行OAuth）**：020/032/ai-018/mcp-002各自完整用例已准备，ai-018再分Radius browser/device、Copilot、Kimi、Meta。固定真实服务URL、metadata来源、消费者、所需账户同意、回调/轮询、受保护资源、最小工具回合及恢复清理均分列。本轮只做2次公开metadata GET：pi client文档和Radius discovery均200，原响应及SHA保存；没有grant、令牌、登录、推理或工具调用。30受控URL不重跑，不把MCP结果当供应商接受。来源：oauth/OAUTH-CASES.md、PUBLIC-METADATA.json、REVIEW.json。

**UNKNOWN（OAuth仍部分）**：尚缺指定受保护MCP服务URL、scope/只读工具名及参数、各供应商账户同意/entitlement和实际回调或轮询结果；模型工具回合另需明确额度/计费授权。默认Radius虽有公开服务，不等于账户同意。App供应商页只展示OAuth说明，不是这些登录消费者；设备部分交C3/W6，本轮不争设备、不索取或读出/复制真实凭证。

**FACT（C3/C4交接）**：四设备/渲染/进程判据已发当前C3-R4；098/115的C4可执行交接及44路径明细已落地，当前会话检索未定位C4可直接续接标识，未新建竞争设备会话。44条按原遍历规则分1元字段、21容器、4ref、18标量/联合；所有ref已跟随，目标自身仍无description、部分子字段有说明。实际已读移动表单边界与外部编辑器未知分开；未当44个App缺陷，不新增编辑器。原owner及C3→C2→C4队列保留。来源：CONSUMER-HANDOFF.md、HANDOFF-DELIVERY.json、consumers/FIELD-44.json/md。

**FACT（改动和检查）**：C1本轮App/引擎产品修改0、资产delta0、新库运行依赖0、App analyze/完整逻辑/runtime/构建新增0；原不变C1候选复用R3实际analyze No issues found和63/63，日志及源/引擎清单SHA在REUSED-APP-CHECKS.json。这不替代较新C3/C2组合检查。只新增核准、基准、任务包装及交付文档；无需产品补丁，不做git提交。共享App字节和双仓状态收尾对照见END-STATE.json。

**FACT（归档与清理）**：输入、依赖、源码、资产及证据SHA均可追溯；本包ZIP、逐成员SHA和清单复核见ARCHIVE-MEMBERS.json、SHA256.json、FINAL-VERIFY.json。基准子包先归档核验后清理本轮自有根；Windows删除被自动审批审查在CreateProcess前拒绝，理由blocked by policy，未换方式重试；Linux独立根及存在性复读的实际结果见benchmark-platform/CLEANUP.json。原审批拒绝目录未触碰。

**INFERENCE（复盘与下一步）**：现有AGENTS已覆盖范围、回源、逐字节核验和失败保留，不新增永久规则。C1/一期仍需13行所列真实平台、账户、设备、消费者及schema范围条件；按OPEN-ITEMS.json、INCREMENT-15.md和REPRO.md交原owner续接。完整诊断预算是另项可选契约；它不阻塞原有界片段核准，也未被本轮擅自实现。
