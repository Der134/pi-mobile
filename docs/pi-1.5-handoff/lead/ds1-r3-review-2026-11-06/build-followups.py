import hashlib
import json
from pathlib import Path

out=Path(__file__).parent
prior=out.parent/'ds12-r2-review-2026-11-06'
dest='D:/PiAndroidDispatch/pi-1.5-ds1-r3-review-20261106'
tasks={1:'''输出DS1-after-lead16-R4唯一新交付，R3封存只读。leader接受“安装类标准调度无可证Job即拒绝”政策，但R3实现未接收；只补本轮真实阻断，不重复旧统计调查或无限压力测试。
1. 读本包REVIEW.md、CORRECTION.json、JOB-GATES-CHECK.json、HANDSHAKE-CHECK.json。先复现原判据错误，再check/apply本包DS1-job-result-gates.patch到R3隔离副本；该候选只修出口，Parser与六组尾部状态已测，尚非完整入口修复。
2. Job配置要在启动runner之前硬验证：Create/SetInformationJobObject/必要limits全部成功，kill-on-close真实设置确认；失败不得启动业务。分配失败与赋值失败分别记录返回值/原错误码，不吞错后只写summary。正确释放自身句柄/非托管缓冲，异常也不能丢生命周期控制。
3. 每次使用唯一nonce信号及启动目录，不依赖秒级Phase文件名。清除/拒绝自己的旧信号，根只在本次ready且成功纳入本Job之后收到本次go；未ready、未纳管、等待超时均退出拒绝，launcher不能goto run兜底。补同Phase同ResultDir连续/并发或预放旧go的受控反例，证明旧信号不能启动新业务。安装标准模式无Job即启动前拒绝，诊断树模式不准承载安装用例或输出标准通过。
4. 纳管前写文件/查询/ready失败、Assign失败、运行中观察失败、正常结束遗留、硬超时和主入口异常分别走有证据的自身收尾。不能通过末尾非零掩盖业务已经在未纳管时执行；只处理本次持有句柄/同代可证的进程，不按未知PID杀其他进程。
5. 把TerminateJobObject返回值和最终ActiveProcesses作为权威硬门，所有0/已处理124之前都须确认最终Job计数为0且观察一致。查询null/失败不等于0；终止失败或仍活非通过。用现有CleanupGraceSec有界重复查询，不靠固定睡500ms后猜结束，也不无限等待；根进程非零/缺值仍拒绝。
6. 精确API故障门验证：创建/配置失败、ready丢失/等待超时、纳管失败、Job查询失败、Terminate失败/仍活、正常结束留子清理失败，以及已有正常/非零根/硬超时/短父场景。故障注入明确标记，核确切原因、无业务启动或无后续写入；不能任意异常计绿。原八场景在最终字节上回归，不改名称/原断言/120秒门、不用增加240预算消掉缺口。
7. 对入口自身被强杀的kill-on-close只做自己新建的无用户数据受控进程验证，记录Job/叶子身份、文件前后hash与+8秒采样。自然PID耗尽、损坏CIM权限不要求制造；构造/注入可保留范围，不为了UNKNOWN做全机破坏性试验。
8. 用最终字节真实安装单例和之后新进程受害者验证；全9文件套件/设备墙钟继续单列，不把入口通过当产品性能通过。交窄工具补丁、后像、完整命令/信号/Job状态/文件证据和精确DS5调用范围，最终清单绑定后再清理自有D树。没有产品补丁就明示，不改共享App、不设备、不自批。''',
5:'''这是DS1 R3接收更新，保留你全部原组合/构建/恢复职责。
1. leader接受安装调度“无可证Job即拒绝”的硬规则，但R3入口还未接收。其成功/短父/残留清理证据局部有效，不能覆盖API失败时仍0/124、未ready仍go及超时goto run等门。请勿将R3作为标准执行门。
2. 本包Job结果出口候选只修少量最终判据，尚未验证全入口；等DS1-R4在真实最终字节补启动握手和完整异常收尾并由leader接收。不要自行把候选覆盖共享或以原绿例当修后绿。
3. 你可继续其他已接收输入的隔离集成；DS2/3/4本轮未收到新报告不提升状态。必要实现/宿主接收后才冻结，设备后补，无循环等待。原真实bundle、npm闭包、assetVersion>16、完整检查、签名/ABI与实际同签名高版本恢复包门保持。
4. 自然PID复用/真实CIM失灵现场不作为必须制造的前提，构造故障证据明确标范围即可；但Job未知/仍活不准当已清理。9文件完整套件与单例结果分列，240不是产品性能规格。'''}
sources=[]
for i,task in tasks.items():
    source=prior/f'DS{i}.md'
    body=source.read_text(encoding='utf-8').replace('D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106',dest).replace('D:\\PiAndroidDispatch\\pi-1.5-ds12-r2-review-20261106',dest.replace('/','\\'))
    header=f'''# DS{i}：DS1 R3复审后的完整续做（2026-11-06）

本节最新任务覆盖下文已完成范围和旧接收状态，原完整安全/证据/构建约束继续有效。建议DeepSeek V4.1 Flash 1017，思考开启，最高可用档；实际不可见写UNKNOWN。不另派worker、不自批、不改共享产品或原封存。

每条命令用 `{dest}/Run-DS{i}.cmd`（内部AGENTS §5.8官方入口）；先运行本包Verify-Environment.py。TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，工作树=D:/PiAndroidTemp/workspaces/DS{i}-<本轮唯一nonce>，复杂操作写D盘脚本再经入口运行。F盘固定输入/历史证据只读，最终新交付按任务回F盘handoff。当前审查见本包REVIEW.md；下文旧候选小修只作历史，不是本轮完整通过。

## 当前具体步骤与验收

{task}

## 完整继承任务与共用规范（接收范围以首部为准）

'''
    (out/f'DS{i}.md').write_text(header+body,encoding='utf-8')
    (out/f'Run-DS{i}.cmd').write_bytes((prior/f'Run-DS{i}.cmd').read_bytes())
    sources.append({'worker':i,'path':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
(out/'Verify-Environment.py').write_bytes((prior/'Verify-Environment.py').read_bytes())
for name in ['tests-host-fresh-budget.patch','tests-host-first-save-budget.patch','TEST-PATCH-VERIFY.json']:
    (out/name).write_bytes((prior/name).read_bytes())
(out/'PROMPT-SOURCES.json').write_text(json.dumps(sources,indent=2)+'\n',encoding='utf-8')
print('Prepared full DS1-R4 and DS5 update prompts')
