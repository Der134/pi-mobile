import json
from pathlib import Path
import subprocess
import time

out = Path(__file__).resolve().parent
serial = json.loads((out/'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
avd = subprocess.run([adb,'-s',serial,'emu','avd','name'],capture_output=True,text=True,timeout=20)
if avd.returncode or avd.stdout.splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
rows = []
for attempt in range(8):
    rows = []
    for name in ['lsp-events.jsonl','lens-tree-trace.jsonl']:
        p = subprocess.run([adb,'-s',serial,'shell','run-as',pkg,'cat','files/c2r5-probe/'+name],capture_output=True,timeout=20)
        (out/('device-'+name)).write_bytes(p.stdout)
        (out/('device-'+name+'.stderr')).write_bytes(p.stderr)
        rows.append({'name':name,'exit':p.returncode,'bytes':len(p.stdout),'attempt':attempt})
    raw = (out/'device-lsp-events.jsonl').read_bytes()
    if rows[0]['exit']==0 and (b'fixture-restored' in raw or b'"type":"blocked"' in raw or b'"type":"error"' in raw): break
    time.sleep(5)
(out/'lsp-collection.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,indent=2))
