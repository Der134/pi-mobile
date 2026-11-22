"""Produce complete dispatch documents without rewriting prior sealed deliveries."""
from pathlib import Path
import json
import hashlib

out = Path(__file__).parent
lead = out.parent
v1 = lead / 'ds1-ds3-review-2026-11-06'
original = lead / 'direct-closeout-2026-11-06/DS-RETURN'
ds4 = lead / 'ds4-after-lead16-review-2026-11-06'
records = []
def make(name, sources, addition):
    blocks = []
    for label, path in sources:
        data = path.read_bytes()
        records.append({'output': name, 'source': str(path), 'sha256': hashlib.sha256(data).hexdigest()})
        blocks.append('## ' + label + '\n\n' + data.decode('utf-8-sig'))
    (out / name).write_text(addition.strip() + '\n\n' + '\n\n'.join(blocks), encoding='utf-8')

make('DS1-TASK.md', [('完整补证任务与共用规范', v1 / 'DS1-TASK.md')], r'''
# DS1 最新任务：更正证据并验证宿主测试的超时隔离

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，有档位时高；实际不可见记 UNKNOWN。

先读本目录 REVIEW.md。本节补足下文任务；原件只读，新输出使用 DS1-after-lead16-R1 的唯一新目录。证据更正本身无需再解整份源码；需要真实新实验时才在自有系统 TEMP 重建固定输入。

1. 不采用关闭 staged flush 的产品 RFC。240 秒只是候选宿主测试等待预算；不能把加大门限称作修复超时污染，更不能作为产品性能通过。
2. 用实际测试框架与最小可复现入口验证：单用例 timeout 后底层异步操作仍未结束时，下一项是否读取同一安装状态。保留已有120秒失败证据，新增大于所选预算/未完Future的受控反例；新测试允许以真实入口的受控测试缝缩短等待，但必须明确其是框架时序证据而非真实资产耗时。
3. 若不能保证超时后就地等待/取消完成，不删除失败断言、不改产品锁状态，给需要安装的场景提供最小的独立进程调度，或让首次超时使该进程停止且不继续下一项；只处理自己记录的进程及后代。证明逾时样本不影响后续新进程、无遗留活进程/写入。避免为此建立新测试框架或增加依赖。
4. 原整套运行与单例隔离运行分别报告，不以挑选用例的绿代替整套通过。对完整真实资产保留实际墙钟、原门限、选定测试预算与设备未知；未经测量不要写热/冷缓存归因。若原完整host套件仍超时则如实失败/未完，保留其日志。
5. 新版测试候选补丁改用本目录 tests-host-fresh-budget.patch 与 tests-host-first-save-budget.patch；哈希见 TEST-PATCH-VERIFY.json。它们相对v1仅改注释，name=fresh范围及修复括号保留；本轮只做严格内存应用和可执行代码不变核对，最终git应用/编译/运行仍由执行者在隔离副本完成。不要同时叠加v1/v2两个版本。
6. 向DS5交明确的超时隔离入口和原套件状态，再按下文逐项补证、封存；共享App及旧交付不改，不操作设备。
''')

