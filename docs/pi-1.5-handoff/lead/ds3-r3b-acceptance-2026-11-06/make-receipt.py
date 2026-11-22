from pathlib import Path
import hashlib,json,shutil
out=Path(__file__).parent
dest=Path('D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106')
src=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3b')
def write(name,text):(out/name).write_text(text.strip()+'\n',encoding='utf8')
identity=json.loads((out/'SCRIPT-IDENTITIES.json').read_text())
write('REVIEW.md',r'''
# DS3-R3b leader接收记录

**INFERENCE 推断｜裁决**：接收R3b的宿主测试工具、受控两请求合同和证据门；DS5不再等待DS3该轮返工，DS6可将本包精确脚本作为最终包验收输入。DS6阶段B仍必须等待DS5新冻结包经leader接收；本轮没有设备通过，也不解除DS2/恢复/正式发布门。DS3无需为本轮小错再交R3c。

## 来源、封存与接收范围

**FACT 事实**：R3b清单128/实际130双读匹配，manifest完整SHA256=b2c002d111ce292a0e051eebdceeedaeef2216dcc800e00298a959418776cbe9；前身R3清单118/实际120同样匹配，manifest仍为0d266b63f08dbe06346693c8666efb27d9ed5b4804d9db7b24f5d6c1a3a5398c。排除项仅manifest自身与封存后记录。依据INPUT-VERIFY.json，原封存未改。

**FACT 事实**：DS-R-01是原R3审核，已记录独立重放与六项P3；它不是本轮R3b的自动批准。leader两项只读独立代码/封存审查未发现新增确定P1/P2，并在自己唯一D根实际执行原R3b封存入口。130.770秒、进程exit0，8/8入口与九语义门均真：R1b14/14(6 defect)、R3目标20/20、原负例37/37、CLI78/78、元数据46/46、等价17/17(10对)、真实两请求10组18断言。完整argv/cwd/输出在REPLAY-RUN.json、REPLAY.stdout.txt及independent-replay/。

**FACT 事实**：运行入口核的是最终R3b manifest，不是runA staging；其tests树=f1132e05cf585c854324dee2e12657e3050bbd5d365410ee2375b61715bcac04。最终三补丁树=68f03d58ae7d739d7a4b37fc87864961f6bf5afbd8ab42d8164360ddd88d7a12；加入两R2及两R1b补丁的七项集合=11048491828c6bbb7d9396f5a1b1a9a03cdb4c3c98e3d24454186929f0b4e972，精确对应runB及本次重放。集合差异不是字节漂移，不能直接比较不同集合凑相同摘要。记录见SCRIPT-IDENTITIES.json。

**FACT 事实**：缺manifest默认pass=false并非零退出；仅明确allow-unsealed可继续staging，已有但损坏的manifest不会因此放行。runA是历史快照，不作为最终封存证明；本次实际sealed重放关闭了最终测试字节绑定缺口。P3-01/02/03/04/05/06按R3b对应证据接收，不重复要求整轮返工。

## 实际控制链

**FACT 事实**：首请求与记录一致，follow-up必须下一serial/index，mode/followup/时间顺序正确，follow-up三toolIds精确等于本轮真实会话toolCallIds；K3有界等行，K6再真实会话复验。早期persisted send恢复仍保留run identity、当前APK/会话前缀/实时probe门，随后仅领养当前phase的精确caseId。工具补丁与原R3逐字节一致，SHA256=198e4a0059dacc53ff79ab1672a6e44fae04d9ec6671bfac2cce590147a613da；51后像树=c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5，已从本次重建树逐文件核验并另存accepted-scripts/。

**FACT 事实**：driver wrong_marker/early_exit、FOREIGN-RUN、两种持久化边界和指定PAUSED推进都有实际跨进程记录；旧四项全真而新门拒绝的FOREIGN-RUN仍可复现。metadata五次实际客户端200/bytes/SHA/DONE与行相符，旧弱门同样本通过而新字节门拒绝；等价十对双侧200/bytes/SHA/结束标志与两轮摘要齐，旧双500可过、新门拒绝。这些是宿主模拟CLI与真实本地HTTP的各自证据，不是实际pi模型或App设备调用。

## leader直接小修

**FACT 事实**：tests/faux-metadata-check.mjs原negative()将任意verifier异常转成rejected=true；当前六个负例实际上都由具体目标门拒绝，没有verifier-exception，不推翻原R3b结果。leader仅删除该catch-all，让意外异常直接非零退出；不改expected、控制脚本树或产品。窄补丁leader-tests-exception.patch与后像完整hash在CORRECTION.json。

**FACT 事实**：小修check/apply、后像匹配、Node语法检查通过。精确旧/新helper对照：正常失败仍拒绝、正常无失败仍不冒称拒绝；注入验证器异常时旧错误计为通过，新无负例成功记录并实际进程exit1，stderr含确切注入标记。新完整metadata脚本另起真实本地HTTP，仍46/46通过。范围见FIX-CHECKS.json、FIX-HTTP-RESULT.json、fix-logs/；不是“全部八门在leader修改后再次跑过”。原八门用作者原封存字节；小修测试树另列overlay摘要，不混同f1132e05。

**FACT 事实｜计量勘误**：作者原SEAL记录七根逻辑文件量34,764,175字节，卷空闲差额51,138,560字节；后者有并发，不能称本任务回收51.1MB。原记录不改，只在本接收说明区分口径。本轮自己的清理数据单列CLEANUP.json，同样不把卷差额归因。

## 仍开放与交接

**UNKNOWN 未知**：实体C/D/E、真实目视、运行中工具取消、实际旧代晚帧、512K语义开销、subagent status.json、手机与正式升级恢复仍缺对应证据。interrupt-tools仅是工具已完成后follow-up截断子场景；early仍非通过OPEN，原三项语义不关闭。原134行ID/owner/expected/status未修改。

**FACT 事实**：本轮无共享App/产品/原封存修改，无ADB/设备/真实模型操作；唯一D根归档逐文件核验后原生清理并复读不存在。完整原始重放证据位于F盘本审查目录independent-replay/，D包提供关键汇总和脚本，非离线源码/全部原始证据镜像。

**INFERENCE 推断｜复盘**：模拟服务与验证器应共享请求身份语义；负例只应因指定业务检查失败而通过，意外异常应失败退出。现有AGENTS已覆盖，无需新增永久规则或修改长期记忆。
''')
write('README.md',r'''
# DS3-R3b接收与当前交接

**INFERENCE 推断**：DS3本轮按宿主测试工具范围接收；无需R3c。核心脚本树c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5已随包给出，可作为DS6后续验收输入。设备门和最终APK门仍开放。

- [接收报告](D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106/REVIEW.md)
- [DS5完整任务更新](D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106/DS5.md)
- [DS6完整任务更新](D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106/DS6.md)
- [DS-R定向复审](D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106/DS-R-followup.md)
- [DS3收尾通知](D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106/DS3.md)

DS1接收保持，DS2现有产品修复任务继续，DS4已测范围接收保持。DS5不再等待DS3宿主脚本返工；DS6阶段A可继续、阶段B仍等DS5新冻结包经leader接收。本通知不授权正式覆盖安装。

每次命令经本目录对应Run-DS*.cmd/Run-DS-R.cmd并先Verify-Environment.py；所有输出在自己唯一D任务根。本包耐久只读；accepted-scripts/是逐文件核过的51后像，内部历史文档/样例不替代外层当前规范。不得照抄旧deviceSerial/package/APK值，使用最终DS5清单和DS6实时确认的自有包/设备。

leader-tests-exception.patch仅针对R3b tests/faux-metadata-check.mjs，先check/apply到自己的测试副本；它不改变工具树或assetVersion。原始R3b完整重放与该一文件小修的定向验证分开记录。

本包有关键汇总、完整脚本后像和小修证据；全部原始1816份重放产物在F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06/independent-replay/，逐字节复制记录在ARCHIVE-CHECKS.json。F盘固定源/SDK/历史交付仍为依赖，不宣称离线全镜像。
''')
ds1base=Path('D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106')
oldbase=Path('D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2')
notice='''**FACT 事实｜DS3当前接收更新**：R3b已按本包REVIEW.md接收为宿主测试工具；采用SCRIPT-IDENTITIES.json锁定的51后像和accepted-fixtures/faux-server-r2.mjs，不再等待DS3-R3/R3b返工。旧R1b/R2 C/D/E继续停用；本次接收只把R3b作为设备验收输入，不给设备盖章。DS1宿主入口接收保持；DS2产品实现、最终APK/恢复配对及设备原门不解除。\n\n'''
for worker,source in [('DS5',ds1base/'DS5.md'),('DS6',oldbase/'DS6.md')]:
    text=source.read_text(encoding='utf8').replace(ds1base.as_posix(),dest.as_posix()).replace(oldbase.as_posix(),dest.as_posix())
    lines=text.splitlines(True)
    lines=[notice if line.startswith('**FACT 事实｜最新接收通知**：DS3-R2已收到') else line for line in lines]
    text=''.join(lines)
    if worker=='DS5':
        text=''.join(("**FACT 事实｜DS1当前接收更新**：DS1宿主Job必需入口接收保持；采用D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/IDENTITIES.json及其中files/entry/Run-IsolatedHostCase.ps1锁定的leader后像。所有运行必须Job，不用tree-only。该包与本包分别封存，不能用DS3脚本或元数据替代DS1入口。完整九文件/设备/性能仍缺相应证据。\n" if line.startswith('**FACT 事实｜DS1当前接收更新**') else line) for line in text.splitlines(True))
        text=text.replace('采用本包leader后像','采用DS1接收包锁定后像')
        text=text.replace('本包已接收的DS1工具后像','DS1接收包锁定的工具后像')
        text=text.replace('本包 build/run-safe-build-corrected.py','D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/build/run-safe-build-corrected.py')
        text=text.replace('本包DS4-sdk-assertion.patch','D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS4-sdk-assertion.patch')
    if notice not in text:
        marker='## 当前任务、步骤及每步验收\n';text=text.replace(marker,marker+'\n'+notice,1)
    text=text.replace('只能用DS3修后经leader接收脚本，旧C/D/E仍停用','使用本包SCRIPT-IDENTITIES指定的R3b已接收脚本，R1b/R2旧C/D/E继续停用')
    write(worker+'.md',text)
