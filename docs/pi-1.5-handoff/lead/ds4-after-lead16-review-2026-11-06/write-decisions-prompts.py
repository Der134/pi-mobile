from pathlib import Path
import json

out=Path(__file__).resolve().parent
project=out.parents[3]
base='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06'
frozen='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06'
common=(project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS-RETURN/COMMON.md').read_text(encoding='utf-8')
decision=f'''# schema消费接口：leader实施决定

**FACT 事实｜状态**：选择下面的最小实施路线交DS4；当前**尚未实现或验收该接口**，不是宣称schema九项消费者已经修好。依据：DS4的P10、leader的[实际bundled CLI红例]({base}/REGISTRY-MAIN-RED.json)、tool-definition-wrapper.js的两个字段投影，见SOURCE-DETAILS.json。

1. 给实际工具定义/执行工具增加可选的本地元数据字段`schemaDocuments`；值沿用现有compile选项`schemas`的URI→schema文档映射类型。它是本地校验元数据，不加入模型参数schema，不加入模型/provider请求，不新增App配置/UI/网络取schema。
2. 将该字段从Extension/SDK定义保留到AgentTool，兼顾ToolDefinition→AgentTool及反向重建。当前wrapper两个函数都只逐字段拷贝，不会保留任意新增字段；只改validateToolArguments不够。
3. validateToolArguments从这个工具读取schemaDocuments，并仅在显式提供时向compile传schemas。无该字段的工具完全保持现有formats/coerce/unresolvedRefs与WeakMap缓存行为。
4. 首版显式registry分支绕过现有仅按parameters对象缓存的WeakMap；不新增复杂多级缓存。用同一个parameters对象/两个不同registry、不同工具与registry变更验证无缓存串用。性能单列，后续无证据不另加缓存抽象。
5. 不新增模块级全局registerSchemaDocuments API。测试shim的第三参数只是实验，不能把它当成已打通的Agent调用接口。
6. 保持pi-ai显式传formats的既有策略。pi-schema README:89–103明示传formats选择检查，DS4观察到的默认差异不直接判为新产品缺陷；本次不全局放宽格式校验。原九项expected仍不变，新接口还须验证原1/2/3通过实际消费路径。
7. 动态MCP以目前pi的inputSchema→parameters转换为边界，不能从零匹配断言整个MCP协议不能承载任何元信息。本次不私造MCP字段、不自动远程下载meta；缺文档输入时按现有明确拒绝/支持范围报告。MCP/outputSchema的其他支持不随扩展接口自动升级。
8. 由DS4交源码/运行时窄增量和真正新bundle实验；DS5统一合并、更新来源说明、给改字节的引擎分配高于16的资产版本。旧16结果不串给新资产，最终App/设备门仍由DS5/DS6完成。

**INFERENCE 推断｜选择依据**：现有compile已接受本地文档映射；逐工具元数据可限定影响面，绕过显式registry缓存能直接避免错误共享。若源码中另有漏失投影、API类型不兼容或实际bundle仍不达，须修正这条实现链并保留红例，不能把范围改小凑通过。

**FACT 事实｜不关闭项**：当前九项包级与11项旧CLI范围继续分列；设备、真实外部授权、完整规范和动态MCP外部注册表没有因此通过。134行只定位既有schema-001，0–8是它的反例编号。
'''
(out/'SCHEMA-DECISION.md').write_text(decision,encoding='utf-8')
prompts={
'DS4-R1':f'''# 给DS4：schemaDocuments完整消费链修复

**INFERENCE 推断｜执行建议**：用户指定DeepSeek V4.1 Flash 1017，思考开启；有档位时选最高可用。实际档位/模型不可见则UNKNOWN，不伪称已验证。

输出到F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/；若已有交付用唯一新子目录，不覆盖。只做本轮schema消费者增量，不重复整套已接收六包调查，不操作设备。

## 先读与边界

先读{base}/REVIEW.md、SCHEMA-DECISION.md、REGISTRY-MAIN-RED.json、SOURCE-DETAILS.json、CORRECTIONS.json，以及原DS4 P10脚本/fixture。唯一产品基线仍是{frozen}/FINAL16/candidate-source.zip，完整SHA256=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659。本轮leader没有产品补丁；corrected/是文档/证据交接修正，不能装进App。

**FACT 事实**：原六包/对话框及powerline在App实际dist/bundle/cli.js复跑通过，详见复审。原P10是未打包pi-ai导出加试验shim；只把第三options参数加到函数，并不会让Agent传registry。leader又用真实bundled CLI、扩展工具自带schemas字段复现vocabulary工具错误、执行0次；当前wrapper还丢弃新增元数据。不要把该调查pass=true当功能通过。

## 实施与每步判据

1. 新建自有TEMP，核完整基线/内部资产/双仓状态；从官方固定提交源码和16的实际运行模块回源。若需要源码，官方档案F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz，SHA256=1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3、commit=f9a26365568127461c47a07a37dcb42c140a3ac5。判据：SDK/Agent/包装层/validator/工具定义都能追到同一16运行时；不全量重建后覆盖四个已有本地模块或schema修正。
2. 先以当前未修代码执行实际bundle红例；使用本复审probe-registry-main.py的原schema/data/expected，改为拟议字段schemaDocuments后保留红证据。工具参数必须保持对象包装与原子数据不变，faux只提供固定工具调用。判据：旧入口缺registry时原3仍错拒；原1/2机制未证明可达，不用结果碰撞代替。
3. 按SCHEMA-DECISION.md增加可选schemaDocuments，使用既有schema映射类型，不加运行依赖。完整追踪Extension/SDK→包装→AgentTool→prepareArguments/validateToolArguments→compile及反向工具重建；补全声明类型。判据：实际工具对象在校验前有同一文档映射；两个显式投影和其他实际漏点均有测试，类型示例能严格编译。
4. 显式文档分支compile传schemas，并绕过旧parameters-only缓存；没有文档时原选项和缓存不改。判据：同parameters/不同registry的两工具连续、交错与更新时不串校验；参数、schema、registry原值不被修改；不做全局可变注册表或新缓存框架。
5. 真实通过原1/2/3的文档可达用例和原九项映射：包含有效/无效对照、默认format继续拒绝既有非法值、数字coercion42、unresolvedRefs拒绝、无schemaDocuments旧工具回归。判据：带registry预期工具实际恰执行一次，无效工具零执行，明确保留原expected；检查provider请求只含原tool schema/参数，无schemaDocuments泄漏。
6. 用现有官方bundle规则重建隔离新运行入口，再从dist/bundle/cli.js跑扩展与SDK实际调用，不能只测unbundled或手工调用shim。可参考{frozen}/BUNDLE-V2/官方脚本/BUILD与43个schema输入；复制到自己目录后改输出路径，禁止重写封存文件。判据：新bundle输入含改后的validator/包装，原schema修正及settings/auth/MCP/route后像保留；未修红→修后绿绑定真实文件与原始帧。
7. 定向复跑受影响六包/ask/todo/powerline、原11 schema CLI及SDK类型/注册回归，资源允许时使用现有完整schema套件。不得用只跑旧App资产16的logic/analyze充当新JS运行时通过；整App最终检查由DS5将新资产装入App后执行。
8. 交产品源码与编译运行模块分开的窄patch、完整后像/输入哈希、实际bundle构建和帧、类型检查、缓存隔离、provider不泄漏及旧行为回归证据，附DS5接入清单。资产版本由DS5统一给高于16的新值，勿擅自用16替换字节；不构建正式APK、不装机。MCP缺标准文档输入的边界保留，不顺手加远程取schema/UI/新协议。

关闭条件：schemaDocuments在实际Extension/SDK完整链和实际bundle可达，原1/2/3及全部相关原expected通过，缓存/旧行为/参数隔离成立；无设备结论、无产品全集兼容声明。环境阻塞保留具体错误，继续独立步骤；不要只核哈希后再交一轮未动实现的报告。

## 共用规范补充

原COMMON中的“产品变更后完整App门”在此须绑定真正新字节：你负责新引擎实际运行与类型/回归证据，DS5重打进入App后才跑对应完整App门。旧资产16的App套件只能作为旧基线，不能冒充本增量。以下共用规范其余边界照用。

''',
'DS5-UPDATE':f'''# 给DS5：接收DS4宿主证据与交接修正

**INFERENCE 推断｜执行建议**：DeepSeek V4.1 Flash 1017，思考开启，有档位时最高可用；实际记录为准。

本通知不替代你的最终组合/恢复任务，不授权正式安装。先核{base}/SHA256.json，再读REVIEW.md、CORRECTIONS.json和SCHEMA-DECISION.md。输出到自己的DS5新交付，不改原DS4/leader封存目录。

1. 原DS4清单101项已复核；leader补上了实际dist/bundle/cli.js的P2/P4/P7/P8及App桥接结果。接收为当前16的宿主证据，不作Android/设备/新资产通过。原DS4用dist/cli.js的范围须继续区分。
2. 本轮没有App/引擎产品补丁。ds4-handoff-corrections.patch仅改4个交接/证据文件，已check/apply后像核验；可以在自己的接收副本每步先check再apply，或直接引用corrected/。不得把checks、试验shim或这些文档装进App资产。
3. 使用corrected/DS5-NARROW-INCREMENT.md：P7为14检查，schema包比较50路径；不要继承旧47/13数字、web文案缺陷或TEMP被外部删除的未证归因。
4. 使用corrected/checks/SCHEMA-ROW-EVIDENCE-PATCH.json。它只针对既有schema-001一行，0–8是9个反例子项，不是134行表的前9行；原编号/owner/expected/status不动，不直接提升覆盖状态。
5. schemaDocuments路线已由leader选定，实施归DS4-R1。先等新窄补丁和实际bundle证据，不自行把P10第三参数shim当产品接口，也不全局关闭formats。合入时保留已有四模块/43schema构建输入，最终实际字节改变则资产版本高于16，旧16设备结果不串用。
6. 收到并经leader接收后再按原DS5职责逐步合并、重建bundle、完整App门、构建/签名/ABI/源码与包内资产核验、恢复配对，并向DS6给唯一最终哈希。当前所有正式发布/恢复门不因DS4宿主通过而解除。
7. 设备前置文档改用本复审corrected/DS6-DEVICE-STEPS.md：APK内读归档与manifest，支持目录读active marker及实际文件，精确前台包名。不得要求支持目录虚构出归档。

交付判据：索引回源完整，交接修正无误，尚无产品增量时明确不构建重复APK；真正新增量按最终字节完成原定验收。无需向DS1因models/engine_args再造锁，本轮只是限定审查范围，不证明任意未来写者不存在。

''',
'DS6-UPDATE':f'''# 给DS6：DS4设备清单更正与范围

**INFERENCE 推断｜执行建议**：DeepSeek V4.1 Flash 1017，思考开启、有档位时最高可用。截图必须实际看图；当前模型不能看图就将原图与hash交leader目视后再继续，不能用OCR冒充。

你仍是唯一设备操作者。当前仅有平板条件，实时查设备和归属，不触手机；本通知不解除原阶段B等待DS5最终冻结的门。先读{base}/REVIEW.md、CORRECTIONS.json及corrected/DS6-DEVICE-STEPS.md。可先做原阶段A采集修复，不把旧16试验当新最终包。

1. 在自己的设备任务中替换原DS4设备清单为更正版，不改原封存输入。核完整源码/APK/asset期望值：当前16仍是{frozen}/FINAL16/APK.json；DS5换包后全部改用新冻结期望，不硬套旧16。
2. 用户允许明确拉起所需目标App，然后精确解析前台组件包名与期望相等，不用contains。每次业务点击前新dump，尺寸只信截图；采集仍只有5节点时保持阻断，禁止目测坐标/伪造dump/VM业务调用绕过。
3. pm path拉回目标新debug的base.apk，核同包哈希/ZIP/ABI；从APK的assets/flutter_assets/assets/engine/读取manifest/pi.tgz/npm.tgz做SHA256。支持目录不保证保留这些文件，禁止为了满足旧清单写进去。另读.engine-assets-active.json及真实unpacked文件；marker内部hash按源码算法，不当SHA256。
4. 先核debug包归属与新测试owner；不覆盖不明debug或正式包。自己新包安装后先force-stop再布置夹具，明确启动；用新nonce/probe-state证明实际假模型/当前空自有会话和leaf后才发faux业务消息。只本地受控provider，无真实key/OAuth/计费。
5. leader已补六包/P4/P7/P8的bundled CLI宿主证据及App桥接，不代表设备像素/生命周期/资源。逐项按最终包执行：powerline独立widget/queue/stash/偏好、ask/todo真调用和协议分层、websearch边界与受控来源、C4配置落盘后重开消费。
6. DS4清单里的lens/subagent交叉检查不能替代DS2的13真实工具/LSP/诊断/defer/suppress/重置保留，以及DS3的large/取消/前后台/父子终态矩阵。方案由DS2/DS3交，实体设备执行仍由你做，状态/帧/会话/页面需同包对应。
7. schemaDocuments是DS4下一轮实现任务。最终资产若变化，重新核包并按DS5实际新工具夹具验证；不能拿当前元数据被忽略的红例当新接口通过，也不能用纯包4213或旧CLI11代表动态MCP全部支持。
8. 所有测试写入仅限自己身份已核的独立包和nonce目录。每个阶段记录原始dump/截图/目视/进程/帧/真实文件；同轮精确清理并复读包/配置/转发，IME若改需还原。既有正式恢复门不解除，其他App和旧拒删TEMP不碰。

交付：逐用例同包证据、明确新旧SKU和阶段A/B、完整hash、成功/失败/UNKNOWN条件；没有图像能力或采集不可达时停对应动作，继续离线证据整理，不降低门或声称设备通过。

'''}
for name,text in prompts.items():(out/(name+'.md')).write_text(text+'\n'+common,encoding='utf-8')
index=f'''# DS4复审后的派发入口

**FACT 事实**：本轮接收宿主证据及调查结果，schema完整消费链仍需实现；没有产品补丁、设备操作或发布批准。原DS4封存输入不改，leader修正的4份交接见CORRECTIONS.json及corrected/。

- [DS4-R1：实施schemaDocuments完整链]({base}/DS4-R1.md)：复杂实现，开启思考、最高可用档；不再重复整套六包报告。
- [DS5：接收证据与窄增量约束]({base}/DS5-UPDATE.md)：开启思考、最高可用档；等待DS4新产品补丁，经leader接收后才合入。
- [DS6：更正设备清单]({base}/DS6-UPDATE.md)：开启思考、最高可用档，需实际图像观察；阶段A可按原约定先行，B等DS5最终包。

**FACT 事实**：每份已附完整COMMON，可单独复制；本轮未自动发送消息/创建会话。DS1/DS2/DS3没有新增派发，本次接收也不替它们关闭原开放项。共同固定源码仍为16；实际新引擎资产由DS5统一升版本。

**UNKNOWN 未知**：设备、完整动态MCP外部注册表、真实授权/计费供应商及正式恢复尚缺各自证据；不从本轮宿主通过外推。
'''
(out/'DISPATCH.md').write_text(index,encoding='utf-8')
print(json.dumps({'decision':'Per-tool schemaDocuments; no global API or format-policy change','completePrompts':len(prompts)}))
