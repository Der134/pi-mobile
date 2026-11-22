import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
BASE=OUT.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
names=['C1-R4/archives/pi-official.tgz','C1-R4/ASSETS.json','C1-R4/followup-20261105-a1dca478/FINAL-SOURCE.json','C1-R4/followup-20261105-a1dca478/FINAL-ENGINE.json','C1-R4/followup-20261105-a1dca478/SEVEN-FILES.json','C1/w1-dependencies.json','C3-R3/final-ui/candidate-source.zip','C3-R4/final/frozen.json','C3-R4/final/apk-binding.json','C3-R4/final-checks/source-before.json','C1-R5/benchmark-platform/upstream/package-lock.json','C1-R5/benchmark-platform/linux-dependency-install.json','C1-R5/benchmark-platform/linux-dependency-files.json','C1-R5/benchmark-platform/linux-source-verify.json','C1-R5/benchmark-platform/linux-official-result.json','C1-R5/benchmark-platform/machine.json','C1-R5/benchmark-platform/linux-machine.json']
bindings=[]
for n in names:
    p=BASE/n
    assert p.is_file(),str(p)
    bindings.append({'path':n,'bytes':p.stat().st_size,'sha256':sha(p)})
write('BINDINGS.json',bindings)
b=load(OUT/'benchmark-platform/RESULT.json')
write('CALLS.json',{'classification':'FACT','publicServiceMetadataGET':2,'metadataEvidence':'oauth/PUBLIC-METADATA.json','newIndependentKnownNineCaseReruns':0,'newDiagnosticHTTPOrGCReruns':0,'oauthGrantOperations':0,'modelOrBilledRequests':0,'deviceOperations':0,'platformGuardExecutions':0,'newAppAnalyze':0,'newAppLogic':0,'newAppRuntime':0,'newBuilds':0,'officialBenchmark':b['executionCounts'],'dependencyNetworkRequestCount':None,'dependencyNetworkReason':'npm installations and public Node SHASUMS retrieval recorded, but no complete per-request wire counter; do not sum assertions or package counts as requests','priorEvidenceReusedNewCalls':0})
doc_changes=[]
p=ROOT/'TODO.md'; data=p.read_bytes(); lines=data.splitlines(keepends=True)
target=[i for i,l in enumerate(lines) if '- [ ] **UNKNOWN：C1-R5及消费者交接**：'.encode() in l]
assert len(target)==1
i=target[0]; old=lines[i]; nl=b'\r\n' if old.endswith(b'\r\n') else b'\n'
new='- [ ] **UNKNOWN：C1-R5及消费者交接**：134行现121本地/11部分/2未知；[R5报告](docs/pi-1.5-handoff/C1-R5/REPORT.md)及[原15行增量](docs/pi-1.5-handoff/C1-R5/INCREMENT-15.md)保留原owner，ai-016仅四类有界片段独立性、schema-007仅固定官方六阶段实跑修订。尚余13行真实平台/账户/最终设备/消费者及schema范围；完整诊断预算另项待核准，不擅自截断。C3最新冻结/主包及既有2项资产行尾差异已核对，不重复叠加R2；C3→C2→C4队列、C4交接和44路径明细见R5。'.encode()+nl
lines[i]=new; updated=b''.join(lines); p.write_bytes(updated)
doc_changes.append({'path':'TODO.md','beforeSha256':hashlib.sha256(data).hexdigest(),'afterSha256':sha(p),'oldLine':old.decode().rstrip(),'newLine':new.decode().rstrip(),'restUnchanged':data.replace(old,b'',1)==updated.replace(new,b'',1)})
p=ROOT/'CHANGELOG.md'; data=p.read_bytes(); nl=b'\r\n' if b'\r\n' in data[:100] else b'\n'; marker=nl+nl
first,rest=data.split(marker,1)
entry='''## 2026-11-05 — C1-R5原范围核准、官方基准与外部交接

- **FACT**：134行保留原编号/原owner，现121本地/11部分/2未知；原15行增量全保留，13行仍开放。[R5报告](docs/pi-1.5-handoff/C1-R5/REPORT.md)及清单可回源；R4 482/续做185/R3 736项匹配，已应用文档修正不重复叠加。
- **INFERENCE**：ai-016按四类有界片段独立性修订本地，完整诊断预算另项待定；schema-007按固定Linux官方六阶段实际退出0修订本地。Windows失败保留，9个规范差异和schema-001部分状态保留，不据采样推全局复杂度。
- **FACT**：ARM32/macOS任务、四行OAuth用例、C3四行及C4两行/44路径已交付；较新C3冻结600项和主包已回源，25资产中相对C1的2项既有CRLF差异单列。本轮C1产品修改/App检查/构建/设备/授权0，复用原C1 analyze零问题与63/63。
- **UNKNOWN**：真实平台、账户、最终设备/消费者及schema范围仍缺证据。归档复核后Windows临时根删除被自动审批拒绝且保留，Linux独立根复读不存在但删除归因未知；不重试拒绝目录。详见R5清理记录。

'''.replace('\n','\r\n' if nl==b'\r\n' else '\n').encode()
assert b'C1-R5' not in rest[:80], 'already added; do not duplicate'
updated=first+marker+entry+rest; p.write_bytes(updated)
doc_changes.append({'path':'CHANGELOG.md','beforeSha256':hashlib.sha256(data).hexdigest(),'afterSha256':sha(p),'newSection':'2026-11-05 — C1-R5原范围核准、官方基准与外部交接','restUnchanged':updated==first+marker+entry+rest})
write('OWN-DOC-CHANGES.json',doc_changes)
cleanup=load(OUT/'benchmark-platform/CLEANUP.json')
write('CLEANUP.json',{'classification':'FACT','rootAgentTemporaryRootsCreated':0,'ai016TemporaryRootsCreated':0,'schema001TemporaryRootsCreated':0,'benchmarkTemporaryRoots':cleanup,'priorRejectedRootsTouched':False,'deletionRetryAfterRejection':False,'sharedConfigOrCredentialsTouched':False})
print(json.dumps({'bindings':len(bindings),'docChanges':[r['path'] for r in doc_changes]},ensure_ascii=False))
