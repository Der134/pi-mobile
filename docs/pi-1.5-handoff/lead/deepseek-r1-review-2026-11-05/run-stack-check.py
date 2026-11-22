from pathlib import Path
import json,os,shutil,subprocess,sys
out=Path(__file__).resolve().parent;work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
app=work/'app-copy-fixed-entry/app'
shutil.copyfile(out/'LENS-STACK-TEST.dart',app/'test/runtime/leader_lens_stack_test.dart')
tag=sys.argv[1];assert tag in ['red','green']
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','API_KEY','SECRET','CREDENTIAL'])}
env['R1_STACK_SUPPORT']=str(work/('stack-'+tag))
cmd=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--reporter','expanded','test/runtime/leader_lens_stack_test.dart']
r=subprocess.run(cmd,cwd=app,env=env,capture_output=True,timeout=120)
(out/('STACK-'+tag+'.stdout')).write_bytes(r.stdout);(out/('STACK-'+tag+'.stderr')).write_bytes(r.stderr)
(out/('STACK-'+tag+'.json')).write_text(json.dumps({'argv':cmd,'cwd':str(app),'exit':r.returncode,'scope':'Actual EngineSetup.ensureLens; self-owned path provider and deliberately malformed manifest; no device or Node launch'},indent=2),encoding='utf8')
print(json.dumps({'tag':tag,'exit':r.returncode,'tail':r.stdout.decode('utf8',errors='replace')[-1000:]},ensure_ascii=False))
