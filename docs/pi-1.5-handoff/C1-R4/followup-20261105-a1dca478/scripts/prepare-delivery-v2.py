from init import *
import difflib,copy,zipfile,re
from collections import Counter
packet=handoff/'C1-R4';(out/'scripts').mkdir(exist_ok=True);(out/'patches').mkdir(exist_ok=True)
before=(packet/'REPRO.md').read_bytes();old=b'F:/codex/projects/2026-11-05/1-agents-project-todo-memory-c1/outputs/C1-R4';new=b'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4';assert old in before;after=before.replace(old,new)
patch=''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/REPRO.md',tofile='b/REPRO.md')).encode();p=out/'patches/C1-R4-repro-path.patch';p.write_bytes(patch);test=root/'patch-validation-v2';test.mkdir();(test/'REPRO.md').write_bytes(before)
for mode in ['check','apply']:assert run('repro-path-v2-'+mode,['git','-c','core.autocrlf=false','apply']+(['--check'] if mode=='check' else [])+[p],test).returncode==0
assert (test/'REPRO.md').read_bytes()==after
save('PATCHES.json',{'newAppOrEngineProductPatch':False,'docPatch':{'path':p.relative_to(out).as_posix(),'sha256':sha(p),'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'baseline':'existing C1-R4/REPRO.md','appliedToSharedFile':False},'minimalReadmePatch':{'path':'../../lead/C1-R3-review/codemode-readme-minimal.patch','sha256':sha(handoff/'lead/C1-R3-review/codemode-readme-minimal.patch'),'bytes':652,'usage':'choose instead of old large README patch; no engine delta'}})
checks=json.loads((packet/'COVERAGE-ROWS.json').read_text(encoding='utf8'));ids=[x['id'] for x in checks];assert len(ids)==134 and len(set(ids))==134
prior52=json.loads((packet/'INCREMENT-52.json').read_text(encoding='utf8'));assert len(prior52)==52 and {x['id'] for x in prior52}=={x['id'] for x in json.loads((handoff/'C1-R3/OPEN-ITEMS.json').read_text(encoding='utf8'))}
def ref(s):
 if pathlib.Path(s).is_absolute() or re.match(r'^[A-Za-z]:',s):return s
 return '../'+s
for x in checks:
 x['evidence']=[ref(s) for s in x['evidence']];x['followup']={'classification':'FACT','result':'verified existing R4 evidence, no mechanical repeated execution','newProtocolCalls':0,'ownerPreserved':x['owner']}
 if x['id']=='ai-016':
  x['evidence']+=['lifetime-whole/result.json','lifetime-details/result.json','lifetime-none/result.json'];x['followup'].update(result='6 real loopback HTTP400 sends in3 isolated processes; whole diagnostics intentionally retained17.3MB; bounded details~0.54MB; release all weak targets after discard',newProtocolCalls=6)
 if x['id']=='schema-001':x['evidence']+=['schema-boundaries/result.json'];x['followup'].update(result='9 exact upstream known failures re-executed; true expected/actual and errors preserved, unsupported features not added',newCompileCalls=9)
 if x['id']=='coding-agent-096':x['evidence']+=['html-viewport-v3/result.json','html-viewport-v3/session.png'];x['followup'].update(result='actual unchanged exported HTML with CJK strong/em visible at y493, captured1400x1000 and visually read',newBrowserCases=1)
save('COVERAGE-ROWS.json',checks);save('OPEN-ITEMS.json',[x for x in checks if x['status']!='FACT_LOCAL']);counts=dict(Counter(x['status'] for x in checks));assert counts=={'FACT_LOCAL':119,'FACT_PARTIAL':12,'UNKNOWN':3} or counts=={'FACT_PARTIAL':12,'FACT_LOCAL':119,'UNKNOWN':3}
increment=[]
for x in prior52:
 q=copy.deepcopy(x);q['historicalR4Execution']=q['executionResult'];q['followupReview']={'classification':'FACT','owner':q['owner'],'executionResult':'NEW_EXECUTION' if q['id'] in ['ai-016','schema-001'] else 'REUSED_R4_EXECUTION' if q['executionResult']=='EXECUTED_LOCAL' else 'DEPENDENCY_UNAVAILABLE','evidence':q.get('evidence',[]),'newEvidence':['lifetime-whole/result.json','lifetime-details/result.json','lifetime-none/result.json'] if q['id']=='ai-016' else ['schema-boundaries/result.json'] if q['id']=='schema-001' else [],'notRepeatedReason':'code and inputs unchanged; existing482-item R4 manifest verified' if q['executionResult']=='EXECUTED_LOCAL' else q.get('notExecutedReason')};increment.append(q)
save('INCREMENT-52.json',increment);save('COUNTS.json',{'classification':'FACT','rows':134,'incrementRows':52,'statuses':counts,'newStatusPromotions':0,'remainingRows':15,'existingR4RowsPreserved':True})
for file,head,records in [('COVERAGE.md','134行覆盖',checks),('INCREMENT-52.md','52行增量处置',increment)]:
 lines=['# '+head,'','**FACT**：完整机器表见同名JSON；原负责人和剩余判据保留。已有R4执行与本次新增调用分开记录。','','|编号|状态|负责方|本次执行/复用|剩余条件|','|---|---|---|---|---|']
 for x in records:
  review=x.get('followup',x.get('followupReview',{}));vals=[x['id'],x['status'],x['owner'],review.get('result',review.get('executionResult','')), '; '.join(x.get('remainingAssertions',[]))]
  lines.append('| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in vals)+' |')
 (out/file).write_text('\n'.join(lines)+'\n',encoding='utf8')
# Verify all original App and engine bytes, without accessing any previous temporary root.
app=json.loads((handoff/'C1-R3/FINAL-SOURCE-r3.json').read_text());engine=json.loads((handoff/'C1-R3/FINAL-engine150.json').read_text())
with ThreadPoolExecutor(max_workers=8) as pool:
 appActual=list(pool.map(lambda x:sha(root/'baseline'/x['path']),app));engineActual=list(pool.map(lambda x:sha(root/'engine'/x['path'].split('engine150/',1)[1]),engine))
assert all(a==x['sha256'] for a,x in zip(appActual,app));assert all(a==x['sha256'] for a,x in zip(engineActual,engine))
save('SOURCE-DEPENDENCY-VERIFY.json',{'AppFiles':len(app),'engineFiles':len(engine),'allMatchedR3':True,'AppProductChanges':0,'engineProductChanges':0,'newDartAnalyzeRuns':0,'newAppLogicRuns':0,'reusedAnalyze':'../../C1-R3/logs/analyze-final-r3.stdout','reusedLogic':'../../C1-R3/logs/logic-final-r3.stdout','reusedLogicCount':'63/63','newLoopbackCalls':6,'newSchemaCompileCalls':9,'newSuccessfulBrowserViewportCases':1,'scope':'supplement pure engine calls use only W3 bundled dependencies; fixed W1 integration evidence retained from verified R4, not repeated'})
save('FINAL-SOURCE.json',app);save('FINAL-ENGINE.json',engine)
binding=json.loads((packet/'evidence/C3-LATEST-BINDING.json').read_text());archive=pathlib.Path(binding['archive']);newrows=[]
with zipfile.ZipFile(archive) as z:
 for x in json.loads((out/'SEVEN-FILES.json').read_text()):
  digest=hashlib.sha256(z.read(x['path'])).hexdigest();assert digest==x['afterSha256'];newrows.append({'path':x['path'],'sha256':digest})
save('C3-BINDING.json',{'archive':str(archive),'sha256':sha(archive),'sevenFiles':newrows,'AppProductChanged':False,'mainSuiteIncludesC3StartupOrC2Replacement':False,'newDeviceOrOAuthOperations':0,'runtimeRevalidationRequired':True})
copies=[]
for p in root.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs']:
  shutil.copyfile(p,out/'scripts'/p.name);copies.append({'path':'scripts/'+p.name,'sha256':sha(p)})
save('CHANGED-FILES.json',{'App':[],'engine':[],'docPatch':'patches/C1-R4-repro-path.patch','newScripts':copies,'originalHandoffModified':False})
save('CALLS.json',{'classification':'FACT','newLoopbackHTTPCalls':sum(json.loads((out/('lifetime-'+m)/'result.json').read_text())['actualLocalSends'] for m in ['whole','details','none']),'externalModelSends':0,'newSchemaCompileCalls':9,'newSchemaCheckCalls':9,'newSchemaErrorsCalls':9,'browserAttempts':3,'browserFinalViewportCases':1,'priorR4CallsNewlyCounted':0,'newAppAnalyze':0,'newAppLogic':0,'note':'compile/check/errors and browser processes are not model sends; preserve failed screenshot oracles separately'})
print('preserved134 / reviewed52 / remaining15; source and engine all match')
