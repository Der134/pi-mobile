# C1-R4 — 本地增量已执行，C1仍开放

**FACT**：134编号不变；原82本地/23部分/29未知，本轮为119本地/12部分/3未知。52行增量均保留原owner、原断言及跨任务依赖；37行新增本地满足，15行仍有具体剩余判据。没有删行、合并计数或改成不适用。依据：COUNTS.json、COVERAGE-ROWS.json、INCREMENT-52.json、OPEN-ITEMS.json。本地满足不等于全部平台或最终页面验收。

**FACT**：开工读根AGENTS/PROJECT/TODO/MEMORY架构和指定R3/leader材料；双仓开工HEAD/status、输入哈希与后续交付快照见 evidence/START.json、root/app状态文件、INPUTS-START.json。当前R3清单736项全部匹配；leader已记录的17历史前缀、4个invalid.tags说明修正是开工基线，不是产品漂移。没有修改R3、leader before或共享App。

**FACT**：仅建立一个新的Windows系统临时主根，按原REPRO逐步check/apply W3→W4v2→stable→C1v1→guard→R2产品→R2 tests，14个补丁操作均0；manifest13/1.5.0，W3 pi SHA256=65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c。七文件逐字节匹配R2，归并器=24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391。没有以files快照覆盖拼树。依据：BOOTSTRAP、baseline-logs、BASELINE-CHAIN.json、ASSETS.json、PRIOR-SEVEN-FILES-VERIFY.json。后四阶段资产不变由补丁路径和最终实际哈希证明，已标INFERENCE，不伪称逐阶段另做了资产采样。

**FACT**：已实际运行的重点入口包括官方放大glob；system/tools/reload导出；codemode union/discriminant/多行describeTool；缺包reload警告/重试和实际CLI显式install退出1；有previous summary的当前split turn；真实tool_search和OpenAI/Kimi移除/重声明；固定K3-256k目录；Bedrock/OpenRouter图像UA；NIM/OpenCode hook和Cloudflare/GitHub请求；device_code默认/false组合；四类有界错误路径及MCP真实HTTP错误。每行入口、原始输入、预期、反例、观察和证据位置见INCREMENT-52.json，合用实验的hitForThisRow分别说明命中条件。

**FACT**：单个真实引擎会话有1027条目，导出后Chrome可定位1024 DOM条目、5个system条目，脚本错误0；CJK强强调700/斜体italic，已目视实际截图。不是1000个独立会话文件，也不代替Flutter页面。依据：evidence/session、browser-v3。

**FACT**：固定官方运行断言包括schema规范8426（含9个官方声明的失败预期）、coercion45、telemetry22、流参数/释放19、transcript24、OpenCode header5、配置schema15。配置先通过14条，另一条因适配器主题路径错误未执行，修正实际官方主题路径后单独通过；原失败未覆盖。这里使用随包的一次性断言适配器，不声称运行了Vitest本身；类型擦除后的类型断言不计为类型检查。源码归档固定commit f9a26365568127461c47a07a37dcb42c140a3ac5，SHA见ARCHIVES。没有由少量样本宣称全局复杂度。

**FACT**：glob默认放大输入100000项约801ms、maxRSS331456KiB；有界64项约9ms。MCP32MiB错误body保留8192字符，四轮GC后heapUsed增量约2.3MiB。Mistral实际错误、Radius实际配置错误和pi-messages的details.body各以16MiB原输入独立观察；不是仅测输出长度。条件、内存字段和原始输出见对应heap JSON。

**FACT**：pi-messages完整diagnostics数组另有未截短的error.message/stack（各约16MiB）；保留整个数组时external内存比基线多约18MiB。仅保留有界details.body时该原body不再留存。故ai-016保留部分状态，不以有界字段通过宣称完整对象已释放。依据：pi-whole-diagnostic-heap.json、error-heap-details-pi.json及固定diagnostics.js/pi-messages.js。**UNKNOWN**：完整诊断对象是否应当有界需明确契约及上游处置；本轮不擅自改变错误展示/堆栈契约，也没有将此项写成已修复。

