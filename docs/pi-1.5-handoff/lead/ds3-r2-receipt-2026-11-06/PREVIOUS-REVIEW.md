# DS1-R3、DS2-R3、DS4-R2 复核与当前派发决定

**FACT 事实｜身份**：INPUT-VERIFY.json 记录三份清单逐项双读：DS1 275/275、DS2 11/11、DS4 124/124；额外文件均属于各自明确排除的元文件。封存完整只证明这些文件未漂移，不证明实现可用。原交付未改。

## 当前接收决定

| Worker | 决定 | 后续 |
|---|---|---|
| DS1 | **INFERENCE 推断**：接受安装类调度“无可证 Job 即拒绝”的规则；R3 入口实现不接收 | DS1-R4 修启动握手、Job 状态硬门及异常收尾；局部候选已附 |
| DS2 | **INFERENCE 推断**：接收来源核验、历史根因和已归档局部证据；R3 产品候选不能接入 | DS2-R4 先修源码/目录/打包/NOTICE，再真实构建和验证；不能只补采集 |
| DS4 | **INFERENCE 推断**：接收同字节运行增量与本轮已测 SDK customTools/override/registry 范围，供 DS5 条件接入 | leader 修构建直接输入预检小错；本轮无需再开 DS4 返工 |
| DS3 | **UNKNOWN 未知**：本轮未收到新的合格设备脚本接收材料 | 延续此前任务；DS5/DS6 核最新 leader 接收状态，不把旧 C/D/E 当合格 |
| DS5 / DS6 | **FACT 事实**：本轮没有新的最终包或设备验收证据 | DS5 可先做已接收部分的集成准备；最终冻结等必要实现，DS6 阶段 B 等冻结接收 |

## DS1：出口修正仅是局部候选

**FACT 事实**：R3 已修首次纳入时父进程代际判断，已有真实短命中间父 Job 清理与正常退出遗留清理证据。仍存在三个可复现门缺口：① Terminate 失败/仍有活动进程可返回 124，正常残留或 Job 查询未知可返回 0；② 未 ready/未纳管仍写 go，launcher 等待耗尽后直接运行；③ kill-on-close 配置失败未在启动前拒绝。原文、原脚本与检查见 DS1-REVIEW.md、HANDSHAKE-CHECK.json 和 JOB-GATES-CHECK.json。

**FACT 事实**：leader 另存 DS1-job-result-gates.patch 与后像。原尾部与修后尾部的六组受控状态检查、PowerShell 解析均已执行；原错误放行已转为拒绝。该检查不调用真实 Job API/CIM/kill，不证明全入口或握手已修。完整过程见 DS1-CORRECTION.json、JOB-GATES-CHECK.json。

**UNKNOWN 未知**：启动前硬门、唯一信号、真实失败收尾、入口被强杀时 kill-on-close 的最终字节证据仍缺；由 DS1-R4 补证。自然 PID 复用与真实 CIM 故障不要求破坏环境来制造。

## DS2：本次不能作为可运行产品候选

**FACT 事实**：0001 新增两块同作用域的 tools 声明，其中一块使用转义字面路径；正常块建 support/tools，既有环境却导出 support/pipocket-lens-assets/tools。0002 新增了未完成的 static const 声明，真实 Dart 解析失败。leader 候选仅删除错误新块/残缺声明、对齐既有 dest/tools、拒绝占用普通文件，未接受或重做堆策略。两份修正版对 FINAL16 的 check/apply 与后像核对通过，解析通过；完整 analyze/build/runtime 未执行。依据 DART-CORRECTIONS.json。

**FACT 事实**：固定 FINAL16 的 LensAssets._matches 第106–128行检查展开树，第122行拒绝任意 Link、第125行拒绝清单外普通文件。**INFERENCE 推断**：小修候选把链接放入 dest/tools 后，下一次 ensure 会将资产判为不匹配并重新安装；这不是已接收的最终目录方案，缺真实连续两次 ensure 与安装次数/marker/字节证据。DS2须在保持完整性/归属安全门下修完整生命周期，不能简单允许任意链接绕过校验。

**FACT 事实**：R3 APK 的 kernel_blob.bin 与 FINAL16 相同，57,974,560 字节，SHA256=16da18f8d4497bb8fd3ddc8fc3f48a077bc27e6e985b40c3f6693266ae758ab7。它未包含新增 Dart 实现，不能验证工具链接或堆策略。APK 位于 DS2 临时目录，未列入耐久 R3 清单；本轮仅只读核验，未接管运行。依据 DS2-ARTIFACT-AUDIT.json。

**FACT 事实**：APK 内 tgz 顶层为 notices/npm/tools；原有效包顶层统一为 package。真实 EngineAssetTransaction 解包器要求统一顶层并剥首段。**INFERENCE 推断**：R3 包会在实际安装时因顶层冲突失败；本轮未运行有写入的解包测试，不把源码推导写成设备实测。依据固定 FINAL16 app/lib/engine_asset_transaction.dart 的 _extract 和 DS2-ARTIFACT-AUDIT.json。

