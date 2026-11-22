import json,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug'
paths={'node1':'files/c2r4-lens/node-probe.jsonl','protocol1':'files/c2r4-lsp-retry/probe-app/protocol.jsonl','server1':'files/c2r4-lsp-retry/probe-app/server.stderr','node2':'files/c2r4-lens/node-probe2.jsonl','protocol2':'files/c2r4-lsp-retry/probe-app2/protocol.jsonl','server2':'files/c2r4-lsp-retry/probe-app2/server.stderr'}
rows=[]
for name,path in paths.items():
 args=[adb,'-s',serial,'exec-out','run-as',pkg,'cat',path]
 p=subprocess.run(args,capture_output=True,timeout=30)
 (out/('node-capture-'+name+'.stdout')).write_bytes(p.stdout);(out/('node-capture-'+name+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':name,'argv':args,'exit':p.returncode,'bytes':len(p.stdout)})
 print(name,p.returncode,len(p.stdout),flush=True)
(out/'node-capture.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
