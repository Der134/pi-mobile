from run import *
import re
app=ROOT/'baseline/app';dart='F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe'
def sources():
 return [{'path':p.relative_to(ROOT/'baseline').as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for top in ['app','tools'] for p in sorted((ROOT/'baseline'/top).rglob('*')) if p.is_file() and '.dart_tool' not in p.parts and 'build' not in p.relative_to(ROOT/'baseline').parts and '.gradle' not in p.parts]
save('FINAL-SOURCE-r3.json',sources())
env={k:v for k,v in os.environ.items() if not re.search(r'API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}
env.update(HOME=str(ROOT/'runtime/home'),USERPROFILE=str(ROOT/'runtime/home'),TMP=str(ROOT/'runtime/tmp'),TEMP=str(ROOT/'runtime/tmp'),PI_CODING_AGENT_DIR=str(ROOT/'runtime/agent'),C1_R2_SUPPORT=str(ROOT/'runtime/settings-final-r3'),C1_R2_EVIDENCE=str(OUT/'settings-manager-final-r3'),CI='true')
checks=[];counts={}
checks.append(run('multi-final-r3',[dart,'run','test/logic/multi_tool_frames_test.dart'],app,env,300));assert checks[-1]['exitCode']==0
empty=ROOT/'runtime/empty-replay-r3';empty.mkdir(exist_ok=False)
checks.append(run('empty-replay-must-fail-r3',[dart,'run','test/logic/c1_stream_replay.dart',str(empty)],app,env,60));assert checks[-1]['exitCode'] not in [None,0]
checks.append(run('analyze-final-r3',[dart,'analyze'],app,env,600));assert checks[-1]['exitCode']==0
assert 'No issues found!' in (OUT/'logs/analyze-final-r3.stdout').read_text(encoding='utf8')
checks.append(run('logic-final-r3',['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'baseline/tools/run-logic-tests.ps1')],ROOT/'baseline',env,3600));assert checks[-1]['exitCode']==0
assert '63/63' in (OUT/'logs/logic-final-r3.stdout').read_text(encoding='utf8')
save('FINAL-CHECKS-r3.json',checks);assert sources()==json.loads((OUT/'FINAL-SOURCE-r3.json').read_text());save('FINAL-FREEZE-VERIFIED-r3.json',{'sourceUnchanged':True,'sourceFileCount':len(sources()),'checks':checks,'replayCounts':counts,'scope':'R2 product and tests unchanged; excludes startup C3 status C2 assets; no 304 repeats'})
print(json.dumps(checks))
