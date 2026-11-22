from run import *
import re
app=ROOT/'baseline/app';dart='F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe'
# Freeze source and the exact expanded dependencies before final tests.
def manifest(base):
 return [{'path':p.relative_to(base).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(base.rglob('*')) if p.is_file() and '.dart_tool' not in p.parts and 'build' not in p.relative_to(base).parts and '.gradle' not in p.parts]
save('FINAL-SOURCE.json',manifest(ROOT/'baseline'))
for label,base in [('engine150',ROOT/'engine150'),('fixed-npm',ROOT/'runtime/agent/npm'),('type-deps',ROOT/'types/node_modules')]:save('FINAL-'+label+'.json',manifest(base))
env={k:v for k,v in os.environ.items() if not re.search(r'API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}
env.update(HOME=str(ROOT/'runtime/home'),USERPROFILE=str(ROOT/'runtime/home'),TMP=str(ROOT/'runtime/tmp'),TEMP=str(ROOT/'runtime/tmp'),PI_CODING_AGENT_DIR=str(ROOT/'runtime/agent'),C1_R2_SUPPORT=str(ROOT/'runtime/settings-final'),C1_R2_EVIDENCE=str(OUT/'settings-manager-final'),CI='true')
checks=[]
checks.append(run('multi-final',[dart,'run','test/logic/multi_tool_frames_test.dart'],app,env,300));assert checks[-1]['exitCode']==0
for folder in ['a','a-v2','a-image']:
 checks.append(run('old-304-final-'+folder,[dart,'run','test/logic/c1_stream_replay.dart',str(SHARED/'docs/pi-1.5-handoff/C1'/folder)],app,env,600));assert checks[-1]['exitCode']==0
empty=ROOT/'runtime/empty-replay';empty.mkdir(exist_ok=False)
checks.append(run('empty-replay-must-fail',[dart,'run','test/logic/c1_stream_replay.dart',str(empty)],app,env,60));assert checks[-1]['exitCode'] not in [None,0]
checks.append(run('settings-host-final',[dart,'F:/flutter-sdk/bin/cache/flutter_tools.snapshot','test','--no-pub','--reporter','expanded','test/host/settings_manager_host.dart'],app,env,300));assert checks[-1]['exitCode']==0
checks.append(run('analyze-final',[dart,'analyze'],app,env,600));assert checks[-1]['exitCode']==0
checks.append(run('logic-final',['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'baseline/tools/run-logic-tests.ps1')],ROOT/'baseline',env,3600));assert checks[-1]['exitCode']==0
save('FINAL-CHECKS.json',checks)
assert manifest(ROOT/'baseline')==json.loads((OUT/'FINAL-SOURCE.json').read_text())
save('FINAL-FREEZE-VERIFIED.json',{'sourceUnchanged':True,'checks':checks})
print(json.dumps(checks))
