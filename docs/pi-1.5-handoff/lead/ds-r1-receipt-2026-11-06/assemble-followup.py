import hashlib
import json
from pathlib import Path

out = Path(__file__).parent
prior = out.parent/'ds-dispatch-final-2026-11-06'
dest = 'D:/PiAndroidDispatch/pi-1.5-r1-review-20261106'
entry = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
tasks = {
1: '''输出新DS1-after-lead16-R2唯一目录，原R1只读。原数字/归因更正和Future污染实验已局部接收，不重复整套调查。
1. 先核本包INPUT-VERIFY.json并读REVIEW.md。R1隔离入口未接收；可从本包DS1-exit-gate.patch/Run-IsolatedHostCase-exit-fix.ps1小修候选继续，不能把它当完整修复。其Parser与空筛选启动前拒绝已验证，子进程失败/硬超时/真实后代范围仍须你实测。
2. 明确只运行一个完整名称用例，拒绝空值、未命中和多匹配。输出summary后按测试/框架/缺终态/超时/清理失败返回非零，验证成功、失败、缺done、错名称和硬超时的真实进程出口，不允许仅JSON写false而总exit0。
3. 以本入口实际创建的进程身份和后代关系限制操作，核启动身份防PID复用；不要以系统所有dart/flutter_tester差集判归属，不杀无关进程。taskkill等命令与等待结果必须检查。补一次真正HardTimeoutHit=true的入口用例，证明根进程及自己的所有名称后代终止、之后无写入，且无关哨兵进程存活；测试中的受控进程不是产品性能证据。
4. 一个安装触发用例一个进程；任何timeout必须完成自身收尾才开始后项。保留120秒原失败，不用240秒当性能通过。用真实资产的目标病例验证正常运行与受害者新进程，整套/单例结果分列；不用只跑两个受害者称原9文件整套全绿。
5. R1 SEAL-FINAL绑定旧aggregate不能当现清单凭证；重封输出并让核验记录绑定最终真实清单。首次清理原因缺原始stderr/审批回执就写UNKNOWN，不补造占用或审批结果、不重试旧删除。空间差额原因无分配测量只能推断。
6. 交窄测试工具补丁、后像、原断言、真实命令/进程原始证据和DS5隔离入口；无产品改动就明说。共享App、设备和旧封存不写，不另建不必要抽象或依赖。''',
2: '''输出新DS2-after-lead16-R2唯一目录。新输入为DS2-after-lead16-R1；其82列明成员已核，真实RPC与局部诊断证据接收，但13调用不是13成功。
1. 读本包REVIEW.md、DS2-SUMMARY-CORRECTION.json和MATRIX-SUMMARY-corrected.json。原工具结果中5个只有错误，8个至少成功；call6/16/18两条诊断均属原响应blocking，6133不是该响应advisory；导航是documentSymbol fallback，不能报告原definition成功。先改新报告与派生汇总，原raw不改。
2. 真实固定APK/引擎/包版本下定位CLI发现层：bin可直接执行而lens找不到的差异，回源搜索实际发现逻辑、PATH/env/绝对路径及Android权限；只修实际缺口，禁止把错误结果改成预期失败以凑绿。产品侧改动经EngineService/既有安装链，不另起旁路引擎或添加未授权依赖。补AST搜索/outline/replace预览与真实修改/回读/恢复同判据红→绿。
3. 在真实项目workspace进入会话，验证WorkspaceManager→EngineService.cwdOverride→SessionManager链及项目样本，恢复symbol_search/project_report的实际索引与graph终态，不在home空跑。验证真实LSP定义/诊断来源；fallback可以按范围记录，不能替代必须的能力。
4. 定位mid-run激活后agent loop未恢复及phase5缺settled/restored/fixture_final；不能靠session_start预激活证明运行中惰性激活。补完整结束与文件恢复哈希，包括中止/异常后的finally恢复；每工具正向、必要错误对照、阶段和最终终态分别核。
5. 默认堆约606MB OOM是保留红例；1536MB堆+4GB模拟器只作定位条件，不能宣称手机/平板默认稳定。按真实资源证据提出最小App局部env/安装策略；不设全局NODE_OPTIONS、不无条件将大堆用于所有设备。交DS5/DS6冷启动、六包和资源回归边界。
6. 补归档最终matrix-faux.ts及相对原件的精确diff，证明阶段/断言未被降低。若自有旧任务根因删除失败仍在且身份可证，仅允许只读取回缺失文件到新交付，禁止执行/复用/清理旧根或绕过拒绝；取不回就记UNKNOWN并从固定输入重建，不能拿hash代替源码。
7. lens范围的13个per-grammar notice和上游per-grammar版本等缺口仍归DS2；按实际18分发路径逐项核映射。APK非lens总闭包归DS5。修正文档owner及清单排除口径（自身+POST-SEAL-VERIFY），不改原封存。
8. 专用模拟器你可独占，实体设备只归DS6。补完整工具矩阵/激活/恢复/资源及许可证据后交窄增量；若改运行字节列清bundle重建输入，最终assetVersion由DS5分配>16。''',
3: '''输出新DS3-after-lead16-R2唯一目录，保留R1b。当前C/D/E仍不能交DS6作验收门；468成员已核不等于判据通过。
1. 从37ae+R1b双补丁重建51个精确后像，每步check/apply/hash；先运行本包repro-ds3-r1b.py同判据反例，再修。旧原running/binding、重复卡的判据已会拒绝，不把它们误报为仍假通过；修测试让它们到达目标门，不以缺记录/AttributeError/任意异常算绿。
2. leader不接受把图片/label未知标check=true再整体PASS。旧空arguments/no toolResult的早截断仅能记狭窄运输观察，原工具已启动/图片保留/取消后恢复项保持OPEN。精确定义截断发生阶段，分别采集已开始工具后的中断、图片原值/终态与后续轮；不改变原expected、不用新协议契约偷换场景。有必要字段不可判定就输出OPEN/BLOCKED及非通过exit，不能被总PASS吞掉。错非空arguments必须拒绝。
3. 修cases._next_round：阶段已经发送但phaseIndex尚未推进时中断恢复，应复用该逻辑阶段既有记录，不分配r03重新发送。加入恰在“sent持久化后、阶段提交前”跨进程断点，恢复后总发送仍恰一次；保留同轮防重放、nonce/APK/会话绑定，不清状态绕过。
4. D/E _terminal超时不得返回末快照供_accept通过；D11/E7和截图恢复也需连续稳定观测，超时/单次偶合不得PASS。补terminalTimeouts存在却PASS的真实入口反例并按相同目标原因转拒绝。
5. 停止要针对已知旧PID+startTime/argv/归属原身份证明不再存活；不能在ps过滤掉非App子进程后就宣布停止。保留完整ps/原PID查询，旧PID reparent成PID1子进程仍活必须拒绝。恢复及E7同PID但startTime/argv改变也必须重核整身份，不能只比PID。操作只限自己进程，不碰其他App。
6. C4 stable.cardHashes与_reobserve读取层级统一；截图审批前后/暂停恢复对同一轮卡片数量、内容、图片和身份重新核。补截图后换另一组三卡的反例，同一sha不能批准不同状态；缺图应在该断流目标门拒绝，不靠后续成功轮缺图失败冒充目标门测试。
7. 重做9项红→绿记录并核确切拒绝原因；运行37原负例+真实CLI跨进程正向/暂停续跑/所有新增负例，SIMULATED明确标记。人工审批协议模拟不声称真的人工目视。再验证元数据真实Node链和不留正文/凭据。
8. 交baseline窄补丁与新增文件分开、可复跑源、完整raw、后像/输入/hash及更新DS6手册。E已完成轮重启隔离不能关闭设备旧代晚帧；512K语义开销、subagent status.json及设备实测继续OPEN。''',
4: '''输出新DS4-after-lead16-R2唯一目录。run2运行模块/源码链与82成员bundle按已核范围条件接收供DS5做隔离接入，不重做无关六包调查；尚不能称SDK完整或九项消费者全过。
1. 固定run2两产品补丁、bundle及43+4输入；先读本包REVIEW.md与前序严格typecheck样例真实位置。源码16没有d.ts是既存精简结构，不能报旧d.ts回归，也不要为APK无需求地加整套类型；若要声明可分发typed SDK支持，补实际声明产物和严格消费证据，不能推给DS5作已完成。
2. 补实际SDK入口createAgentSession的customTools和AgentTool override调用，从新真实bundle入口到校验器与执行结果，而不是只registerTool或手工调用validate。有效恰执行一次、无效零次，registry字段贯通且provider不泄漏，原参数/registry不被改。
3. 修probe_modules registry-update测试的coercion碰撞：旧string与新number要可区分，更新后text必须拒绝且7输出必须是number，交错/替换/原对象不变都有原始记录。对旧缓存实现建立会失败的红例。真实bundle若宣称共享parameters/更新，要在一个真实SDK对象图保持对象身份；JSON展开的四份对象不能证明共享。做不到则精确保留模块层范围。
4. 原1/2注册表机制不能用结果相同的format拒绝代替。保留原九反例expected、对象包装原子值，逐项标明真实消费者实际机制/包级继承/未知，补必要实际SDK文档可达对照；不全局关闭formats或引入远程取schema接口，不改134表编号/owner/status。
5. 修REPORT范围及FINAL-CHECKS tscPass：ai严格样例通过、coding-agent差异96→91且新增0/移除5只能称delta检查通过。87 TS2307及其余4项准确分层，完整tsc没过就不能总称通过。六文件在前序耐久目录已有hash匹配，补复制或完整绝对引用及输入哈希使单独复跑可达。
6. 归档官方构建入口及必需companion，先预检全部输入存在再启动有rmSync的构建，避免删完才发现缺文件；只对本轮D任务副本。不得凭计数猜内容：按实际82成员/旧5新5与43+4哈希核，若新增量改变成员据实记录，不能残留旧chunks。
7. 交补证与必要源码/运行模块/类型窄增量和真实SDK帧，DS5统一新assetVersion。无新增运行字节时不重复重打APK；类型/机制未完就保留精确UNKNOWN，不自批SDK或发布通过。''',
5: '''输出自己的DS5新唯一交付，原目录不改。本轮接收索引为本包REVIEW.md、INPUT-VERIFY.json和各DS1–DS4续做任务。
1. DS4 run2运行增量可条件接入测试：先确认目标仍等于固定16，再核source patch 4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c、runtime patch 631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc、82成员bundle ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87。不要覆盖并发运行修改；有重叠就三方归并并重建真实bundle。SDK/类型/九项边界仍按DS4-R2，不能因runtime接入提升完整状态。
2. DS1入口尚未接收：退出/selector小修仅候选，等DS1-R2自己进程树及真正硬超时证据；原整套与逐例分列，保留120门失败，240不能当性能通过。
3. DS2-R1真实RPC/LSP局部可接，5工具只有错误/激活及恢复未完成，继续等DS2-R2必要实现证据。1536MB堆+4GB模拟器不批准为所有设备默认配置，最终资源策略须真实证据。
4. DS3-R1b脚本禁作设备通过门，等DS3-R2修复并leader接收。DS6阶段A采集可先行，B等最终包和合格脚本；你等待的是必要实现与宿主接收，不等待设备先全部关闭。
5. pi/npm运行字节改变统一高于16的新assetVersion，保留43 schema/4既有本地模块、npm双闭包和六包身份。最终同字节跑原完整App/host/runtime/恢复门；sdk/动态MCP等未闭项逐一列，不合并计数或改N/A。
6. 保留完整构建前台、D盘独立镜像、残留APK拒绝、签名/ABI/包内资产/source校验，实际可审候选/恢复高code/asset配对及失败交换/会话配置保护。当前接收不授权正式覆盖安装。APK非lens许可总闭包归你，lens notice归DS2。
7. 交DS6唯一冻结身份/脚本/样本与验收矩阵，原始失败留存；不使用旧asset16设备结果给新字节补证。''',
6: '''输出自己的DS6唯一新交付。用户本轮没有提供手机可用条件，先实时核平板；只有你可操作实体设备。
1. 阶段A按原安全门只做采集可达性/本地probe身份；不得为推进绕过5节点、截图目视、精确前台和新dump门，不改正式数据。
2. 新DS3-R1b C/D/E暂不作通过工具：断流UNKNOWN转PASS、同阶段恢复重发、超时接受、旧PID及截图后换卡仍有漏洞。等待DS3-R2及leader接收；原工具已启动/图片保留/取消恢复仍OPEN，不用旧早截断无图场景代替。
3. DS2-R1已在专用模拟器产生真实RPC/LSP证据，实体设备不能借此通过。待DS2-R2与DS5最终字节，用真实项目workspace、正确CLI发现、全部13工具/激活、LSP确认、恢复终态和资源实测；不要把预激活或大堆诊断条件当默认稳定。诊断severity以raw为准，导航fallback单列。
4. DS4新schema bundle条件接入后资产必须>16，阶段B整体切换DS5清单的source/APK/assets/签名/ABI/脚本/期望值，重验base.apk三处hash；旧16证据不串用。
5. 手机缺证据保持UNKNOWN，独立debug结果不代表正式覆盖恢复，外部授权/付费不自动做。仍需原完整矩阵、512000三卡图片、取消两入口、会话/工具终态、生命周期与原PID/启动身份、subagent status.json、内存和首保存真实页面。正式覆盖等leader接收实际恢复配对和范围。
6. 新测试包只核精确包名与归属，不要求所有pipocket包为空，不为造空态卸载其他包。每阶段自己配置/转发/夹具同轮清理复读，旧拒删目录不重试；发现脚本判据冲突先保留OPEN并回报，不放宽门。'''
}
sources = []
for worker in range(1,7):
    path = prior/f'DS{worker}.md'
    body = path.read_text(encoding='utf-8')
    body = body.replace('D:/PiAndroidDispatch/pi-1.5-final-20261106',dest).replace('D:\\PiAndroidDispatch\\pi-1.5-final-20261106',dest.replace('/','\\'))
    header = f'''# DS{worker} 本轮审查后完整续做提示词（R1接收，2026-11-06）

本节为最新工作范围，覆盖下文已完成部分和原阶段判断；下文完整约束继续有效，原封存只读。建议DeepSeek V4.1 Flash 1017，开启思考，有档位时最高可用，实际不可见写UNKNOWN；DS6须能实际查看图片。不另派worker、不自批交付。

每条实际命令经 `{dest}/Run-DS{worker}.cmd`（内部调用AGENTS §5.8的Use-ProjectTemp.cmd），TEMP/TMP/TMPDIR固定D:/PiAndroidTemp/temp，工作树在D:/PiAndroidTemp/workspaces/DS{worker}-<本轮唯一nonce>。先运行本包Verify-Environment.py；复杂命令写D盘自有脚本，不穿过cmd拼管道。F盘输入及证据只读，最终新交付仍在各worker的F盘handoff唯一目录。

当前审核：F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md；输入及小修在本包对应文件。下文旧报告只作历史，不能绕过本节的新关闭条件。

## 本轮具体工作与每步验收

{tasks[worker]}

## 继承的完整任务、D盘入口与共用规范

'''
    (out/f'DS{worker}.md').write_text(header+body,encoding='utf-8')
    (out/f'Run-DS{worker}.cmd').write_bytes((prior/f'Run-DS{worker}.cmd').read_bytes())
    sources.append({'worker':worker,'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(out/'Verify-Environment.py').write_bytes((prior/'Verify-Environment.py').read_bytes())
for name in ['tests-host-fresh-budget.patch','tests-host-first-save-budget.patch','TEST-PATCH-VERIFY.json']:
    (out/name).write_bytes((prior/name).read_bytes())
(out/'PROMPT-SOURCES.json').write_text(json.dumps(sources,indent=2)+'\n',encoding='utf-8')
print('Six complete review follow-ups created; originals unchanged.')
