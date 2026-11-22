from pathlib import Path
import json,os,subprocess
out=Path(__file__).resolve().parent
meta=json.loads((out/'DS1-R1-EXCEPTION-COMMAND.json').read_text(encoding='utf8'));work=Path(meta['root']);app=work/'repo/app'
for suffix in ['stdout','stderr','COMMAND.json']:
    p=out/('DS1-R1-EXCEPTION.'+suffix) if suffix!='COMMAND.json' else out/'DS1-R1-EXCEPTION-COMMAND.json'
    (out/('DS1-R1-HARNESS-FIRST-'+p.name)).write_bytes(p.read_bytes())
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
p=subprocess.run(['F:/flutter-sdk/bin/flutter.bat','pub','get','--offline','--enforce-lockfile'],cwd=app,env=env,capture_output=True,timeout=90)
(out/'DS1-R1-PUB.stdout').write_bytes(p.stdout);(out/'DS1-R1-PUB.stderr').write_bytes(p.stderr);assert p.returncode==0
env.update(DS1_EXCEPTION_ROOT=str(work),DS1_EXCEPTION_NODE='D:/Programs/nodejs/node.exe',DS1_EXCEPTION_RESULT=str(out/'DS1-R1-EXCEPTION-PROOF.json'))
p=subprocess.run(meta['command'],cwd=app,env=env,capture_output=True,timeout=75)
(out/'DS1-R1-EXCEPTION.stdout').write_bytes(p.stdout);(out/'DS1-R1-EXCEPTION.stderr').write_bytes(p.stderr)
meta['exit']=p.returncode;meta['pubExit']=0
(out/'DS1-R1-EXCEPTION-COMMAND.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
print(json.dumps({'exit':p.returncode,'proofExists':(out/'DS1-R1-EXCEPTION-PROOF.json').exists(),'work':str(work)}))
