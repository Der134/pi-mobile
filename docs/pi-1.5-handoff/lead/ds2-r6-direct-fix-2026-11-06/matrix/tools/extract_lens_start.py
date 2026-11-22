#!/usr/bin/env python3
import hashlib,io,json,tarfile,zipfile
from pathlib import Path
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(root/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    files=[x for x in z.namelist() if x.endswith('lens-assets.tgz')];raw=z.read(files[0])
if hashlib.sha256(raw).hexdigest()!='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7':raise ValueError('lens hash mismatch')
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
    b=t.extractfile('package/npm/node_modules/pi-lens/dist/index.js').read();lines=b.decode('utf8','replace').splitlines()
anchor=next(i for i,line in enumerate(lines) if 'pi.on("session_start", wrapSessionEventHandler' in line)
end=next(i for i in range(anchor+1,len(lines)) if 'pi.on("model_select"' in lines[i])
out=root/'matrix/checks/LENS-SESSION-START.txt'
with out.open('x',encoding='utf8') as f:
    for i in range(anchor,end+4):f.write(str(i+1)+': '+lines[i]+'\n')
print(json.dumps({'file':str(out),'first':anchor+1,'last':end+4,'index_sha256':hashlib.sha256(b).hexdigest()}))
