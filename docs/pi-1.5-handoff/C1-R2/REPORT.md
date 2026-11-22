# C1-R2 报告（2026-11-05）

**FACT**：交付局部可集成候选，C1未关闭。基于真实引擎多工具帧复现并修正一处ChatReducer归并错误；补了实际SettingsManager写回、严格类型/参数校验、指定协议/分类器图片链、压缩新分支与C3可执行接口包。旧162次流式捕获和原四压缩案不重做来代替缺口。依据：CHANGED-FILES、ACTUAL-COUNTS、COVERAGE、原始logs。

**FACT**：W0固定377条变更与C1既定134行分开。本轮134行为30 FACT_LOCAL、55 FACT_PARTIAL、49 UNKNOWN；FACT_LOCAL仅满足所列本地断言，不代表厂商接受、设备通过或整轮C1完成。原25 FACT_PARTIAL不是25行完整通过。逐行原文/来源行/剩余具体断言/优先级/负责方/关闭条件在COVERAGE-ROWS.json和OPEN-ITEMS.md。

## 版本与隔离

**FACT**：双仓HEAD开工/收尾一致：根 `69ec483749f2139a548b6e2de4df968ca04e81b9`；App `7182ed947b97aba909dd39858d0ac0455b53262f`。status原始输出及完整SHA在REPOSITORIES.json；不从文件变化推定写入者。仅自建系统临时副本改源码，交接仅C1-R2；不改共享pipocket、桌面.pi、feature-book或其他worker临时目录；无git提交。

**FACT**：基线依序共享App跟踪内容→W3文本及candidatepi→W4v2→lead stable→C1v1→leader replay guard→R2产品/测试。每步check/apply及cwd/退出码归档；CRLF不匹配的首次guard失败保留，确认输入后以对应行尾设置应用。stable不是正式发布批准；未叠dialog-route，未用含startup的files全量覆盖。

|FACT固定输入/输出|完整SHA256|
|---|---|
|W3 pi.tgz（13/1.5.0）|65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c|
|W4v2|ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282|
|C1v1产品前置|e8bacb4737f27c4c831cf5f5a8361dda6a90ccf95fc0f38cb0f29c2c49c8cfe1|
|leader输入保护|3585dae7b3088362d5e45c133d7bf1779dfe1b752e629538deb02f175163d0ec|
|R2产品delta|60da8e418618a90ae08aa9e1fecef46acaf1d6e512b695519c8d199cdd01c6aa|
|R2最终测试|b9742a5c877875e51ad5f2c192e54e25654556ff2238f920323d83c0a096e7f7|

**FACT**：当前C1清单1894项全部匹配；lead followup清单130项全部匹配。输入完整SHA在INPUTS/ADDITIONAL-INPUTS/INPUT-DRIFT，最后展开依赖含build目录在COMPLETE-*；首次FINAL-*清单排除了build目录，不能作为完整依赖清单，后者补齐。上游固定commit为f9a26365568127461c47a07a37dcb42c140a3ac5，编译器TypeScript7.0.2、TypeBox1.3.27、声明包1.5.0，npm原包与integrity归档。

**FACT**：收尾三个输入漂移为TODO、C3-R2 README/SHA。TODO差异已留档；C3当前140输出匹配，恢复旧SHA清单可逐字节验证仅README条目变化；产品status-tests.patch哈希未变。较新lead/C3-R2-review已读，C3-R3负责最终组合/Android，不引用其旧62/62/33项证明本候选。**FACT（leader补正）**：旧README全文已在lead/C3-R2-review/before/README.md找到，前后哈希分别与本轮INPUT-DRIFT一致；完整差异见lead/C1-R2-review/recovered-readme.diff，此材料缺口已关闭。无进程审计，不认定写入者。

## 产品修复与实际调用

**FACT**：真实持久CLI三轮各3个同名工具/不同ID，success/error/abort的partial update分别9/9/8次、各3个tool end、各1个settled，发送2/2/1、pending均0（ACTUAL-COUNTS）。连续覆盖、交错终态、成功终稿替换、抛错/abort图文保留、卡片唯一/内容归属/图不重复/耗时/标记清理均由真实ChatReducer重放断言。

**FACT**：C1v1归并在前轮同名卡已存在时删掉新abort卡：同帧旧码退出255（abort/c1-abort-A unique card:0），最小一行修复按非空toolCallId优先去重，同帧新码退出0；实际顺序及交换捕获末帧共6案。交换只称兼容性夹具，不冒充自然顺序。产品仅chat_reducer.dart；测试独立补丁，无重构、库或配置开关。

**FACT**：history-r2启动真实CLI读取三份会话副本，原件hash未变；工具终稿存在，本轮partial文字没有持久化。因此修复只覆盖当前实时界面，未宣称历史partial恢复。跨会话持久化需求仍需上游契约与写盘/恢复专项。

