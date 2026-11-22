#!/usr/bin/env python3
import hashlib,io,tarfile,zipfile
from pathlib import Path
r=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(r/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    data=z.read([x for x in z.namelist() if x.endswith('/assets/engine/pi.tgz')][0])
if hashlib.sha256(data).hexdigest()!='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505':raise ValueError('hash mismatch')
with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
    lines=t.extractfile('pi-apk/dist/core/agent-session.js').read().decode('utf8','replace').splitlines()
out=r/'matrix/checks/ENGINE-BIND-TRACE.txt'
with out.open('x',encoding='utf8') as f:
    for i,line in enumerate(lines):
        if 'bindExtensions(' in line or '_sessionStartEvent' in line:
            f.write('\n'+str(i+1)+'\n'+'\n'.join(lines[max(0,i-5):min(len(lines),i+32)])+'\n')
print(out)
