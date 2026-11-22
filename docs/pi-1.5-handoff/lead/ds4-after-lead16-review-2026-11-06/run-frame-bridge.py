from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import time

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
app=work/'src/app'
source=project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/checks/fixtures/ds4_extension_ui_frames_test.dart'
target=app/'test/runtime/ds4_extension_ui_frames_test.dart'
assert not target.exists()
shutil.copyfile(source,target)
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(DS4_STATE_RAW=str(work/'root/statecase/logs/raw.json'),DS4_FRAMES_RAW=str(work/'root/logs/after-raw.json'),DART_SUPPRESS_ANALYTICS='true',FLUTTER_SUPPRESS_ANALYTICS='true')
lock=(app/'pubspec.lock').read_bytes()
argv=['F:/flutter-sdk/bin/flutter.bat','pub','get','--offline','--enforce-lockfile']
p=subprocess.run(argv,cwd=app,env=env,capture_output=True,timeout=120)
(out/'BRIDGE-PUB.stdout').write_bytes(p.stdout);(out/'BRIDGE-PUB.stderr').write_bytes(p.stderr)
resolved=(app/'pubspec.lock').read_bytes()
assert p.returncode==0 and lock.replace(b'\r\n',b'\n')==resolved.replace(b'\r\n',b'\n')
(app/'pubspec.lock').write_bytes(lock)
argv=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--machine','test/runtime/ds4_extension_ui_frames_test.dart']
clock=time.monotonic()
p=subprocess.run(argv,cwd=app,env=env,capture_output=True,timeout=180)
(out/'BRIDGE.stdout.jsonl').write_bytes(p.stdout);(out/'BRIDGE.stderr').write_bytes(p.stderr)
events=[]
for line in p.stdout.decode('utf-8',errors='replace').splitlines():
    try:events.append(json.loads(line))
    except json.JSONDecodeError:continue
done=[e for e in events if isinstance(e,dict) and e.get('type')=='done']
record={'argv':argv,'exit':p.returncode,'seconds':time.monotonic()-clock,'sourceTestSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'testUnchanged':source.read_bytes()==target.read_bytes(),'originalLockBytesRestored':(app/'pubspec.lock').read_bytes()==lock,'machineDone':done,'scope':'Unchanged DS4 bridge expectations on new real bundled-CLI powerline raw frames, actual App ExtensionUiBridge; not page pixels/device evidence'}
(out/'BRIDGE-RESULT.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record))
assert p.returncode==0 and done and done[-1]['success'] is True