**FACT**：SETTINGS-MANAGER.md记录App真实入口plain/BOM写回、全局MCP/模型/假凭证、未知字段/URL/env/headers保持、合法枚举/codemode删键、项目只读、损坏拒绝/备份/恢复。未拿引擎启动未写文件哈希代替App写回。C4产品文件不改，只交新增宿主测试；Android页面证据单列。

**FACT**：TYPE-CHECK.md与PROTOCOL.md记录真实声明编译/166校验探针/83输入双版/Format回调，以及45个v2适配器用例、Claude子项、费用/端点/数字分类、SystemOne SDK及codemode、身份头/遥测、真实pi.exec、streamProxy/pi-messages入口、自然照片/alpha边界。每个请求均保存模型/上下文/响应序列/发送次数；不手写分类器返回值证明上游。

**FACT**：只新增压缩阈值/扩展替代/取消三案，实际G/H/P=1/1/1、0/0/0、0/0/0；各有真实prepare、leaf、模型、usage、设置/扩展、源会话hash和完整发送序列。原四案2/1/0与2/1/1沿用原始证据；无用户会话，来源是合法真实引擎生成的隔离会话，与用户私有历史内容/规模不同。

## 最终检查

|FACT检查|最终结果与原始来源|
|---|---|
|同帧红/绿|255→0；logs/multi-replay-before-v2、multi-replay-after；最终multi-final-v2退出0|
|旧真实帧重放|304=150+30+120+4，四目录均退出0；REPLAY-COUNTS-v2|
|空目录保护|退出255且no RPC replay cases found；empty-replay-must-fail-v2|
|实际SettingsManager宿主|plain/BOM两案，退出0；settings-host-final-v2|
|最终analyze|退出0且明确No issues found!；analyze-final-v2|
|最终完整逻辑|63/63、退出0；logic-final-v2；不是历史62/62|
|冻结复核|FINAL-SOURCE-v2与检查结束逐字节相同；FINAL-FREEZE-VERIFIED-v2|
|独立新目录重跑|bootstrap逐步复建/7变更文件hash相等、类型及多工具再次实际运行0；repro-*-final|
|最终补丁|C1基线与C3不重叠组合check/apply0、7输出字节相等；final-patch-v2-*|

**FACT**：逻辑文件62→63因新增multi_tool_frames_test.dart自动发现；原304外部重放、6新帧兼容案和2宿主案例单列，不混入63文件。最终主套件不含C3 status-tests组合、startup或C2新资产。组合仅完成补丁相容检查，运行验收仍待C3。

**FACT**：首次最终编排漏120重放且analyze退出0仍有1条info，曾误报已通过；本轮明确更正，原记录保留。修正测试字符串后重新冻结、完整补跑63/63并断言输出零问题，最终以v2记录为准。另一次整目录freeze新增ModuleAnalysisCache，单独归档，冻结源未变；无写审计不归因。

## 未关闭与交接

**UNKNOWN**：C3-R3/W6-A仍需最终APK对应的EngineService pending/完成次数、停止重启/旧代帧隔离、partial文字图片实际可见、500KiB/abort/断流后新请求、App6MiB/回显/放大像素。c3目录提供真实CLI自检过的可运行SSE、扩展、模型与图；文字交接不等于关闭。见C3-INTERFACE.md。

**UNKNOWN**：外部MCP OAuth缺已授权服务URL/metadata、可用账户同意、回调和受保护工具调用；受控DCR/假token/state/字符串拒绝不代表真实授权通过。不索取用户API key；继续其他本地项目，不因这项停轮。

**FACT**：本轮ADB只读时手机3B1647011PA00000/PMA110与平板02888C1205441540/25053RP5CC为device；未输入/切换/安装/改用户配置，故无本轮设备测试残留。物理队列C3→C2→C4，正式覆盖恢复归W6-A。历史设备版本不是本轮实装版本证据。

**FACT**：所有本轮代码/日志/夹具/脚本归档并在清理前逐字节复核；最终清理状态以CLEANUP.json及原始清理工具日志为准。旧C1/C3被拒删除目录完全不重试，不换工具、改名或拆命令绕过。复盘见LESSONS-REVIEW，已有规则覆盖，不堆叠永久规则。

**FACT（维护）**：产品补丁固定C1v1后ChatReducer；上游/基线变化时先check与源码比较，再以归档真实帧做同帧红绿、304+新多工具、受影响检查及最终完整套件。补丁检查拒绝漂移，不提供force覆盖。完整7变更字节已在独立复建验证；不依赖原临时目录。

**FACT（最终清理）**：自动审批在进程创建前拒绝本轮清理准备，原因仅`blocked by policy`。删除未执行，新临时根仍保留；详见CLEANUP.json和logs/cleanup-policy-rejection.json。本轮不换工具、不改名、不拆命令重试。交付物已独立归档/复核，重跑不依赖该临时根。
