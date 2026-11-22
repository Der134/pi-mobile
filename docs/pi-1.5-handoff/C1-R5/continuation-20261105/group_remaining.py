import hashlib,json,platform,subprocess
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent
R5=OUT.parent
ROOT=R5.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
groups={
 '设备':['coding-agent-002','coding-agent-030','coding-agent-039','ai-014'],
 '配置消费':['coding-agent-098','coding-agent-115'],
 '授权':['coding-agent-020','coding-agent-032','ai-018','mcp-002'],
 '外部平台':['coding-agent-033','coding-agent-038'],
 'schema范围':['schema-001']}
closures={
 'coding-agent-002':'C3最新冻结主包的真实Flutter流式页面；大参数/代码密集负载、缓存源码消费及像素、冷/热条件和有边界的时间/资源记录。手机单个取消截图不能覆盖这些条件。',
 'coding-agent-030':'实际Android产品入口的UID/cwd/TMPDIR及PID/PPID/PGID、signal/writer close/退出和后代；正常停止、忽略SIGTERM、取消、重启新请求及旧代隔离分别留证。',
 'coding-agent-039':'最终Flutter代码/工具行的Markdown与高亮缓存消费、实际流式/终稿/中止图文和像素；记录工作量与观察条件，不由宿主回放代替。',
 'ai-014':'最终设备流式解析/归并/渲染与实际资源观察，明确输入大小、扩展和观察区间；采样不证明全局复杂度。',
 'coding-agent-098':'固定生成models文档到现有实际消费者的字段覆盖；44路径区分容器/ref/字段，绑定最终源码/资产/APK和实际入口。',
 'coding-agent-115':'现有schema-aware编辑器或App配置入口的真实说明/ref回退与字段/写回复读；无该消费者时记录边界，不能新增编辑器或由44缺直接description判44缺陷。',
 'coding-agent-020':'指定真实受保护MCP服务URL、账户/组织同意、scope和只读工具/参数；实际metadata/CIMD或DCR/旧注册选择、同一回调及受保护工具结果、清理。',
 'coding-agent-032':'对应coding-agent MCP消费者的真实合法metadata URL→授权→回调→受保护只读工具链；指定服务和账户同意仍缺，受控拒绝不代替真实接受。',
 'ai-018':'Radius browser/device、Copilot、Kimi、Meta逐入口账户同意/entitlement；真实URL/轮询或回调及受保护结果；模型工具回合还需明确额度/计费同意。',
 'mcp-002':'指定真实MCP服务、scope/同意和只读工具参数；固定packages/mcp真实discovery/startAuthorization/transport与回调、受保护工具结果关联，不能用其他供应商结果替代。',
 'coding-agent-033':'真实ARM32系统及该系统可运行的固定Node22.19.0；fd/rg各自真实warning、零下载、OS/arch、PID/PPID/PGID及后代空态，run-external.py每入口60秒。当前Windows/WSL x64不具备。',
 'coding-agent-038':'真实macOS及对应架构Node22.19.0；实际进程组before有效、after及后代为空、无sentinel、60秒外层输出。当前无对应环境。',
 'schema-001':'明确接受固定1.5.0支持范围的可回源记录（接受者、日期、目标、保留9差异及动态输入限制），或指定反例的上游新版本/锁/资产/恢复和真实expected==actual验收。'}
entries=read(R5/'OPEN-ITEMS.json'); full=read(R5/'COVERAGE-ROWS.json')
assert len(full)==134 and Counter(r['status'] for r in full)=={'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2}
assert len(entries)==13 and {r['id'] for r in entries}=={i for ids in groups.values() for i in ids}
byid={r['id']:r for r in full}; rows=[]
for group,ids in groups.items():
    for i in ids:
        r=next(x for x in entries if x['id']==i)
        assert r['owner']==byid[i]['owner'] and r['status']==byid[i]['status']
        rows.append({'classification':'FACT','id':i,'group':group,'owner':r['owner'],'status':r['status'],'closureMaterialClassification':'UNKNOWN','missingForClosure':closures[i],'entry':'../benchmark-platform/PLATFORM-TASKS.md + run-external.py' if group=='外部平台' else '../oauth/OAUTH-CASES.md' if group=='授权' else '../CONSUMER-HANDOFF.md' if group in ['设备','配置消费'] else 'SCHEMA-DECISION.md'})
write('REMAINING-13.json',{'classification':'FACT','sourceOpenItemsSha256':sha(R5/'OPEN-ITEMS.json'),'sourceFullTableSha256':sha(R5/'COVERAGE-ROWS.json'),'totalRows':134,'counts':{'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2},'groups':{k:len(v) for k,v in groups.items()},'statusChanges':0,'originalOwnerAndStatusPreserved':True,'optionalDiagnosticsBudgetIsNumberedRow':False,'rows':rows})
lines=['# 13行按关闭条件分组','','**FACT**：134行和121／11／2保持不变；下列13行与既有OPEN-ITEMS及完整表逐项对应，owner和状态原样保留。完整诊断对象预算仅是可选契约，没有第135行。来源：REMAINING-13.json及其两个输入SHA。','','| 类别 | 原编号 | 原owner | 原状态 | UNKNOWN：关闭还缺的材料／复用入口 |','|---|---|---|---|---|']
for r in rows:lines.append(f"| {r['group']} | {r['id']} | {r['owner']} | {r['status']} | {r['missingForClosure']} 入口：{r['entry']} |")
lines+=['','**FACT**：五类数量依次为设备4、配置消费2、授权4、外部平台2、schema范围1；分组不改变任何一行验收范围。','', '**INFERENCE**：仅对应真实结果或明确范围记录可支持后续状态修订；文字交接、受控响应、错误平台身份或建议都不能代替。对应材料若出现新反例，应保持/恢复该行未关闭状态。']
(OUT/'REMAINING-13.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
inputs=[]
for n in ['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-handoff/C1-R5/REPORT.md','docs/pi-1.5-handoff/lead/C1-R5-review/REVIEW.md','docs/pi-1.5-handoff/lead/C1-R5-review/NEXT.md','docs/pi-1.5-handoff/C1-R5/schema001/SCHEMA001-SCOPE.md','docs/pi-1.5-handoff/C1-R5/schema001/KNOWN-DIFFERENCES.json','docs/pi-1.5-handoff/C1-R5/benchmark-platform/PLATFORM-TASKS.md','docs/pi-1.5-handoff/C1-R5/benchmark-platform/run-external.py','docs/pi-1.5-handoff/C1-R5/oauth/OAUTH-CASES.md','docs/pi-1.5-handoff/C3-R4/REPORT.md','docs/pi-1.5-handoff/C2-R5/REPORT.md']:
    p=ROOT/n;inputs.append({'path':n,'bytes':p.stat().st_size,'sha256':sha(p)})
write('INPUTS.json',inputs)
app_status=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT/'pipocket')
write('BASELINE-CHECK.json',{'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'machine':{'system':platform.system(),'machine':platform.machine()},'rootHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),'appHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT/'pipocket').decode().strip(),'appStatusSha256':hashlib.sha256(app_status).hexdigest(),'appStatusEqualsR5End':app_status==(R5/'evidence/app-status-end.txt').read_bytes(),'baselineRebuilt':False,'gcRuns':0,'knownNineRuns':0,'benchmarkRuns':0,'oauthOrPlatformRuns':0,'appChecksOrBuilds':0,'temporaryRootsCreated':0})
print(json.dumps({'groups':{k:len(v) for k,v in groups.items()},'statusChanges':0,'rows':134,'remaining':len(rows)},ensure_ascii=False))
