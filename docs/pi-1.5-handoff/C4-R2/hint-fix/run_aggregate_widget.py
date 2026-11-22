from pathlib import Path
import hashlib,json,os,subprocess,sys,time
OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text(encoding='utf8'))
owned=Path(meta['ownedRoot']);app=Path(meta['app']);label='aggregate-widget'
assert len(sys.argv)==1
env=dict(os.environ,CI='true',DART_SUPPRESS_ANALYTICS='true',FLUTTER_SUPPRESS_ANALYTICS='true',PUB_CACHE='C:/Users/12648/AppData/Local/Pub/Cache',C4_MODEL_FIX_ROOT=str(owned),C4_PROVIDER_FIX_ROOT=str(owned))
argv=['F:/flutter-sdk/bin/flutter.bat','--no-version-check','test','--no-pub','--no-test-assets','--reporter','expanded','test/runtime/model_picker_lifecycle_test.dart','test/runtime/provider_form_lifecycle_test.dart']
start=time.monotonic()
with (OUT/(label+'.stdout')).open('wb') as stdout,(OUT/(label+'.stderr')).open('wb') as stderr:
 p=subprocess.run(argv,cwd=app,env=env,stdout=stdout,stderr=stderr,timeout=180)
record={'classification':'FACT','argv':argv,'cwd':str(app),'exit':p.returncode,'seconds':round(time.monotonic()-start,3),'hintSha256':hashlib.sha256((app/'lib/local_commands.dart').read_bytes()).hexdigest()}
(OUT/(label+'-command.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record));sys.exit(p.returncode)
