# C1-R4 续做核验与本地补证

**FACT**：接手时已有C1-R4完整交付和TODO登记。先核验C1-R3当前736项、C1-R4原482项，全部逐字节匹配；leader已记录的17条历史前缀与4条invalid.tags修正作为当前输入，没有判为产品漂移。原R4完成了原52行中的37行本地关闭条件；本续做保留134编号、119本地/12部分/3未知及原owner，剩余15行。没有覆盖已有R4报告、清单、原日志或并发成果。依据：MANIFEST-CHECK.json、INPUTS.json、COVERAGE-ROWS.json、INCREMENT-52.json。

**FACT**：本次新增6次真实pi-messages本地HTTP400请求（3独立Node进程，各1KiB预热+16MiB响应），没有厂商/计费发送。保留完整diagnostics时，heapUsed+external增量17,323,448 bytes；仅保留有界details时544,552 bytes；不保留结果时527,096 bytes。随后丢弃引用、8轮GC，结果/诊断/error/details的WeakRef全部不可达，增量约528KB。依据：lifetime-{whole,details,none}/result.json、transport.json、logs。响应由实际本机HTTP服务逐块发送，调用真实候选stream，未自行重写分类器。

**FACT**：这项补证区分了截短详情、完整诊断的主动保留和最终释放；它没有把完整diagnostics改成有界对象。固定实现会将完整error.message/stack交给调用者；ai-016继续部分状态。**UNKNOWN**：若要求完整诊断具备预算，仍需明确预算、堆栈/错误展示契约及对应上游处置。本次不擅自截掉这些数据，也不以单机采样宣称全局内存界限。

**FACT**：另实际执行9个官方已知失败输入：3个自定义meta-schema vocabulary/format策略、2个跨draft引用、4个可选content断言。逐项保存原schema、data、官方expected、真实actual及errors；没有将反向预期算作规范通过。固定README明确说明2222/2223 core通过，以及不支持vocabulary切换、content断言。schema-001继续部分状态，保留原关闭判据；没有开展文档解析器或增加这些特性。依据：schema-boundaries/result.json、固定commit f9a26365568127461c47a07a37dcb42c140a3ac5的packages/schema/README.md:7、178-186及conformance.test.ts。

**FACT**：对现有真实引擎导出的原HTML新增一次CJK视口核验。专用Chrome CDP截取1400×1000，中文strong和em位于y493，computed weight700/italic，截图已目视看到实际文本；网络记录只有本地file。原1000条目DOM/系统消息/reload证据沿用已验证R4，不机械重做。前两次CLI截图夹具的不充分/失败证据保留，详见FAILURES.md、html-viewport-v3/。这不是Flutter页面或设备验收。

**FACT**：发现现有REPRO示例指向工作区外的F:/codex输出目录。已提供仅替换该路径的可应用补丁，隔离副本check/apply均0，字节验证一致；本目录REPRO使用当前F:/workspace交付路径。未判定旧外部路径是否存在，未读取它或覆盖原交付。该补丁为重跑说明，不是App/引擎产品修复。SDK README继续选leader652字节最小补丁，和原大补丁二选一。依据：PATCHES.json、logs/repro-path-v2-*。

**FACT**：全新系统临时副本逐步check/apply七阶段，每阶段复读manifest13/1.5.0及资产完整hash；七文件匹配，App284文件和引擎6418文件全部匹配R3。主归并器仍为24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391。纯API补证只用W3内置依赖，W1扩展集成证据沿用原R4；不重复整套框架调用。无App/引擎产品修改，复用R3实际零问题analyze与63/63，本次新增Dart检查0，未冒充本轮执行。依据：BASELINE-CHAIN.json、SEVEN-FILES.json、SOURCE-DEPENDENCY-VERIFY.json、FINAL-SOURCE.json、FINAL-ENGINE.json。

**FACT**：当前C3 final-ui归档的七个C1文件再次匹配。C3状态/startup、C2替换资产保持独立组合，原R4文本相容检查不是最终运行通过；本次没有App UID、APK、物理设备或新外部OAuth证据。C3接口和完整绑定见C3-INTERFACE.md、C3-BINDING.json。设备排程仍由C3→C2→C4。

**UNKNOWN**：剩余15行逐条在OPEN-ITEMS.json：C3最终组合/渲染/Android进程；真实ARM32/macOS；外部OAuth完整授权材料；C4编辑器/页面消费；完整诊断预算契约；schema9个已知差异；无可靠基准的schema-007。每项保留具体入口/缺失材料/负责方，没有删除目标或改成不适用。原52行已有实际执行或明确依赖；本续做新增证据仅覆盖上列边界，旧调用新计数为0。

**FACT**：所有新材料单列本续做目录；原R4 Windows清理被拒目录及C1/C1-R2/C3旧拒绝目录未读取/重试/改名。只在本次新临时根工作，未改共享App、桌面.pi或feature-book；未做设备/外部OAuth，不提交git。收尾双仓/input比较及本次清理见END-STATE.json、CLEANUP.json。现有规则足够，复盘不新增永久规则。

**FACT（较新交接）**：收尾TODO的C3条目更新为C3-R4，字节差异见TODO-DRIFT.diff，未认定写入者。较新lead/C3-R3-review/REVIEW.md及actual.stdout已记录真实设备帧反例：abort最后assistant message_end后三卡变零；六案手动mark不能证明页面实际接线。输入完整hash见LATEST-C3-INPUTS.json。

**INFERENCE（沿用leader分工）**：取消意图未进入已有markRunningToolsAborted是当前主要修复方向，修复和实际页面/RPC失败/迟到代际验证归C3-R4；本次未竞争修改其页面、SessionManager或EngineService。该方向仍可能被其他恢复/页面反例推翻。**UNKNOWN**：修后最终主包的三卡图文及停止/恢复链仍须实际验证。C1纯归并器六案不得用于关闭这项接线缺陷。

**FACT（本次清理）**：本续做新建临时根已在归档、哈希和绝对路径核验后删除，退出0，复读不存在。原R4及其他先前拒绝目录未重试；详见CLEANUP.json。
