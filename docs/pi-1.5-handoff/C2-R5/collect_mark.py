import json
from pathlib import Path
import subprocess
import time

out=Path(__file__).resolve().parent
serial=json.loads((out/'avd-run.json').read_text())['serial']
adb=r'D:\Android\sdk\platform-tools\adb.exe'
pkg='com.pipocket.pipoc.debug'
avd=subprocess.run([adb,'-s',serial,'emu','avd','name'],capture_output=True,text=True,timeout=20)
if avd.returncode or avd.stdout.splitlines()[0]!='pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
targets=[('events','files/c2r5-project/lsp-events.jsonl'),('trace','files/c2r5-probe/lens-tree-trace.jsonl')]
rows=[]
for attempt in range(8):
    rows=[]
    for name,path in targets:
        p=subprocess.run([adb,'-s',serial,'shell','run-as',pkg,'cat',path],capture_output=True,timeout=20)
        (out/('mark-device-'+name+'.jsonl')).write_bytes(p.stdout)
        (out/('mark-device-'+name+'.stderr')).write_bytes(p.stderr)
        rows.append({'name':name,'exit':p.returncode,'bytes':len(p.stdout),'attempt':attempt})
    if rows[0]['exit']==0:
        try:
            events=[json.loads(x) for x in (out/'mark-device-events.jsonl').read_text(encoding='utf-8').splitlines()]
            if any(x['type']=='agent_end' and x['data'].get('phase')==5 for x in events): break
        except (ValueError,KeyError): pass
    time.sleep(5)
(out/'mark-collection.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,indent=2))
