#!/usr/bin/env python3
import hashlib,io,tarfile,zipfile
from pathlib import Path
r=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(r/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    p=[x for x in z.namelist() if x.endswith('lens-assets.tgz')];b=z.read(p[0])
if hashlib.sha256(b).hexdigest()!='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7':raise ValueError('hash mismatch')
with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as t:
    data=t.extractfile('package/npm/node_modules/pi-lens/dist/index.js').read().decode('utf8','replace').splitlines()
out=r/'matrix/checks/LENS-LOG-PATHS-v2.txt'
with out.open('x',encoding='utf8') as f:
    for i,line in enumerate(data):
        if 'function getGlobalPiLensLogDir' in line or 'function getGlobalPiLensDir' in line or 'sessionstart.log' in line or 'PI_LENS_DEBUG' in line:
            f.write('\n'+str(i+1)+'\n'+'\n'.join(data[max(0,i-5):i+20])+'\n')
print(out)
