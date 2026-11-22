import json
from pathlib import Path
import subprocess
import sys

out=Path(__file__).resolve().parent
root=out.parents[2]
records=[]
for path in sorted(out.glob('*.py')):
    try:
        compile(path.read_text(encoding='utf-8'),str(path),'exec')
        records.append({'check':'python syntax','path':str(path),'result':'ok'})
    except Exception as e:
        records.append({'check':'python syntax','path':str(path),'result':repr(e)})
for argv,cwd,name in [([r'D:\Programs\nodejs\node.exe','--check',str(out/'ts-offline-probe.cjs')],root,'node syntax'),
                       (['git','status','--porcelain=v1'],root/'pipocket','app final status')]:
    p=subprocess.run(argv,cwd=cwd,capture_output=True)
    records.append({'check':name,'argv':argv,'cwd':str(cwd),'exit':p.returncode,
                    'stdout':p.stdout.decode('utf-8',errors='replace'),'stderr':p.stderr.decode('utf-8',errors='replace')})
app=next(x for x in records if x['check']=='app final status')
baseline=(out/'baseline/logs/app-status.stdout').read_bytes().decode('utf-8',errors='replace')
obj={'records':records,'app_status_same_as_baseline':app['stdout']==baseline,
     'temp_cleanup':json.loads((out/'cleanup.json').read_text(encoding='utf-8'))}
(out/'final-checks.json').write_text(json.dumps(obj,indent=2),encoding='utf-8')
print(json.dumps({'python_checks':len([x for x in records if x['check']=='python syntax']),
                  'node_exit':next(x['exit'] for x in records if x['check']=='node syntax'),
                  'app_status_same_as_baseline':obj['app_status_same_as_baseline'],
                  'temp_exists':obj['temp_cleanup']['exists_after']},indent=2))
if any(x['result']!='ok' for x in records if x['check']=='python syntax') or any(x['exit']!=0 for x in records if 'exit' in x): sys.exit(1)
