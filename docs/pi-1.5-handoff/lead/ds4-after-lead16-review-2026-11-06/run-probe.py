from pathlib import Path
import datetime
import json
import os
import subprocess
import sys
import time

out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
mode=sys.argv[1]
scripts={'P2':'P2_six_package_load.py','P4':'P4_run_matrix.py','P7':'P7_run_web_access.py','P8':'P8_run_ask_todo_dialogs.py','P9':'P9_config_writers.mjs','P10':'P10_schema_registry.mjs'}
script=work/'tools'/scripts[mode]
argv=['python',str(script)] if script.suffix=='.py' else ['D:/Programs/nodejs/node.exe',str(script)]
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL','PROXY']) and not k.startswith(('PI_','PIPOCKET_','W1_','W4_'))}
env.update(HOME=str(work/'probe-home'),USERPROFILE=str(work/'probe-home'),PYTHONUTF8='1')
started=datetime.datetime.now().astimezone().isoformat();clock=time.monotonic()
with (out/(mode+'.stdout')).open('wb') as a,(out/(mode+'.stderr')).open('wb') as b:
    p=subprocess.run(argv,cwd=work,env=env,stdout=a,stderr=b,timeout=600)
record={'mode':mode,'argv':argv,'cwd':str(work),'startedAt':started,'finishedAt':datetime.datetime.now().astimezone().isoformat(),'seconds':time.monotonic()-clock,'exit':p.returncode,'scope':'Independent owned TEMP/output only; DS4 original conditions/assertions; P2/P4/P8 use actual bundled CLI; P9 actual module/helper; P10 actual unbundled validator plus clearly test-only shim. No device or paid/real provider.'}
(out/(mode+'-COMMAND.json')).write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record))
raise SystemExit(p.returncode)
