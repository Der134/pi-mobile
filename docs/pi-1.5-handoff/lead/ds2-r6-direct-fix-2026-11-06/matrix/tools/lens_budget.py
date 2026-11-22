#!/usr/bin/env python3
import hashlib,io,tarfile,zipfile
from pathlib import Path
r=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(r/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    names=[x for x in z.namelist() if x.endswith('lens-assets.tgz')];data=z.read(names[0])
if hashlib.sha256(data).hexdigest()!='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7':raise ValueError('hash mismatch')
with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:lines=t.extractfile('package/npm/node_modules/pi-lens/dist/index.js').read().decode('utf8','replace').splitlines()
for i,line in enumerate(lines):
    if 'HOOK_WALL_BUDGET_MS' in line:print('\nline',i+1,'\n'+'\n'.join(lines[max(0,i-4):min(len(lines),i+15)]))
