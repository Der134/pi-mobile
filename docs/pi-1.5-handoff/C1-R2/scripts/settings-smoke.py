from run import *
import re
save('BASELINE-FILES.json',[{'path':p.relative_to(ROOT/'baseline').as_posix(),'sha256':digest(p)} for p in (ROOT/'baseline').rglob('*') if p.is_file() and '.dart_tool' not in p.parts])
env={k:v for k,v in os.environ.items() if not re.search(r'API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}
for n in ['home','tmp','agent','settings-support']:(ROOT/'runtime'/n).mkdir(parents=True,exist_ok=True)
env.update(HOME=str(ROOT/'runtime/home'),USERPROFILE=str(ROOT/'runtime/home'),TMP=str(ROOT/'runtime/tmp'),TEMP=str(ROOT/'runtime/tmp'),TMPDIR=str(ROOT/'runtime/tmp'),PI_CODING_AGENT_DIR=str(ROOT/'runtime/agent'),C1_R2_SUPPORT=str(ROOT/'runtime/settings-support'),CI='true')
r=run('settings-host-smoke',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','F:/flutter-sdk/bin/cache/flutter_tools.snapshot','test','--no-pub','--reporter','expanded','test/settings_manager_host_test.dart'],ROOT/'baseline/app',env,timeout=180);print(r)
