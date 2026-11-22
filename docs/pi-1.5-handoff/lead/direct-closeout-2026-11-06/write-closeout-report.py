from pathlib import Path
import hashlib
import json
import tarfile

root=Path(__file__).resolve().parent
out=root/'FINAL16'
base='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06'
build=json.loads((root/'BUNDLE-V2/BUILD.json').read_text())
source=root.parents[3]/'docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz'
with tarfile.open(source) as t:
    for name in build['schemaInputs']:
        data=t.extractfile('pi-apk/'+name).read()
        assert hashlib.sha256(data).hexdigest()==build['effectiveInputs'][name],name
original=json.loads((root.parent/'schema-nine-fix/baseline-suite.json').read_text())['failures']
related={0:6,4:0,5:2,6:3,7:4,8:7}
mapping=[{'originalId':i,'originalName':e['name'],'originalExpected':e['expected'],'packageEvidence':'lead/schema-nine-fix/runtime-suite.json watched; preserved schema byte hashes in BUNDLE-V2/BUILD.json','relatedAdaptedCliCase':related.get(i),'externalRegistryRequired':i in (1,2,3),'currentCliCoverage':'NOT_COVERED_EXTERNAL_REGISTRY' if i in (1,2,3) else 'RELATED_ADAPTED_TOOL_CASE_NOT_IDENTICAL_ORIGINAL_INPUT'} for i,e in enumerate(original)]
(out/'SCHEMA-SCOPE.json').write_text(json.dumps({'unchangedSchemaBuildInputs':len(build['schemaInputs']),'originalSchema14ArchiveSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'actualCliCases':11,'originalNineAreNotAllTheseEleven':True,'mapping':mapping,'boundary':'pi-ai packaged validation compile(schema,{formats,coerce:true,unresolvedRefs:reject}) has no external schemas registry; no new product support claimed'},indent=2),encoding='utf8')
items=[
('HOST-FIRST-SAVE','DS1','2个真实首次准备测试超过原120秒，随后2个case受仍在安装的guard影响；30成功/2失败/2错误原结果不变','FINAL16/host-RESULT.json','同真实最终资产逐例新进程复现，测完成/guard/预算；先产品归因再修，或交明确预算决策，不能改expected凑绿'),
('WINDOWS-LINK','DS2','公开reset在Windows真实Link.createSync errno1314；该轮0成功/1错误','FINAL16/reset-RESULT.json','有权限的已有受控宿主或独占Android环境，在真实公开入口验证canary和状态保留，不提权改全局策略'),
('TABLET-COLLECTION','DS6','安装/拉回/页面可见已验；新dump只有5外层节点，未点业务UI，未启动引擎、未modelSend','FINAL16/tablet/manual-state/','保留采集/前台/PNG门，恢复真实导航/composer节点，随后再验证新nonce与空自有会话；不以目测点击或VM业务调用绕过'),
('SCHEMA-REGISTRY','DS4','原九项包级证据与本轮CLI11项不是同一集合；原1/2/3的外部meta注册表实际消费边界未关闭','FINAL16/SCHEMA-SCOPE.json','逐原编号映射、实际消费者接口追踪；可达时真实三项红绿，不可达时交最小接口缺口与范围方案，不宣称全规范支持'),
('LENS-ANDROID-LICENSE','DS2/DS6','最终16的13工具、真实语言服务、fresh/reset与完整分发许可闭包仍缺证据','DS2/REPORT.md','最终同包逐工具/诊断/写入恢复/路径/ABI/许可/资源与实体平板证据'),
('LARGE-CANCEL-LIFECYCLE','DS3/DS6','既有手机185.17秒large失败不被宿主或本轮安装结果覆盖；最终同包终态/取消/恢复未测','DS3/REPORT.md','实际当前session/toolCallId/帧与三卡各图片、取消后状态、旧代帧、进程/status.json与生命周期证据'),
('EXTENSIONS-CONSUMERS','DS4/DS6','六包主功能与配置真实消费仍需最终组合逐包验证','DS-RETURN/DS4.md','真实工具/帧/消费者/页面分层，不以加载/guide或App自己的统计替代扩展主功能'),
('FORMAL-RECOVERY','DS5/DS6','本轮仅独立debug包，无正式覆盖/同签名高版本恢复配对验证','FINAL16/APK.json','经leader接收的最终源码/APK/签名/ABI/版本、恢复对、设备覆盖与数据保全，分SKU记录'),
('PHONE','DS6','用户本轮只提供平板；手机设备层未验证','FINAL16/tablet/CLEANUP.json','重新具备手机条件后按最终同包矩阵实测，不能以平板代手机'),
('DOCUMENT-PHASE-B','DS7/DS8','文档第二期未执行；目标仍为手机/平板文字及图片预览、用户明确发送模型','DS-RETURN/README.md','一期接受后冻结新基线，真实解析样本/许可/预算/缓存/预览与发送证据；不自动把预览内容发送'),
('TEMP-ATTRIBUTION','leader','两个临时展开目录曾缺文件，原因未归属；新恢复树6421项及最终tar已核，不能归因其他agent或App','BUNDLE-V2/ABANDONED-TEMP.json','需要删除/进程级事件证据才能归因；当前候选以耐久原始归档和指定后像装配，不再依赖缺失树'),
]
open_items=[{'id':i,'status':'OPEN','owner':owner,'observation':obs,'source':src,'closeWhen':close} for i,owner,obs,src,close in items]
(out/'OPEN-ITEMS.json').write_text(json.dumps(open_items,indent=2,ensure_ascii=False),encoding='utf8')
gate={'decision':'CANDIDATE_NOT_ACCEPTED_FOR_RELEASE','assetVersion':16,'piVersion':'1.5.0','dispatchHostWork':True,'dispatchDS6CollectionPhaseA':True,'dispatchFinalDevicePhaseB':False,'formalInstall':False,'allCompatibility':False,'deviceLease':'leader released own isolated package/fixtures/ports/server; availability must be checked live','openIds':[e['id'] for e in open_items]}
(out/'GATE.json').write_text(json.dumps(gate,indent=2),encoding='utf8')
report=f'''# leader资产16组合与续做审查

**FACT 事实｜结论**：上次开始的资产修正、实际启动入口重建、组合检查、独立验证包及续做派发已完成。本候选**尚未通过发布验收**：host首次准备超时、Windows公开reset权限限制、设备采集及其余设备/消费者条件继续开放。依据：[门结论]({base}/FINAL16/GATE.json)、[开放项]({base}/FINAL16/OPEN-ITEMS.json)。

## 可复用交付

| FACT：交付 | SHA256 / 说明 |
|---|---|
| [共同源码]({base}/FINAL16/candidate-source.zip) | 7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659；427334154 B；622文件；ZIP和每个成员往返核验 |
| [独立ARM64 debug APK]({base}/FINAL16/pipocket-engine16-lead-debug.apk) | 59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a；192885617 B；com.pipocket.pipoc.lead.debug |
| 源码内pi.tgz | 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505；pi1.5.0/asset16 |
| 源码内npm.tgz | cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866；npm11.19.0与独立六包树 |
| 源码内engine_manifest.json | 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2 |
| [13文件产品累计补丁]({base}/FINAL16/product-code-vs-C3.patch) | dd95f7c73d3ac6a633c0e7a40bd9d73b45237a0215d8d69ad3fdce8eee6cfdce |
| [31文件测试累计补丁]({base}/FINAL16/tests-vs-C3.patch) | 7860ab53f6f6f2755a1d9abf852cf4d431f964eecb7ada36b50c6fd858de2e14 |
| [DS1—DS6完整提示词]({base}/DS-RETURN/README.md) | 每份含具体步骤、验证、模型思考建议和完整共用边界；供用户分别复制派发 |

**FACT 事实**：两份累计文本补丁仅针对原C3源码审阅；已check→apply并核全部后像。共同源码已含全部修正，不能重复叠旧补丁。55项累计变化包含资产/新增测试等，3个机器本地local.properties按隔离构建规则省略，不是删除产品逻辑。依据：[变更清单]({base}/FINAL16/CHANGED_FILES.json)、product-code-PATCH-CHECK.json、tests-PATCH-CHECK.json。

## 修正与资产边界

**FACT 事实**：首保与初始化/迁移不再用无锁退路；实际settings/auth首次建文件和MCP事务取共同锁，auth使用实际30秒stale，settings/MCP10秒。App helper先准备原生库，且不为配置写入强制准备无关lens。实际bundled CLI也已重建，修正不只存在于未使用的dist/core文件。依据：DS1/REPORT.md、HELPER-BOOTSTRAP-green.json、MCP-LOCK-exact-green.json、BUNDLE-V2/BUILD.json及CLI-green.json。

**FACT 事实**：npm CLI原2406成员的字节/类型/权限/链接保持，固定六包只位于npm/pipocket-extensions，最终17286成员；App RPC和CLI两条env传入PIPOCKET_BUNDLED_PACKAGES_ROOT。Android选包遵守精确/范围/已装版本与显式路径保护，独立托管lens优先；27项策略检查只是本地决策检查，尚非Android分支实跑。依据：NPM-V2-REPACK.json、NPM-V2-MEMBERS.json、ASSET16-SOURCE-CHANGES.json、BUNDLE-V2/ROUTE-POLICY.json。

**FACT 事实**：pi资产保留原schema14的全部非指定文件字节与权限，替换4模块及实际bundle精确82文件并加本地来源说明；43个schema构建输入逐项与schema14原资产相同。本地修改包不冒充上游原npm integrity。依据：PI-V2-REPACK.json、PI-V2-FINAL-MEMBERS.json、BUNDLE-V2/BUNDLE-DELIVERY.json、FINAL16/SCHEMA-SCOPE.json。

**FACT 事实**：debug-only /probe-state提供新nonce、实际get_state/tree双读、model/session/leaf与代/停止状态一致性判断；失败写ok=false，不输出消息/凭证。5项真实App方法/受控进程边界测试通过；当前未取得设备新nonce查询证据。依据：DEBUG-STATE-green.json、DEBUG-STATE-ACTUAL-RUNTIME.json及SOURCE内实现。

## 实测结果与限度

| FACT：检查 | 结果 / 原始来源 |
|---|---|
| 最终源码静态检查 | No issues found，exit0；FINAL16/ANALYZE.json、ANALYZE.stdout |
| 原完整逻辑runner | 64/64，exit0，1098.300595秒；FINAL16/LOGIC.json、LOGIC.stdout |
| Flutter runtime | 20文件、163成功、0失败/错误/跳过；FINAL16/runtime-RESULT.json及原始JSONL |
| 实际bundled CLI | 4/4；包管理命令回归、settings首次建文件、MCP持锁/恢复、auth首次建文件；BUNDLE-V2/CLI-green.json |
| 实际CLI schema消费 | 11/11、97帧、2本地faux响应；BUNDLE-V2/SCHEMA-MAIN-CLI.json |
| 完全相同旧helper的MCP交错 | 2/2；helper与原红例同hash，两个实际交错；MCP-LOCK-exact-green.json |
| 最终host | **30成功、2失败、2错误**；9文件，exit1；FINAL16/host-RESULT.json |
| 最终公开reset | **0成功、1错误**；Link.createSync Windows errno1314；FINAL16/reset-RESULT.json |
| debug构建与交付 | 前台构建exit0且Built build；ABI/签名/ZIP/实际资产匹配；FINAL16/BUILD.json、APK.json |
| 平板安装身份 | 新包原不存在；APK构建镜像/交付/设备拉回三处相同；FINAL16/tablet/INSTALL.json |
| 平板业务 | **未验证**；页面有截图，但dump只有5外层节点，门阻止点按；无业务tap、无引擎启动、无modelSend；FINAL16/tablet/及CLEANUP.json |

**FACT 事实｜schema口径更正**：本轮11项actual CLI不是原九项的逐项原样重放。原1/2 format、3 vocabulary依赖外部meta注册表；pi-ai实际入口没有暴露compile的schemas注册表。原九项包级4213套件证据可按43个不变输入继承，但不能据本轮11/11称全部九项在动态消费者已过。此前进度口头将二者合称的说法在此更正。依据：[逐原编号映射]({base}/FINAL16/SCHEMA-SCOPE.json)、schema-nine-fix/REPORT.md“UNKNOWN”及BUNDLE-V2实际11项名单。

**FACT 事实｜host失败**：fresh和first-save各超过原120秒；后续两个case分别得到StateError或仍在安装的RpcException。未增加单例timeout、删除断言或缩小真实资产。**INFERENCE 推断**：超时后异步安装仍继续，可能污染同进程后续case；要以单例新进程耗时和guard时序证明，不能直接称4个新锁缺陷。DS1提示词给出具体复现及关闭条件。

## 失败保留与设备清理

**FACT 事实**：曾误把C3/fixed-npm扩展树当npm CLI，产生无效资产15；实际归档检查发现缺CLI后已作废。旧逻辑61/64和旧构建成功只归无效15，不用于本候选；精确旧源码已在VALIDATION/ASSET15-INVALID归档。最终16才使用修正npm和双通道route。依据：VALIDATION/NPM-INITIAL-COUNTEREXAMPLE.json、NPM-V2-REPACK.json、最终64/64与APK内资产核验。

**FACT 事实**：首构建/同条件重试受用户AndroidStudio .home失效影响；作用域LOCALAPPDATA与现有JDK22/PUB_CACHE/SDK后构建成功，没有改用户全局配置。实际包的App版本信息仍1.4.4/253，不能据引擎1.5.0说正式App已升版。依据：DEBUG-BUILD/retry/isolation日志、FINAL16/BUILD.json和APK-badging.stdout。

**FACT 事实**：设备二进制stdin实验被截断，最终用nonce根adb push+复制及完整回读，65792字节控制样本与5个实际文件均匹配。此前假设冷安装后一定未启动未获证实：App VM日志显示进程早于部分夹具写入；没有据此推导启动预算。依据：tablet/TRANSFER-DIAGNOSIS.json、STAGING-RAW-FAILED.json、STAGING-FINAL-COMMANDS.json、FIXTURE.json及自身PID日志观察。

**FACT 事实**：Flutter语义开关原本true，debug VM持有ensureSemantics handle后采集仍为5节点；未改业务代码/OS无障碍设置。evaluate报无编译服务与实际业务分列。设备采集门未放宽。截图launch.png已实际目视：非白屏、当前显示引擎未运行。截图只证明当时可见，不能替代工具/会话/三卡证据。依据：tablet/DEBUG-SEMANTICS*.json、manual-state采集记录及launch.png。

**FACT 事实**：本轮独立包及其夹具、nonce远端树、18886 reverse、专用VM forward和本地server已精确清除并复读；原正式包和.debug仍在，未改IME或系统无障碍设置。原前台应用已重新拉起。Stop-Process后的消失检查最初以exit1结束，随后只做独立CIM与空闲端口回读确认，没有重复删除或停止。依据：tablet/CLEANUP.json、CLEANUP-COMMANDS.json、CLEANUP-FINAL-READS.json。

**UNKNOWN 未知**：临时展开目录文件消失的归因、旧拒删目录及本轮宿主清理结果，以最终CLEANUP记录为准；禁止归咎其他worker或绕过自动审批。共享App/原封存交付的收尾复核另见FINAL-CHECKS.json。

## 下一步与复盘

按[DS派发索引]({base}/DS-RETURN/README.md)分别交DS1安装/锁、DS2 lens与许可、DS3 large/取消、DS4消费者与schema边界、DS5最终组合恢复、DS6平板采集/设备。DS1—4可做宿主独立工作，DS6阶段A先恢复采集；最终设备阶段B等待DS5新冻结及leader接收。只提供可复制提示词，未自动创建或发送会话。

**FACT 事实**：本轮没有提升134行的原编号/owner/状态，没有真实付费请求、真实OAuth、读取用户auth、正式覆盖安装或提交。文档第二期仍保留本地文字/图片预览及用户明确发送模型、手机/平板均可用的既定目标。

**INFERENCE 推断｜可复用教训**：资产树同名不能替代身份校验；未使用模块修改不能代替实际CLI重建；测试超时可能让后续用例变成级联错误；包级和消费者级schema覆盖必须分别映射。现有AGENTS来源回读、字节核验、失败归因和无证据不通过规则已覆盖，不新增永久规则，也不改长期记忆或受保护功能手册。
'''
(out/'REPORT.md').write_text(report,encoding='utf8')
(root/'README.md').write_text(f'''# 本轮交接入口

**FACT 事实**：有效共同候选为资产16，资产15无效且不可安装；当前未通过发布验收。主报告、哈希和开放条件见[FINAL16报告]({base}/FINAL16/REPORT.md)。

- [DS1—DS6完整续做提示词]({base}/DS-RETURN/README.md)
- [有效源码与APK清单]({base}/FINAL16/APK.json)
- [发布/设备门]({base}/FINAL16/GATE.json)
- [逐项开放条件]({base}/FINAL16/OPEN-ITEMS.json)

**FACT 事实**：较早的PROGRESS记录为过程材料，事实与最终状态以本入口、FINAL16报告及原始证据为准。所有已有worker封存交付仍只读，不把历史局部通过提升成最终兼容。
''',encoding='utf8')
print(json.dumps({'schemaInputBytesRevalidated':len(build['schemaInputs']),'openItems':len(open_items),'report':str(out/'REPORT.md')}))