write('DS3.md',r'''
# 给DS3：本轮接收与收尾

**INFERENCE 推断**：R3b按宿主测试工具、受控请求合同范围接收；无需再为这些P3交R3c或重做全套。原R3/R3b封存保持只读。leader另存一文件测试helper修正：意外verifier异常不计负例成功，定向与实际HTTP验证见REVIEW/FIX-CHECKS。

设备、真实目视/进程被杀/旧代晚帧/512K/subagent和early语义继续UNKNOWN。空间回收口径应区分逻辑文件量与并发卷空闲差额；本通知作勘误，不重写原证据。后续确有新问题再按唯一新目录处理，不再重复核旧哈希交轮次。
''')
reviewer=Path('D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106')
role=(reviewer/'DS-REVIEWER.md').read_text(encoding='utf8').replace(reviewer.as_posix(),dest.as_posix())
write('DS-R-followup.md',r'''
# DS-R下一批：R3b接收与一文件小修定向复核

沿用下附完整规范，只写自己唯一审核目录。leader已实际对最终R3b封存做8门独立重放；本轮不要求你重复全套或再派DS3返工。先核本包INPUT-VERIFY、SCRIPT-IDENTITIES及REVIEW。

1. 对原六P3以R3b新证据逐项关闭或明确保留；核runA staging/runB sealed、三补丁与七补丁集合差异，不能拿不同集合hash当漂移。51工具树与R3相同，设备项仍UNKNOWN。
2. 只定向审leader-tests-exception.patch：原negative() catch-all可把异常算拒绝；修后意外异常应非零退出，正常目标失败仍拒绝、无目标失败不能假拒绝。本包精确helper三情形+实际exit1与实际HTTP46/46已给出，可在自有D根按需要独立复现，不必再跑完整8门。
3. 原R3b八门用作者封存字节，一文件overlay另有摘要和范围，不能改称全部八门已在overlay上重跑。不要改作者原封存/134表/权限，不操作设备。
4. 记录空间勘误：原逻辑34,764,175 B、卷差额51,138,560 B；并发差额不归因。给最小建议，不因措辞问题冻结DS5或重复整轮。

每次命令经本目录Run-DS-R.cmd，先Verify-Environment.py，带输出脚本复制自己D唯一根。模型建议DeepSeek V4.1 Flash 1017，思考开启、最高可用，实际不可见UNKNOWN。

''' +role)
for worker,source in [('DS5',ds1base/'Run-DS5.cmd'),('DS6',oldbase/'Run-DS6.cmd'),('DS-R',reviewer/'Run-DS-R.cmd')]:
    shutil.copyfile(source,out/('Run-'+worker+'.cmd'))