**FACT 事实**：耐久 notice tgz 仅比原树新增 cue 一份，checks/patches-r3.json 仍有 12 条 NOTICE_TEXT_MISSING；APK 含另一份普通 tgz。两份完整哈希和逐顶层计数见 DS2-ARTIFACT-AUDIT.json。收到的“含 13 份 NOTICE”与实际内容不符，不能接收此表述。

**FACT 事实**：JS 新分支在原信任判断之前探测环境目录，未校验绝对路径/受管归属；当前 App 会覆盖为固定目录，因此没有当前 App 被项目利用的证据。堆策略只注入 RPC，新增任意整数环境开关无边界；继承的 NODE_OPTIONS 被替换，但之后展开的 engine_args.json 显式配置仍优先。依据原 0003 补丁与 checks/engine-heap-patch.json；缺两条通道和资源实测，不能接受默认稳定结论。

**FACT 事实**：DS2 最新回复继续明确引擎未启动、无工具层结果；R3 耐久清单内也没有 REPORT.md。**UNKNOWN 未知**：实际运行原始日志、结束/清理记录、最终源码构建与工具层绿例由 DS2-R4 耐久交付，不能用“只差一次采集”替代以上修复。

## DS4：接收范围与小错更正

**FACT 事实**：R2 两补丁和 82 成员 bundle 与 R1 run2 一致。customTools 实际调用 createAgentSession，14 次调用为 7 次执行/7 次拒绝；override 使用真实 AgentSession 与同树 Agent，4 次调用为 2 次执行/2 次拒绝。共享参数/文档身份、同对象更新、替换、provider 声明剥离有原始日志支撑。来源为原 R2 checks/SDK-CUSTOMTOOLS.json、SDK-AGENTTOOL-OVERRIDE.json、MODULE-REGISTRY-DISCRIMINATION.json。

**FACT 事实**：原 run-safe-build.py 只预检 12 个直接输入，漏了官方脚本显式构建的 8 个 OAuth 文件。leader 修正版枚举 20 个直接输入；逐个缺失的 8 组检查均在启动构建前拒绝，完整输入对照才调用构建。该检查用受控文件视图及构建调用记录，不运行官方 rmSync 或真实重建；不承诺传递依赖全闭包或失败事务恢复。依据 DS4-PREFLIGHT-CHECK.json、DS4-preflight-inputs.patch。

**FACT 事实**：customTools 的 validToolCallsExecuted 中 .every(()=>true) 恒真，不计作独立有效断言；逐工具次数和原始执行记录仍支撑上述 7/7 结论。RED JSON 的 scope 写 unresolved，而实际红例为 expected >= 10。43 schema 在 R2 新增的是路径集合检查；字节依据继承已接收 R1 加 82/82 相等。此处只追加勘误，不改原封存；见 DS4-ERRATA.json。

**FACT 事实**：leader 另存 DS4-sdk-assertion.patch，按14次调用的独立预期、toolCallId/toolName/isError检查终态，替换恒真断言。新表达式接受已归档真实事件投影，拒绝5种明确标注的篡改对照，候选语法检查通过。这里只验证断言表达式，不是重新执行整个SDK探针；旧完整探针的已清理工作路径和封存输出不可直接复跑，DS5需复制到自己D树适配。依据 DS4-SDK-ASSERTION-CHECK.json。

**UNKNOWN 未知**：完整 coding-agent 类型检查仍有 91 项错误，可分发 SDK 声明未产出；原 case 1/2 metaschema/registry 机制、动态 MCP 文档输入、App 全门及设备仍缺对应证据。既有九例编号/expected 与 134 行 owner/status 不改，SDK 局部接收不等于全部规范或外部条件关闭。

## 边界与下一步

**FACT 事实**：本轮小修仅在独立候选/自有 D 临时目录验证，未应用到共享 App、未操作 ADB/设备、未调用真实模型。自有 D 临时目录已核归属删除并复读不存在，见 CLEANUP.json；旧拒删目录和 DS2 运行目录未清理。

先并行派 DS1-R4、DS2-R4；DS5 同时准备 DS4 已接收字节和构建输入。必要实现经 leader 接收后 DS5 冻结一次新的最终身份，再交 DS6 平板阶段 B。DS6 可先做阶段 A 采集准备；手机继续缺证据。文档部分仍为二期，本轮不扩展范围。

**INFERENCE 推断｜复盘**：本轮重复出现“补丁文件完整但实际运行字节不同”“预检枚举不全”“状态记录未进入最终出口”。现有 AGENTS §0/5.2/5.3/5.8 已覆盖，不新增重复规则；worker 应把真实源码构建和终态硬门落实到本轮验收。
