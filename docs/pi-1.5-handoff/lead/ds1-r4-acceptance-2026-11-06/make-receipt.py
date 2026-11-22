from pathlib import Path
import hashlib,json,shutil
root=Path(__file__).parent
dest=Path('D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106')
base=Path('D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2')
def write(name,text): (root/name).write_text(text.strip()+'\n',encoding='utf8')
rows=json.loads((root/'FIXES.json').read_text())
newentry=next(r['afterSha256'] for r in rows if r['target'].startswith('entry/'))
write('REVIEW.md',r'''
# DS1-R4 与 DS-R-02 leader接收记录

**INFERENCE 推断｜裁决**：接收DS1-R4作为“宿主侧、所有运行必须使用Job、单安装用例单进程”的调度入口。原字节与leader小修字节分别锁定；DS5后续采用随包leader后像和安全复跑脚本，不叠旧R2/R3调度，不启用tree-only。此接收不包括完整九文件、240秒预算、Android/设备、产品性能或正式恢复。

**FACT 事实｜输入**：DS1-R4清单770成员/实际773，1,209,618字节；DS-R-02清单44/实际45，405,180字节，均两次逐文件匹配；显式排除项完整值见INPUT-VERIFY.json。未修改作者原封存，DS-R报告不是自动批准，leader另行核代码/原始证据与小修验证。

**FACT 事实｜关键控制链**：R4先创建/设置并回查kill-on-close，启动launcher后先Assign、再ready/go；最终出口拒绝未知计数/收尾失败/根非零/缺机器终态。独立代码审查未发现新增确定P1。正常Job已空不需要Terminate；准确合同是“需要终止时必须成功，且最终计数0”。R3旧killOnClose字段假阳性只作为历史勘误，不改其封存。

## 小问题已直接修正

1. **FACT 事实｜P2残留扫描**：两复跑脚本不再按CommandLine.Contains(Root)调用taskkill。新的共享小函数只观察，规范化分隔符、排除自己/祖先、限本任务probes/entry/checks/ops候选；查询失败抛错，不当空表。可疑候选触发检查失败，不自动杀，不把字符串命中冒称所有权。受控快照和两个真实自建样本验证：祖先/无关路径哨兵不入选，故意泄漏样本仍检出，观察后均存活。测试自己的样本只用持有的Process对象收尾。
2. **FACT 事实｜启动写入异常**：追加独立代码复核发现的run-info写入在Assign前、外层异常保护前。leader仅加该点try/catch，失败先收尾自己刚启动且尚未放行的根、保留清理异常并非零8退出。原/新精确块真实文件-目录冲突对照：原无cleanup/无结构化出口，新调用cleanup并给8；这是块级受控观察。完整新入口实进程同类故障实测8、cleanupVerified=true、业务帧0；不宣称所有OS/I/O异常已穷尽。
3. **FACT 事实｜P3时间/机读字段**：新real/fault脚本开头记起始及Stopwatch，结尾记结束/elapsed；real各例补显式expected；kill矩阵列6条可枚举断言。旧矩阵时间不回填伪造，旧证据仍以原OPERATIONS真实时长为准。
4. **FACT 事实｜P3引用/执行路径/范围**：正确debug原证据是logs/ops/debug-flags.stdout.txt；新debug脚本强制传Entry参数，三复跑脚本强制Root，不再复建已删除旧根。R4实际全部运行要求Job；ALLOW_TREE_ONLY只记录、不生效，此次采纳该更严格工具合同，不增加兼容模式或配置开关。kill有意强杀仅限本wrapper唯一直接子entry，不依赖全机路径首个匹配。

**FACT 事实｜验证**：补丁逐一check/apply、后像比对和全部候选PowerShell解析已完成；实跑结果/完整argv/退出/原始stdout stderr在RUN-CHECKS.json与checks/。leader新字节跑故障15例59检查、真实受控Part B七例23检查、kill-on-close六断言及debug flags回读。完整Part A八个Flutter用例、真实资产单例和九文件未在新字节重跑；DS1原资产/Flutter日志仅按原字节证据阅读继承，不冒称leader独立新跑。

**FACT 事实｜过程中保留的失败**：初次补丁写出被系统换成CRLF、与LF前像check不符，修为原始LF后check/apply通过；候选选择器首次数组表达式漏括号，目标负例拒绝后已修并重跑；I/O测试驱动首次未向外传播子脚本exit，原入口summary实际8但驱动0，已补传播并重跑。相关失败/修订范围见KNOWN-ATTEMPTS.json与logs，不计产品回归通过。

## ACL与剩余项

**FACT 事实**：ACL报告记录一次根目录DACL grant，WRITE_OWNER false→true；不证明改了owner、SACL或全树继承授权；扫描visited2000且截断。完整来源和哈希在ACL-NOTE.json。**UNKNOWN 未知**：事前授权和所谓“官方脚本”来源需原会话/来源链；既不能确认授权，也不能由缺记录判定未授权。本轮不改权限、不自动回滚，代码接收不追认权限变更，不新设代码阻断门。

**UNKNOWN 未知**：完整九文件、真实自然PID复用/CIM故障、exit5真实路径、Android/性能仍缺相应证据。前两项不要求为了测试破坏全机环境。DS2/DS3修复、DS5最终资产/同签名高版本恢复对和DS6同包平板/手机证据仍按原任务，DS1接收不替它们盖章。134行编号/owner/status不改。

**FACT 事实｜收尾范围**：仅工具/证据文档小修，产品与原测试断言不改、无设备/真实模型/ACL操作；自有D根归档后按确切owner与绝对路径清理，记录在CLEANUP.json。ZIP和入口实际验证见DELIVERY.json。

**INFERENCE 推断｜复盘**：修复测试脚本时应保留泄漏检出能力，但观察命中不能授权杀进程；已设置的Job限值必须回读。现有AGENTS规则覆盖，不新增重复永久规则。
''')
write('KNOWN-ATTEMPTS.json',json.dumps({'scope':'Review tooling failures, not product results','attempts':[
 {'issue':'First patch check failed against LF source because write_text emitted CRLF','correction':'write raw LF patch bytes; subsequent five patches check/apply and hash MATCH','rawLog':'Initial error present in tool transcript; no standalone stderr archived for that first preparation attempt'},
 {'issue':'Residual selector prefix array expression lacked parentheses','correction':'Parenthesized four elements; controlled and live tests passed','rawLog':'logs/small-fixes.stderr.txt'},
 {'issue':'IO test driver returned zero without forwarding nested script exit','correction':'exit LASTEXITCODE; entry summary was already 8; rerun actual process exit8','rawLog':'logs/io-failure.stdout.txt'},
 {'issue':'Original pre-kill Get-FileHash collided with live leaf writer sharing lock','correction':'Pre-kill snapshot records metadata only; stable byte equality remains strictly post-death and plus8s. New six-assertion experiment passed; original failure retained','rawLog':'logs/kill-on-close.stderr.txt'}]},ensure_ascii=False,indent=2))
