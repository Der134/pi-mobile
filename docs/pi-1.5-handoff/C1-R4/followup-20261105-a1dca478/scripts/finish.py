from init import *
import re,glob
target=handoff/'C1-R4/followup-20261105-a1dca478';assert not target.exists(),'do not overwrite a concurrent followup'
p=out/'REPRO.md';s=p.read_text(encoding='utf8').replace("$packet = Split-Path -Parent $PSCommandPath # 在交付目录外运行时，将此值设为本续做目录的绝对路径","$packet = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478'")
s+='\n**FACT**：组合replay.py仅完成语法和执行顺序复核，未再次批跑。各实际组成入口本轮已执行；不能把组合入口检查当成第二次协议执行。\n';p.write_text(s,encoding='utf8')
script=root/'replay.py';compile(script.read_text(encoding='utf8'),str(script),'exec');save('REPRO-CHECK.json',{'syntaxChecked':True,'fullCombinedReplayRerun':False,'executionOrder':['minimal child and loopback preflight','input verification and isolated patch chain','3 diagnostic lifetime cases and9 schema cases','actual HTML CDP viewport screenshot']})
# All root-level evidence references resolve, including unchanged prior real logs.
missing=[]
for x in json.loads((out/'COVERAGE-ROWS.json').read_text(encoding='utf8')):
 for rel in x['evidence']:
  actual=pathlib.Path(rel) if re.match(r'^[A-Za-z]:',rel) else (target/rel)
  if not re.match(r'^[A-Za-z]:',rel) and not rel.startswith('../'):actual=out/rel
  if not actual.is_dir() and not glob.glob(str(actual)):missing.append({'id':x['id'],'path':rel})
save('EVIDENCE-CHECK.json',{'rows':134,'missing':missing});assert not missing,missing
before=json.loads((out/'INPUTS.json').read_text(encoding='utf8'));changed=[]
for x in before:
 p=shared/x['path'];actual=sha(p) if p.exists() else None
 if actual!=x['sha256']:changed.append({'path':x['path'],'before':x['sha256'],'after':actual})
for repo,label in [(shared,'root'),(shared/'pipocket','app')]:
 for kind,args in [('head',['rev-parse','HEAD']),('status',['status','--porcelain=v1','-uall'])]:assert run('end-'+label+'-'+kind,['git',*args],repo).returncode==0
appChanges=[]
for x in json.loads((handoff/'C1/tracked-source.json').read_text(encoding='utf8')):
 actual=sha(shared/'pipocket'/x['path'])
 if actual!=x['sha256']:appChanges.append({'path':x['path'],'before':x['sha256'],'after':actual})
save('END-STATE.json',{'classification':'FACT','inputDrift':changed,'sharedAppTrackedDrift':appChanges,'noWriterAttribution':True,'rootHead':(out/'logs/end-root-head.stdout').read_text().strip(),'appHead':(out/'logs/end-app-head.stdout').read_text().strip(),'deviceOperations':0,'externalOAuthOperations':0,'priorDeniedRootsTouched':False});assert not appChanges
for p in root.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs']:shutil.copyfile(p,out/'scripts'/p.name)
old=root/'read-sources.py';(out/'scripts/history').mkdir();shutil.copyfile(old,out/'scripts/history/inspect.py.txt')
save('CLEANUP.json',{'classification':'FACT','ownRoot':str(root),'status':'pending after archive verification','priorDeniedRootsTouched':False,'mainR4DeniedRootNotRetried':True})
save('FINAL-VERIFY.json',{'classification':'FACT','originalR3ManifestMatched':736,'originalR4ManifestMatched':482,'rows':134,'incrementRows':52,'remainingRows':15,'counts':{'FACT_LOCAL':119,'FACT_PARTIAL':12,'UNKNOWN':3},'allPrimaryEvidencePathsResolve':True,'App284AndEngine6418MatchedR3':True,'newHTTPCalls':6,'newSchemaCases':9,'newSuccessfulViewportCases':1,'newAppChecks':0,'fullRepeatOfPreviousR4':False})
save('OUTPUT-TARGET.json',{'path':str(target),'priorArtifactsUnmodified':True})
print('ready to publish',target)
