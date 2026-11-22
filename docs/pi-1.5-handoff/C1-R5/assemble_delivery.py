import hashlib, json, subprocess
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
BASE=OUT.parent
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(n,d): (OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

rows=load(BASE/'C1-R4/followup-20261105-a1dca478/COVERAGE-ROWS.json')
original=load(BASE/'C1-R4/followup-20261105-a1dca478/OPEN-ITEMS.json')
assert len(rows)==134 and len({r['id'] for r in rows})==134 and len(original)==15
decisions={
 'ai-016':('FACT_LOCAL','ai016/AI016-CONTRACT.md','INFERENCE: original four bounded excerpt paths satisfy independence; full diagnostics budget is separate optional contract',[]),
 'schema-001':('FACT_PARTIAL','schema001/SCHEMA001-SCOPE.md','FACT: fixed support limits and nine true expected/actual differences retained; no user acceptance inferred',['explicit support-scope acceptance for the target, or concrete required counterexample/upstream fix']),
 'schema-007':('UNKNOWN','benchmark-platform/BENCHMARK.md','UNKNOWN: official full comparison result must be read before final classification',['full official benchmark result and all six phases on applicable platform']),
}
bench=OUT/'benchmark-platform/RESULT.json'
if bench.exists():
    b=load(bench)
    write('BENCHMARK-RESULT-IMPORT.json',b)
    item=b.get('schema-007',b)
    if item.get('recommendedStatus')=='FACT_LOCAL':
        decisions['schema-007']=('FACT_LOCAL','benchmark-platform/BENCHMARK.md','FACT: official comparison entry completed; result is limited to fixed dependencies/machine/workload and preserves actual conformance differences',[])
    elif item.get('recommendedStatus')=='FACT_PARTIAL':
        decisions['schema-007']=('FACT_PARTIAL','benchmark-platform/BENCHMARK.md','FACT: official comparison partially executed; retain precise phase failures',item.get('remainingAssertions',['complete failed official phase']))
for i in ['coding-agent-002','coding-agent-030','coding-agent-039','ai-014']:
    decisions[i]=('FACT_PARTIAL','CONSUMER-HANDOFF.md','FACT: handed to current C3-R4; latest final source/APK/device evidence still owned by C3',['C3 final frozen combination actual Flutter/render/resource or Android process-tree result for this row'])
for i in ['coding-agent-098','coding-agent-115']:
    decisions[i]=('FACT_PARTIAL','consumers/FIELD-44.md','FACT: all44 paths classified; actual editor and final mobile consumer evidence retained for C4',['C4 actual consumer/version/schema pointer/hints or final App page evidence; no new editor assumed'])
for i in ['coding-agent-020','coding-agent-032','ai-018','mcp-002']:
    decisions[i]=('FACT_PARTIAL','oauth/OAUTH-CASES.md','FACT: independent cases prepared; public metadata read only; no external authorization acceptance',['named protected MCP service and read-only tool/scope where applicable; explicit per-account consent/entitlement; actual callback or device flow and protected result; inference/tool round only with billing authorization'])
for i in ['coding-agent-033','coding-agent-038']:
    decisions[i]=('UNKNOWN','benchmark-platform/PLATFORM-TASKS.md','FACT: real-platform task packet prepared; no target ARM32/macOS environment; no injected platform run',['actual required platform/Node and complete raw PID/PPID/PGID/warning/download/sentinel/descendant result'])
delta=[]
for r in rows:
    if r['id'] not in decisions:
        r['r5']={'classification':'FACT','disposition':'retained verified prior local scope; no new execution claimed','statusBefore':r['status'],'statusAfter':r['status'],'newCalls':0,'evidence':['MANIFEST-CHECK.json']}
        continue
    status,evidence,reason,remaining=decisions[r['id']]
    before=r['status']
    r['r5']={'classification':'INFERENCE' if before!=status else 'FACT','statusBefore':before,'statusAfter':status,'disposition':reason,'evidence':[evidence],'previousRemainingAssertions':r['remainingAssertions'],'scope':'fixed local claim only; not all-platform, all-schema or final mobile acceptance','remainingAssertions':remaining}
    if before!=status:
        r['status']=status
        r['remainingAssertions']=remaining
        r['closure']=reason+'; scope and evidence: '+evidence
    delta.append({'id':r['id'],'owner':r['owner'],'requiredAssertionsVerbatim':r['requiredAssertionsVerbatim'],'priorStatus':before,'status':status,**r['r5']})
assert [r['id'] for r in rows]==[r['id'] for r in load(BASE/'C1-R4/followup-20261105-a1dca478/COVERAGE-ROWS.json')]
assert {r['id']:r['owner'] for r in rows}=={r['id']:r['owner'] for r in load(BASE/'C1-R4/followup-20261105-a1dca478/COVERAGE-ROWS.json')}
assert len(delta)==15 and {r['id'] for r in delta}=={r['id'] for r in original}
write('COVERAGE-ROWS.json',rows)
write('INCREMENT-15.json',delta)
write('OPEN-ITEMS.json',[r for r in rows if r['status']!='FACT_LOCAL'])
counts=dict(Counter(r['status'] for r in rows))
write('COUNTS.json',{'classification':'FACT','totalRows':134,'originalIncrementRows':15,'before':{'FACT_LOCAL':119,'FACT_PARTIAL':12,'UNKNOWN':3},'after':counts,'remainingRows':sum(r['status']!='FACT_LOCAL' for r in rows),'statusChanges':[{'id':r['id'],'before':r['statusBefore'],'after':r['statusAfter'],'classification':r['classification'],'reason':r['disposition']} for r in delta if r['statusBefore']!=r['statusAfter']],'ownersUnchanged':True,'idsAndOriginalClaimsUnchanged':True,'userSupportScopeAcceptanceInferred':False})
lines=['# C1-R5 完整134行表','','**FACT**：134编号、原断言、原owner逐字保留；本表来自COVERAGE-ROWS.json。LOCAL只表示相应固定本地范围，状态修订的推断和边界在15行增量表。','','| 编号 | 状态 | 原owner | 本轮处置/证据 |','|---|---|---|---|']
for r in rows:
    d=r['r5']; evidence='、'.join(d['evidence'])
    owner=r['owner'].replace('|','\\|')
    lines.append(f"| {r['id']} | {r['status']} | {owner} | {d['classification']}：{d['disposition']}；{evidence} |")
(OUT/'COVERAGE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
lines=['# 原15行增量处置','','**FACT**：保留全部15编号及当前原owner；状态变化只按本地原声明范围评估，建议没有视作用户接受。完整原断言及既有证据在JSON。','','| 编号/原owner | 原→现 | 分类与理由 | 剩余及入口 |','|---|---|---|---|']
for r in delta:
    lines.append(f"| {r['id']} / {r['owner']} | {r['statusBefore']} → {r['statusAfter']} | {r['classification']}：{r['disposition']} | {'; '.join(r['remainingAssertions']) or '原本地范围无剩余；宽范围不作保证'}；{'、'.join(r['evidence'])} |")
(OUT/'INCREMENT-15.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
write('CONTRACT-REGISTER.json',[{'classification':'UNKNOWN','contract':'optional whole diagnostics budget','originalRow':'ai-016','additionalNumberedCoverageRow':False,'confirmedProductDefect':False,'requiredDecision':['budget unit and total/field/array scope','retention duration','message/stack/parsed-error display and export compatibility','upstream version and acceptance input'],'defaultImplementationChange':None,'evidence':'ai016/AI016-CONTRACT.md'},{'classification':'UNKNOWN','contract':'schema001 target support scope','originalRow':'schema-001','currentStatus':'FACT_PARTIAL','requiredDecision':['accept fixed documented scope for target migration or specify counterexamples requiring upstream repair'],'userAcceptanceRecorded':False,'evidence':'schema001/SCHEMA001-SCOPE.md'}])
docfix=load(BASE/'lead/C1-R4-review/doc-fix.json')
write('PATCHES.json',{'classification':'FACT','newProductPatches':[],'newTestPatches':[],'newAssetDelta':False,'reproPathPatchAlreadyApplied':sha(BASE/'C1-R4/REPRO.md')==docfix['after'],'currentReproSha256':sha(BASE/'C1-R4/REPRO.md'),'expectedAfterSha256':docfix['after'],'notAppliedAgain':True,'benchmarkAttributionFix':'lead/C1-R4-review/benchmark-wording-fix.json (included in verified185 manifest)','minimalReadmePatchChoice':'lead/C1-R3-review/codemode-readme-minimal.patch only, unchanged historical choice'})
logs=[]
for name in ['analyze-final-r3','logic-final-r3']:
    p=BASE/f'C1-R3/logs/{name}.stdout'; text=p.read_text(encoding='utf-8-sig')
    assert ('No issues found!' in text) if name.startswith('analyze') else ('63/63' in text)
    logs.append({'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size,'result':'No issues found!' if name.startswith('analyze') else '63/63','actualExecution':'historical R3; not repeated in R5'})
write('REUSED-APP-CHECKS.json',{'classification':'FACT','AppOrEngineProductChangedByC1R5':False,'newAnalyzeRuns':0,'newAppLogicRuns':0,'newFlutterRuntimeRuns':0,'newBuilds':0,'historicalC1SourceManifest':{'path':'C1-R4/followup-20261105-a1dca478/FINAL-SOURCE.json','sha256':sha(BASE/'C1-R4/followup-20261105-a1dca478/FINAL-SOURCE.json'),'entries':len(load(BASE/'C1-R4/followup-20261105-a1dca478/FINAL-SOURCE.json'))},'frozenEngineManifest':{'path':'C1-R4/followup-20261105-a1dca478/FINAL-ENGINE.json','sha256':sha(BASE/'C1-R4/followup-20261105-a1dca478/FINAL-ENGINE.json'),'entries':len(load(BASE/'C1-R4/followup-20261105-a1dca478/FINAL-ENGINE.json'))},'logs':logs,'scope':'only unchanged original C1 candidate; does not certify newer C3 cancellation/C2 assets or final mobile integration'})
print(json.dumps({'counts':counts,'incrementRows':len(delta),'changed':[r['id'] for r in delta if r['statusBefore']!=r['statusAfter']]},ensure_ascii=False))