make('DS3-R1-TASK.md', [('完整C/D/E返工任务与共用规范', v1 / 'DS3-R1-TASK.md')], r'''
# DS3-R1 最新任务：补齐重复轮次、进程和截图验收门

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，最高可用档；不可见记UNKNOWN。

本节与下文合并执行，新交付目录仍使用自己的 DS3-after-lead16-R1 唯一新目录；不要覆盖任何封存。任务只修采集/测试工具，不操作设备。

1. 除既有Case C假通过红例，必须先复现D/E第二次success的编号冲突：CaseRunner._send_mode以tag+mode生成case_id，D3/D8与E3/E5共享mode，Device.send_blockers及StateStore均拒绝重复。给每一逻辑轮独立且可持久重放核对的身份，区分scenario/round/mode；保留同一轮重发拒绝，暂停恢复不能换新ID再发一次。不能通过关掉防重复门、清sends或换整个run nonce绕过。
2. 对D和E用真实CLI实际send路径验证两轮恰好各发送一次、记录不被mode覆盖、暂停续跑不重发，旧轮绑定不被新轮替换；同时验证重复同轮必拒、错轮/旧nonce必拒。
3. E的stopped/running页面字样只证明UI；增加实际引擎进程身份的硬断言（PID并结合启动身份/所属路径，或现有可验证代号），证明停止后原进程消失、重启后新身份。不可只记录ps输出而不判定。无法可靠读取时BLOCKED/UNKNOWN，不据页面文字通过。此项仍不能自动证明旧代迟到帧拒绝。
4. E增加实际终态页面截图暂停/人工目视确认阶段，与C/D相同绑定APK、run、轮次、截图哈希。未审图片、旧图片或暂停后身份变化都不得PASS；为此补真实CLI正反例，不仅调用单个方法。
5. 新增Case C同会话后续轮时沿用上述独立轮身份；稳定观察的超时必须失败，不得将末次快照降级成settled。不能把三卡无终态无图片、会话绑定异常或空/不全图片当通过。
6. 对原始JSONL和脱敏投影分别标类型。仅受控自产且确认无凭据的原始夹具帧可供回放；不得以损坏JSON的脱敏文本冒充协议证据，更不得因需回放改为收集用户原始敏感帧。本轮不要求改产品脱敏策略；若实际遇到敏感信息泄露，保留脱敏反例并交leader单独立项。
7. 512K参数导致语义label极长只是待测风险，交DS6记录UI dump大小/耗时与大样本时间线；没有设备证据不归因为185秒问题，也不自行截断产品内容。
8. 下文第3步的图片/终态判据沿原runbook与固定夹具，不得自行降为可选来消掉leader红例。确有协议冲突则交精确矛盾并保持该项OPEN，等leader裁定；其余独立修正继续。
9. 补真实成功判据反例：工具ID后缀A/B/C相同但工具名错误或arguments.label/mode错误；每卡同时含FINAL-A/B/C；旧三卡+新三卡+重复旧A共7卡。均须由原真实verify_round/CaseE入口先复现错误通过，再按同一轮真实工具调用、参数、对应终态输出精确绑定修正；每个toolCallId恰一张卡，内容不得串入其他工具终稿，旧卡数量/内容保持，不用set(card_hash)吞掉重复。无完整消息或页面证据就保持UNKNOWN。
10. _process_snapshot对ps失败/超时/空输出不能标known=True，不能通过任意node/libnode子串认作该App引擎；校验返回码、包/路径及父子归属。D恢复后的新轮、E最终轮都要增加终态截图/暂停确认，不能只有恢复前一张图片。
11. 缺陷涉及旧baseline expectations/cases/state时，可在隔离副本做必要的最小窄补丁，与新增C/D/E文件补丁分开交；原37ae封存字节不改，不强求add-only而保留旧漏检。保留旧37负例并新增本轮反例；全CLI正向/暂停续跑/负向契约一起验证。
''')

make('DS5-TASK.md', [('原完整集成构建与恢复任务（继续有效）', original / 'DS5.md'),
                    ('DS4接收通知（继续有效）', ds4 / 'DS5-UPDATE.md')], r'''
# DS5 最新完整任务：分阶段接收、最终组合及可审恢复配对

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，最高可用档；实际不可见记UNKNOWN。

本文件完整保留原DS5任务与DS4接收通知，不使用上一版四条缩写替代原验收门。本节处理新旧规则关系；同一问题以本节为准。输出到自己的DS5新交付目录，旧目录只读。

1. DS2继续当前FINAL16上实现与宿主/独占模拟器任务；DS4 schemaDocuments实现仍由 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/DS4-R1.md 负责。等待的是必要实现与宿主交付经leader接收，**不等待DS2/3全部设备项关闭**。设备项在最终冻结后由DS6补；不能形成DS5等DS2设备、DS2等DS6、DS6等DS5的循环。
2. FINAL16及其三个资产哈希是初始输入身份。接收后逐增量check/apply、核后像并构建新冻结清单；pi/npm运行字节变化则统一分配高于16且未被占用的新assetVersion。DS6阶段B和最终复跑以新清单为唯一身份；旧16结果只归旧16，不能把common的初始hash硬套到新包。记录所有旧→新映射。
3. DS1 staged-flush产品RFC不合并。只考虑本目录两个测试候选补丁，完整hash在TEST-PATCH-VERIFY.json；它们替代v1同用途补丁，禁止叠加。先等DS1超时隔离说明/入口，验证超过240秒仍不会污染后项；240秒不是性能指标，也不使历史失败消失。原完整套件与单例分开报，原断言保持，未完成就保留失败/UNKNOWN。
4. 使用本目录DS3-R1-TASK.md新增门，旧C/D/E脚本不装入设备验收；等DS3脚本交付经leader审核后固定脚本hash。DS4更正件仅供交接不进App资产；schemaDocuments必须走真实Extension/SDK/Agent/validator及实际bundle，完整九反例与既有format策略保留。
5. 下文真实bundle/43 schema/四模块、npm双闭包、Android13工具、完整App检查、构建残留防误标、ZIP/ABI/签名、同签名高versionCode/assetVersion恢复APK、失败交换/会话配置保护等原门全部有效。提供实际可审的候选/恢复包及验收范围后交leader审核；该准备不自动授权正式设备覆盖安装。
6. 现仅平板可用，手机行保持UNKNOWN。最终APK/设备/脚本/样本逐行绑定，debug结果不当正式覆盖或恢复通过。第二期文档预览及明确发送模型计划继续保留，不因一期集成删去。
''')