shutil.copyfile(oldbase/'Verify-Environment.py',out/'Verify-Environment.py')
shutil.copyfile(src/'docs/DS6-RUNBOOK-R3.md',out/'DS6-RUNBOOK-R3.md')
fixed=json.loads((oldbase/'FIXED-INPUTS.json').read_text(encoding='utf8'))
dependencies=[ds1base/'IDENTITIES.json',ds1base/'files/entry/Run-IsolatedHostCase.ps1',oldbase/'build/run-safe-build-corrected.py',oldbase/'build/build-current-runtime-bundle.mjs',oldbase/'build/official-oauth-load.ts',oldbase/'DS4-sdk-assertion.patch']
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
current={'source':fixed['source'],'baselineApk':fixed['baselineApk'],'DS4acceptedRuntime':fixed['DS4acceptedRuntime'],
 'currentDS3ToolTreeSha256':identity['scriptTreeSha256'],'DS1ReceiptDirectory':str(ds1base),
 'readOnlyDependencies':[{'path':str(p),'sha256':sha(p)} for p in dependencies],
 'scope':'Baseline source/APK values are initial inputs, not final DS5 SKU. Cross-package references are explicit read-only dependencies, not missing local files.'}
write('FIXED-INPUTS.json',json.dumps(current,indent=2))
print(json.dumps({'destination':str(dest),'scope':'Receipt prepared, not sealed','scriptFiles':identity['scriptCount']}))
