from pathlib import Path
import hashlib
import json
import shutil

out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
project=out.parents[3]
base='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06'
sealed='F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16'
raw=out/'replayed-raw'
cases=['statecase','statecase-before','askcase','dialogcase','webcase','webcase-public-iana']
cases += [p.name for p in (work/'root').iterdir() if p.is_dir() and p.name.startswith('loadcase-')]
for label in ['.']+cases:
    source=work/'root'/label/'logs'
    if not source.is_dir():continue
    target=raw/('root' if label=='.' else label)
    assert not target.exists()
    shutil.copytree(source,target)
shutil.copytree(work/'tools/scenarios',out/'scenario-fixtures')
shim=work/'schemaexp/validation-shim.mjs'
shutil.copyfile(shim,out/'validation-shim-EXPERIMENT-ONLY.mjs')
source_files={
 'app/lib/ui/engine_page.dart':work/'src/app/lib/ui/engine_page.dart',
 'app/lib/engine_setup.dart':work/'src/app/lib/engine_setup.dart',
 'app/lib/engine_asset_transaction.dart':work/'src/app/lib/engine_asset_transaction.dart',
 'engine/tool-definition-wrapper.js':work/'root/runtime/pi-apk/dist/core/tools/tool-definition-wrapper.js',
 'engine/validation.js':work/'root/runtime/pi-apk/node_modules/@earendil-works/pi-ai/dist/utils/validation.js',
 'engine/pi-schema-README.md':work/'root/runtime/pi-apk/node_modules/@earendil-works/pi-schema/README.md',
 'engine/model-config.js':work/'root/runtime/pi-apk/dist/core/model-config.js'}