make('DS6-TASK.md', [('原完整设备任务（继续有效）', original / 'DS6.md'),
                    ('DS4设备交接修正（继续有效）', ds4 / 'DS6-UPDATE.md')], r'''
# DS6 最新完整任务：采集准备、最终同包平板矩阵及恢复门

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，高/最高可用档；需要实际图像查看能力，缺少则在图片门暂停交leader，实际档位不可见记UNKNOWN。

本文件保留全部原任务和DS4更正通知。本节处理新旧规则关系，同一问题以本节为准；输出到自己唯一新交付，不改封存或用户数据。

1. 阶段A可恢复平板只读采集链及通过既有门的受控本地probe-state；当前只有平板条件，手机未授权本轮操作。设备可见性实时核实，用户此前允许切应用；每次点击前新dump、精确包名与截图真实尺寸等其余门不变。五节点未恢复导航/composer等真实节点前禁止模型发送和按目测坐标补救。
2. 阶段A的16源码/hash/APK仅是该阶段身份。阶段B等待DS5新冻结清单经leader接收后，将source/APK/assets/版本/证书/ABI/脚本/期望配置整体切换到该清单；下文16的旧hash不能再作为新包期望。以旧/新映射留痕，恢复时重新验证身份，不能用修后源码给旧包补证。
3. DS3旧新增C/D/E全部停用；等本目录DS3-R1-TASK.md交付并由leader审核。包括两轮case_id不冲突、同轮防重发、会话和卡片终态硬门、超时不得降级、HOME即时前台、实际进程停止/重启身份与E截图确认。无真实旧代迟到帧证据就保留该项UNKNOWN。
4. 继续原包/构建镜像/设备base.apk三处hash及ZIP复核、当前model/provider/session/leaf与空自有会话/草稿门；用DS4 corrected/DS6-DEVICE-STEPS.md从APK读取归档和manifest，支持目录只核active marker与实际文件，不要求虚构留存tgz。
5. 阶段B执行完整原矩阵：DS1首保存/锁预算/reset/失败可见与被杀恢复；DS2全部13工具及LSP诊断/defer/suppress/原生闭包/reset-canary；DS3 512000 large、三卡图片与真实终态、取消两入口、断流后同会话新轮、停止重启/后台恢复/代隔离；DS4六包真实主功能与配置消费者。绑定最终APK的原始事件、服务端时间、App状态、页面、父/子进程与峰值/稳态内存。
6. 512K语义label的设备影响尚未判定；取真实dump大小/耗时和时间线，不凭宿主推因，也不截断产品或放宽测试样本。subagents仍以真实status.json为子任务终态并单列父页面，不能用runner exit0代替。
7. 正式覆盖仍须leader接受实际同签名高code/asset恢复配对和具体范围后另行执行；现阶段独立debug，不卸载/清正式数据。debug矩阵、平板/手机、正式升级/恢复与外部授权分列；缺证据保持UNKNOWN，不改134行编号/owner。
8. 首保存要从真实设置页面触发，记录保存期间可见状态、实际错误/成功提示及真实Future结束后的可重试性；直接settingsTransaction宿主调用不能替代这条页面链。若发现UI自身等待限时，则回源记录实际值并在前后取证，不能假设UI限时等于240秒或把宿主90秒观察当UI规格。
''')
(out / 'DISPATCH-SOURCES.json').write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('Wrote four complete revised tasks; prior sealed files unchanged.')
