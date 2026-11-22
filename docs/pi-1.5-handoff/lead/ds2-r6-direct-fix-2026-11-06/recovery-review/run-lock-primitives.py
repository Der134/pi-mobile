import hashlib
import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
cmds={'windows':['F:/flutter-sdk/bin/dart.bat',str(out/'windows-lock-probe.dart')],
      'linux':['wsl.exe','-d','Ubuntu-26.04','--','env','TMPDIR=/mnt/d/PiAndroidTemp/temp','python3','/mnt/f/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/recovery-review/linux-flock-probe.py']}
scripts=[out/'windows-lock-probe.dart',out/'linux-flock-probe.py']
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in scripts}
results={}
for name,cmd in cmds.items():
    p=subprocess.run(cmd,capture_output=True)
    (out/f'lock-primitive-{name}.stdout.log').write_bytes(p.stdout)
    (out/f'lock-primitive-{name}.stderr.log').write_bytes(p.stderr)
    results[name]={'argv':cmd,'exit':p.returncode}
    if p.returncode:break
after={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in scripts}
results['input_sha256']=before;results['unchanged']=before==after
(out/'LOCK-PRIMITIVES.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
sys.exit(0 if len([n for n in cmds if results.get(n,{}).get('exit')==0])==len(cmds) and before==after else 1)