source_evidence=[]
for name,p in source_files.items():
    target=out/'source-evidence'/name
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
    source_evidence.append({'path':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scope':'Unmodified asset16 source, copied read-only for line verification'})
(out/'SOURCE-EVIDENCE.json').write_text(json.dumps(source_evidence,indent=2),encoding='utf-8')
metrics={}
for key,name in [('P2','P2-six-load.json'),('P4','P4-powerline-matrix.json'),('P7','P7-web-access.json'),('P8','P8-ask-todo-dialogs.json'),('P9','P9-config-writers.json'),('P10','P10-schema-registry.json')]:
    data=json.loads((out/'checks'/name).read_text(encoding='utf-8'))
    metrics[key]={'checks':len(data['checks']),'allChecksTrue':all(data['checks'].values()),'pass':data['pass'],'note':'P10 is a successful investigation that deliberately includes a consumer red; not feature success' if key=='P10' else None}
    assert metrics[key]['allChecksTrue'] and data['pass']
receipts={
 'DS4A16-1':('OPEN_DS6','Host evidence only; final same-APK device evidence absent'),
 'DS4A16-2':('OPEN_DS4_R1','Leader selected per-tool schemaDocuments; actual pipeline implementation still required'),
 'DS4A16-3':('DECIDED_KEEP_EXISTING_POLICY','Explicit formats opts into checks as documented; no global format-policy change'),
 'DS4A16-4':('RESOLVED_IN_FROZEN16_SOURCE','engine_page.dart:927 already states no default RPC activity widget'),
 'DS4A16-5':('NO_PREFIX_PARSER_REQUIRED','Directory/status.json source is intentional; actual async lifecycle remains under item7'),
 'DS4A16-6':('OPEN_DS2_DS6','Final Android 13-tool/native/license/device evidence absent'),
 'DS4A16-7':('OPEN_DS3_DS6','Real async/cancel/status.json with parent UI/device evidence absent'),
 'DS4A16-8':('UNKNOWN_ATTRIBUTION','Missing file observation accepted; external deletion attribution not established'),
 'DS4A16-9':('UNKNOWN_SEPARATE_AUTHORIZED_TEST','Real paid providers/OAuth not exercised or requested in this review'),
 'DS4A16-10':('NO_ADDITIONAL_LOCK_FOR_AUDITED_PATHS','Read-only model-config and no known same-global-file second writer; arbitrary extensions/editors excluded')}
original=json.loads((project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/OPEN-ITEMS.json').read_text(encoding='utf-8'))['items']
receipt=[{'originalId':i['id'],'originalOwner':i['owner'],'originalStatus':i['status'],'leaderAssessment':receipts[i['id']][0],'basis':receipts[i['id']][1]} for i in original]
(out/'ITEM-RECEIPT.json').write_text(json.dumps({'originalRowsPreserved':len(receipt),'items':receipt,'coverage134TableChanged':False},indent=2),encoding='utf-8')
gate={'decision':'ACCEPT_HOST_EVIDENCE_WITH_CORRECTED_HANDOFF','schemaFeatureClosed':False,'schemaImplementationWorker':'DS4-R1','productPatchFromThisReview':False,'releaseApproved':False,'deviceApproved':False,'globalCoverageStatusChanged':False,'independentChecks':metrics,'prompts':['DS4-R1.md','DS5-UPDATE.md','DS6-UPDATE.md']}
(out/'GATE.json').write_text(json.dumps(gate,indent=2),encoding='utf-8')
report=f'''# DS4-after-lead16：leader复审

**FACT 事实｜结论**：接收DS4的宿主证据与schema接口调查；**不判六包设备可用，不关闭schema完整消费链，不批准发布**。已直接修正回交文档/证据的4个小问题文件，并补实际打包入口的独立运行证据。复杂schema实现按新提示词交DS4-R1，DS5/DS6分别接收修正。依据：[门结论]({base}/GATE.json)、[原项逐条接收]({base}/ITEM-RECEIPT.json)。

## 输入与改动边界

**FACT 事实**：原DS4清单101成员/2204237 B双读匹配，manifest SHA256=3c9737bae4c118cc0331047ae432d18274c83ecb520ac4fded9c03e1055ebc84；实际目录另含manifest自身。共同源码427334154 B、622成员，SHA256=7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659；ZIP、路径安全及内部pi/npm哈希复核见[INPUT-VERIFICATION.json]({base}/INPUT-VERIFICATION.json)。

**FACT 事实**：仅使用新建自有TEMP和本复审目录；原DS4/原leader16封存输入、共享pipocket产品文件均未修改。没有产品补丁、设备命令、真实模型付费或OAuth；P7复跑保留了无凭证IANA HTTP样本，不宣称零网络。最终完整性与清理另见FINAL-CHECKS.json、CLEANUP.json。

## 关键发现与处置

| 编号 | FACT：回源观察 | 处置与边界 |
|---|---|---|
| R1，接口未贯通 | 实际bundle中，带试验schemas元数据的vocabulary工具仍错拒，工具执行0次；试验shim第三options参数没有Agent调用者，wrapper两个字段投影也丢新增字段 | **未关闭**。选逐工具schemaDocuments路线，DS4-R1实施完整Extension/SDK→Agent→validator链及缓存/类型/真实bundle回归 |
| R2，入口范围 | 原P2/P4/P7/P8的CLI均为dist/cli.js；App与package bin使用dist/bundle/cli.js | **leader已补证**。保持原断言，只改自有路径/输出和真实入口后复跑通过；原范围保留，不串写历史 |
| R3，coverage定位 | SCHEMA-ROW-EVIDENCE-PATCH把0–8写成rowsCoveredHere=9；它们是schema-001一行的9个反例 | **已小修**为单目标schema-001+counterexamples，原expected/owner及134表状态均不改 |
| R4，设备交接 | 旧清单用前台包名contains，并要求从支持目录读manifest/tgz；安装器从APK读资产，不保证保留这些文件 | **已小修**为精确包名、APK读归档/manifest，支持目录读active marker与实际文件；不把marker内部hash当SHA256；不缩减DS2/DS3交DS6的完整矩阵 |
| R5，旧文案判断 | 资产16 engine_page.dart:927已明确“RPC默认不发送活动组件”；:928写明subagents从运行目录读取 | A16-4不需再改产品；不新增无消费者需求的前缀parser。实际异步终态仍归A16-7 |
| R6，格式政策 | pi-schema README:89–103明确显式formats选择检查；pi-ai原本显式传formats | **leader决定保留既有策略**。观察到的差异不直接判新产品缺陷，不为注册表修复全局放宽format |
| R7，计数和归因 | P10实际比较50路径，报告写47；P7实际14检查，DS5文档写13；TEMP记录没有删除进程证据 | **已小修**数字与文件缺失措辞，删除归因仍UNKNOWN；不写“已证实外部清除” |

**FACT 事实**：以上4份更正版在[corrected目录]({base}/corrected)；[文档/证据补丁]({base}/ds4-handoff-corrections.patch)已在自有接收副本check→apply并逐后像核验，**未应用回原封存交付**。哈希与命令见[CORRECTIONS.json]({base}/CORRECTIONS.json)。补丁不属于App产品代码，不能加入App assets。

## 独立复跑

| FACT：范围 | 本轮leader结果 | 原始证据 |
|---|---|---|
| 六包加载/注册P2 | {metrics['P2']['checks']}/{metrics['P2']['checks']}，实际bundle | P2-COMMAND.json、checks/P2-six-load.json、replayed-raw/loadcase-* |
| powerline P4 | {metrics['P4']['checks']}/{metrics['P4']['checks']}，5个绿场景exit0、2个原版红场景exit1；红例引擎加载/queue注册成功且stderr空 | checks/P4-*.json、SOURCE-DETAILS.json及replayed-raw/ |
| web-access P7 | {metrics['P7']['checks']}/{metrics['P7']['checks']}，受控源+无凭证IANA+无凭证失败对照；实际bundle | checks/P7-web-access.json、P7-COMMAND.json、replayed-raw/webcase* |
| ask/todo/协议 P8 | {metrics['P8']['checks']}/{metrics['P8']['checks']}，实际bundle | checks/P8-ask-todo-dialogs.json、P8-COMMAND.json及原帧 |
| MCP交错 P9 | {metrics['P9']['checks']}/{metrics['P9']['checks']}；真实App helper/模块5轮双侧存活，无锁对照丢更新 | checks/P9-config-writers.json、P9-COMMAND.json |
| schema调查P10 | {metrics['P10']['checks']}/{metrics['P10']['checks']}调查预期成立；含已知消费者红，**不是产品功能通过** | checks/P10-schema-registry.json、P10-COMMAND.json |
| 新帧→实际App bridge | 原DS4桥接测试未改，1项通过；输入换为本轮实际bundle新帧 | BRIDGE-RESULT.json、BRIDGE.stdout.jsonl |
| 真实bundle schema红 | 原3的嵌套工具形状仍错拒；执行0、2次本地faux响应 | REGISTRY-MAIN-RED.json、REGISTRY-MAIN.stdout.jsonl、probe-registry-main.py |

**FACT 事实**：原P5组件/analyze、44字段资料本轮做来源/输入复核，未把它们标成leader重新执行；本轮无产品代码变更，没有重复整套App逻辑、构建或设备验收。前述新帧桥接通过仅说明解析，不代表页面像素/对话生命周期或真实供应商通过。

**FACT 事实**：P9的MCP交错复跑成立。models/engine_args结论按现有引擎、固定六包的实际同文件路径限定；另扫到lens独立诊断脚本写自身测试models.json、subagents的独立provider.models.json，并不等于写同一个全局models.json。**INFERENCE 推断**：现有可达路径不支持额外加锁，任意扩展/外部编辑器或未来写者可推翻该边界；不宣称世界上不存在第二写者。依据：WRITER-SOURCE-HITS.json、source-evidence/engine/model-config.js及原P9。

## schema决定与回交

**FACT 事实**：[实施决定]({base}/SCHEMA-DECISION.md)只选择最小路线，接口仍未实现。逐工具schemaDocuments保留在完整包装链并传给compile；显式registry分支先绕过旧parameters-only缓存；无registry工具保持现有formats/coerce/unresolvedRefs和缓存。既不新增全局注册API、App UI或依赖，也不自动远程取meta。

**FACT 事实**：当前pi MCP转换未向validator传外部文档，这是本地实现结论；“整个MCP协议不能承载任何元信息”没有在本轮得到证明。SDK/扩展新接口通过后，也不能自动标动态MCP/outputSchema全通过。原1/2/3与其余原九项expected保留，状态只定位schema-001，不擅自更改134表。

可分别完整复制[派发索引]({base}/DISPATCH.md)中的[DS4-R1]({base}/DS4-R1.md)、[DS5通知]({base}/DS5-UPDATE.md)、[DS6通知]({base}/DS6-UPDATE.md)。每份含模型思考建议、具体步骤/判据及完整COMMON；本轮未发送消息或创建会话。DS1/2/3原开放项不由本次接收关闭。

## 收尾与教训

**UNKNOWN 未知**：schema实际新接口与最终新bundle、设备、lens真实13工具/许可闭包、subagent终态、正式同签名恢复与真实外部授权仍缺对应证据。TEMP文件消失归因缺进程/删除事件，本轮不开展无证据归责。

**INFERENCE 推断｜复盘**：需要在计数前区分coverage行与反例子项，校验入口身份，以及把观察到的format行为与既有显式策略分开。现有AGENTS的来源回读、路径/身份门、无证据不通过与最小改动已覆盖，不新增永久规则，不改长期记忆或受保护手册。
'''
(out/'REVIEW.md').write_text(report,encoding='utf-8')
(out/'README.md').write_text(f'''# DS4-after-lead16复审入口

**FACT 事实**：接收宿主证据并修正文档交接；schema消费链仍开放，无发布/设备批准。

- [审查结论与复跑证据]({base}/REVIEW.md)
- [完整可复制派发提示词]({base}/DISPATCH.md)
- [4份更正版与后像哈希]({base}/CORRECTIONS.json)
- [schema实施决定，尚未实现]({base}/SCHEMA-DECISION.md)
- [原10项逐条接收，134表未改]({base}/ITEM-RECEIPT.json)

**FACT 事实**：原交付{sealed}/保持只读；本目录修正补丁只供接收副本合并，不能覆盖封存或装入App。
''',encoding='utf-8')
print(json.dumps({'hostEvidenceAccepted':True,'schemaFeatureClosed':False,'correctedFiles':4,'completePrompts':3,'metrics':metrics}))
