from run import *
import re
app=ROOT/'baseline/app';dart='F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe'
def sources():
 return [{'path':p.relative_to(ROOT/'baseline').as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for top in ['app','tools'] for p in sorted((ROOT/'baseline'/top).rglob('*')) if p.is_file() and '.dart_tool' not in p.parts and 'build' not in p.relative_to(ROOT/'baseline').parts and '.gradle' not in p.parts]
save('FINAL-SOURCE-v2.json',sources())
env={k:v for k,v in os.environ.items() if not re.search(r'API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}
env.update(HOME=str(ROOT/'runtime/home'),USERPROFILE=str(ROOT/'runtime/home'),TMP=str(ROOT/'runtime/tmp'),TEMP=str(ROOT/'runtime/tmp'),PI_CODING_AGENT_DIR=str(ROOT/'runtime/agent'),C1_R2_SUPPORT=str(ROOT/'runtime/settings-final-v2'),C1_R2_EVIDENCE=str(OUT/'settings-manager-final-v2'),CI='true')
checks=[];counts={}
checks.append(run('multi-final-v2',[dart,'run','test/logic/multi_tool_frames_test.dart'],app,env,300));assert checks[-1]['exitCode']==0
for folder in ['a','a-v2','a-fresh','a-image']:
 label='old-304-final-v2-'+folder;checks.append(run(label,[dart,'run','test/logic/c1_stream_replay.dart',str(SHARED/'docs/pi-1.5-handoff/C1'/folder)],app,env,600));assert checks[-1]['exitCode']==0
 output=(OUT/'logs'/(label+'.stdout')).read_text(encoding='utf8');counts[folder]=int(re.search(r'replay cases=(\d+)',output).group(1))
assert sum(counts.values())==304;save('REPLAY-COUNTS-v2.json',counts)
empty=ROOT/'runtime/empty-replay-v2';empty.mkdir(exist_ok=False)
checks.append(run('empty-replay-must-fail-v2',[dart,'run','test/logic/c1_stream_replay.dart',str(empty)],app,env,60));assert checks[-1]['exitCode'] not in [None,0]
checks.append(run('settings-host-final-v2',[dart,'F:/flutter-sdk/bin/cache/flutter_tools.snapshot','test','--no-pub','--reporter','expanded','test/host/settings_manager_host.dart'],app,env,300));assert checks[-1]['exitCode']==0
checks.append(run('analyze-final-v2',[dart,'analyze'],app,env,600));assert checks[-1]['exitCode']==0
assert 'No issues found!' in (OUT/'logs/analyze-final-v2.stdout').read_text(encoding='utf8')
checks.append(run('logic-final-v2',['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'baseline/tools/run-logic-tests.ps1')],ROOT/'baseline',env,3600));assert checks[-1]['exitCode']==0
assert '63/63' in (OUT/'logs/logic-final-v2.stdout').read_text(encoding='utf8')
save('FINAL-CHECKS-v2.json',checks);assert sources()==json.loads((OUT/'FINAL-SOURCE-v2.json').read_text());save('FINAL-FREEZE-VERIFIED-v2.json',{'sourceUnchanged':True,'sourceFileCount':len(sources()),'checks':checks,'replayCounts':counts,'oldFinalChecksSupersededReason':'v1 analyze had one info despite exit0; v1 replay omitted120 a-fresh cases'})
print(json.dumps(checks))