write('IDENTITIES.json',json.dumps({'originalEntrySha256':'adc4dab1e41fe66ca7a1a1bfdf40a1d74342dd46698a9d76e4dd2cb9836a4029',
 'leaderEntrySha256':newentry,'standardEntry':'files/entry/Run-IsolatedHostCase.ps1',
 'scope':'Host Job-required test tooling only; not engine/App asset bytes','sourceManifests':json.loads((root/'INPUT-VERIFY.json').read_text())},indent=2))
write('README.md',r'''
# DS1-R4接收及leader小修交接

**INFERENCE 推断**：DS1-R4宿主Job必需调度范围接收。使用[REVIEW.md](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/REVIEW.md)及IDENTITIES.json锁定范围/字节，原封存不覆盖。

- [DS5完整任务更新](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/DS5.md)：可用本包新入口调度安装类单例；其他集成门仍有效。
- [DS1收尾通知](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/DS1.md)：无需为这些小错再做一轮重型交付。
- [DS-R定向复审任务](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/DS-R-followup.md)：仅审leader窄修与关闭依据，不重做整套资产。

每次命令走本目录Run-DS5.cmd或Run-DS-R.cmd，先Verify-Environment.py；本包耐久只读，带输出脚本复制到自有D任务树。files/是后像，五补丁相对DS1-R4，不叠到旧R3；新增Get-DS1ResidualCandidates.ps1必须与两复跑脚本同目录。原R4入口与leader后像hash不同，不混用证据。恢复作者脚本预期路径时可将同一入口字节复制为Run-IsolatedHostCase-R4.ps1，并核hash。

**UNKNOWN 未知**：完整九文件、设备/性能及最终发布仍需对应证据。DS2/DS3当前任务不变，DS4已接收范围不变；DS6仍仅阶段A先行。本包不是新的App/源码全集。
''')
# Current complete DS5 task, with only the superseded DS1 receipt gates replaced.
text=(base/'DS5.md').read_text(encoding='utf8').replace(base.as_posix(),dest.as_posix())
text=text.replace('R3 DS1不是标准入口','DS1-R4宿主Job必需入口已接收，采用本包leader后像')
text=text.replace('等 DS1-R4/DS2-R4 必要实现及 leader 接收','DS1宿主工具门已接收；等 DS2-R4 必要产品实现及 leader 接收')
text=text.replace('安装类用例调度只有合格DS1入口接收后才采用','安装类用例调度采用本包已接收的DS1工具后像，一安装用例一进程')
marker='## 当前任务、步骤及每步验收\n'
notice='''
**FACT 事实｜DS1当前接收更新**：本包REVIEW.md与IDENTITIES.json覆盖旧DS1等待状态。采用files/entry/Run-IsolatedHostCase.ps1的leader后像；所有运行必须Job，不用tree-only。已补运行信息写入拒绝收尾及复跑脚本安全/字段小错，原R4封存只读。新字节仅验证报告列明的受控范围，完整九文件/真实资产在最终组合按实际需要实跑，不偷改120秒门、不把240当性能规格。DS-R后续仅定向复核小修，DS2/DS3/恢复/设备原门不解除。
'''
if text.count(marker)!=1:raise ValueError('DS5 task marker changed')
write('DS5.md',text.replace(marker,marker+notice,1))
write('DS1.md',r'''
# 给DS1：R4范围接收与收尾

**INFERENCE 推断**：leader接收原R4宿主Job必需的调度范围，完整范围见本包REVIEW.md。你的原交付、真实资产与失败记录保留；无需为本轮P2/P3另跑R5重型资产套件。

leader已另存安全复跑脚本、机读字段/参数小修和run-info写失败即时收尾，按IDENTITIES核新旧字节。不要修改或重封原R4；后续有实际新任务再在唯一D根处理。产品/设备/性能/九文件UNKNOWN不提升。

ACL来源链仅作NOTE：保留已有备份，后续若能找到原会话事前授权及脚本来源可交引用；不要再次改权限或自行恢复，本通知不追认该权限事件。原报告debug证据正确位置为logs/ops/debug-flags.stdout.txt。
''')
reviewer=Path('D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106')
full=(reviewer/'DS-REVIEWER.md').read_text(encoding='utf8')
follow='''# DS-R下一批定向复审：DS1-R4 leader小修

沿用下附完整审核规范，仍只写自己的下一唯一审查目录，不改本包/作者原件。建议DeepSeek V4.1 Flash 1017，思考开启、最高可用，未显示UNKNOWN。

1. 核本包清单、IDENTITIES/FIXES及原R4/DS-R-02输入。原R4宿主范围已经leader接收；本轮只评窄修正确性，不无理由重开原全套。
2. 核两残留扫描没有任何扫描驱动kill，路径/祖先/空观测门、真实泄漏正例及无关哨兵；有意强杀仅wrapper唯一子entry。你原P2-01按同条件显式反斜杠Root复核，小样本应足够。
3. 核run-info写拒绝的新catch、保持未放go/0业务帧/根已收尾/非零8，独立复现最小反例即可。正常Job为0不需Terminate；别把更正后的合同误当放宽安全门。
4. 核起止/elapsed、expected、六kill checks、debug参数、证据路径以及所有运行强制Job的文案。读leader保留的失败，不将旧资产日志当新字节独立执行。完整资产/Part A/九文件无需本轮重复，仍UNKNOWN。
5. ACL只核中性记录/来源缺口，不改权限、回滚或替用户追认。按原发现ID给关闭/未关闭建议与范围；若发现新P1，给最小反例和准确影响，不自行停其他worker。

每次新命令使用 D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/Run-DS-R.cmd，Verify-Environment先行；该入口覆盖下附历史角色文档中的入口路径，其余规范不变。

'''
write('DS-R-followup.md',follow+full.replace(reviewer.as_posix(),dest.as_posix()))
for worker in ('DS5','DS-R'):
    source=base/'Run-DS5.cmd' if worker=='DS5' else reviewer/'Run-DS-R.cmd'
    shutil.copyfile(source,root/('Run-'+worker+'.cmd'))
shutil.copyfile(base/'Verify-Environment.py',root/'Verify-Environment.py')
print(json.dumps({'destination':str(dest),'leaderEntrySha256':newentry}))
