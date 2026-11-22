from pathlib import Path
import json,os,subprocess,time

out=Path(__file__).resolve().parent
app=Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-lead-nlv58upu/repo/app')
env=os.environ.copy()
env['C3_RENDER_INPUT']=json.loads((out/'input.json').read_text(encoding='utf8'))['temporaryInput']
env['C3_RENDER_OUTPUT']=str(out/'result.json')
args=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub',str(out/'layout_test.dart'),'--reporter','expanded']
start=time.monotonic()
result=subprocess.run(args,cwd=app,env=env,capture_output=True,timeout=180)
(out/'test.stdout').write_bytes(result.stdout)
(out/'test.stderr').write_bytes(result.stderr)
(out/'COMMAND.json').write_text(json.dumps({'args':args,'cwd':str(app),'exit':result.returncode,'elapsedSeconds':time.monotonic()-start},indent=2),encoding='utf8')
print(result.returncode,result.stdout.decode('utf8',errors='replace')[-1500:],result.stderr.decode('utf8',errors='replace')[-1500:])