**FACT**：P2实际入口覆盖了更新环境/全局setting优先级与三占位参数；真实bundled npm11.19.0在junction中的两轮离线本地包安装/移除及锁文件；失败清理后继续、更新未变警告、技能警告、资源去重/大小写路径、同资源prompt对照、PNPM_HOME实际update错误分支、标题控制字符、managed marker/BOM、上层managed npm ci参数、固定todo错误渲染。进程边界替身逐项注明；只有本地tarball实验实际调用npm，未更新共享npm或桌面配置。

**FACT**：Linux证据使用WSL2 Linux6.18.33.2 x64及校验过的官方Node24.21.0。实际exec忽略SIGTERM后5522ms结束；另一个真实进程组的shell和sleep后代在ps中均不存在。实际pi-ai CLI以受控Meta响应两次写入auth，新建和原0644均stat600；没有把Windows ACL当成POSIX权限。删除cwd首次受DrvFS导入超时影响；同W3归档在新Linux临时目录解包后，实际CLI返回1和可读change-directory提示，无uv_cwd堆栈。原错误日志与新证据均保留，Linux临时目录独立清理。

**FACT**：OAuth URL五消费者×六scheme共30个本地入口案例，允许http/https，拒绝file/search-ms/javascript/data；确认前即中止，不完成任何厂商授权。MCP原metadata拒绝及OpenRouter原hook证据回源复制并记录hash，新调用0。CALLS.json按实际记录的传输、纯payload构造、进程执行和断言分列，失败适配过程保留，不能相加充当请求总数。未逐次记录的内部fake-provider调用数不编造。

**FACT**：App284源码、1.5引擎6418、1.3对照6291、固定npm13579文件匹配R3。旧类型清单9671项中，73个缺失项全是node v22.19重复子目录；全部逐项映射到哈希一致的规范文件，新目录9598项。保留原失败校验、完整差异、当前清单，没有忽略校验或补回旧重复树。依据：FROZEN-VERIFY、TYPES-DIFFERENCE和CURRENT清单。Dart依赖清单明确沿用历史；本轮未执行Dart。

**FACT**：没有App产品变化，直接回源R3原analyze的No issues found与完整逻辑63/63日志，且源码已逐字节匹配；本轮新增App检查次数0，不冒充重跑。完整逻辑不含C3状态/startup/C2替换资产。依据：REUSED-APP-CHECKS.json及PRIOR-FINAL-CHECKS。

**FACT**：C3状态、lead startup及含C3实验startup的文本组合分别check/apply0，未并入主候选。当前C3较新的final-ui/candidate-source.zip七个C1文件全部匹配，包括R2归并器；不能再沿用旧C3候选缺修复的结论。C3新UI修复、设备诊断和C2-R4替换资产仍是独立组合责任，不覆盖这些成果。C3-INTERFACE.md和C3-LATEST-BINDING记录最新绑定；文本相容不等于组合运行通过。

**UNKNOWN**：剩余15行包括C3实际渲染/性能和Android进程验证，macOS/真实ARM32，外部OAuth，C4编辑器/页面消费、pi完整diagnostics契约、schema9个官方已知规范失败和无可靠基准的schema-007。每行缺失判据、原owner和复跑入口均在OPEN-ITEMS。未做本轮设备或外部OAuth，不争用手机/平板；队列C3→C2→C4。

**FACT**：本轮没有确认需要修改App/引擎的新增产品缺陷，没有新增库、开关、重构、资产delta或版本/许可/恢复变化。SDK文档只选择leader652字节README补丁，check/apply0；它不是引擎产品补丁。现有规则足够，不新增永久规则；无需git提交。最终双仓/输入变化对照、交付清单复核和本轮自有临时目录清理见END-STATE.json、FINAL-VERIFY.json、CLEANUP.json。旧审批拒绝目录未触及。

**FACT（清理边界）**：交付归档逐项核验后，自动审批审查拒绝删除本轮Windows临时根，理由为blocked by policy；删除进程未启动，复读目录仍存在。没有换工具、拆分删除或改名重试，原审批拒绝目录未触及。当前清理未完成，详见CLEANUP.json。后续Linux临时根由脚本实际删除；首个Linux根在后续预检时已不存在，未认定删除者。
