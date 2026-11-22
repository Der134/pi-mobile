#!/usr/bin/env python3
import hashlib,io,json,tarfile,zipfile
from pathlib import Path
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(root/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    paths=[x for x in z.namelist() if x.endswith('lens-assets.tgz')]
    if len(paths)!=1:raise ValueError('lens asset ambiguous')
    tgz=z.read(paths[0])
found=[]
with tarfile.open(fileobj=io.BytesIO(tgz),mode='r:gz') as tar:
    for m in tar.getmembers():
        if not m.isfile() or '/pi-lens/' not in m.name or not m.name.endswith(('.js','.mjs')) or '/dist/' not in m.name:continue
        raw=tar.extractfile(m).read(); lines=raw.decode('utf8','replace').splitlines(); hits=[]
        for i,line in enumerate(lines):
            if 'session_start' in line or 'model_select' in line:
                hits.append({'line':i+1,'context':'\n'.join(lines[max(0,i-4):min(len(lines),i+35)])[:9000]})
        if hits:found.append({'file':m.name,'sha256':hashlib.sha256(raw).hexdigest(),'hits':hits})
out=root/'matrix/checks/LENS-EVENT-HANDLERS.json'
with out.open('x',encoding='utf8') as f:json.dump({'lens_tgz_sha256':hashlib.sha256(tgz).hexdigest(),'files':found},f,indent=2);f.write('\n')
print(json.dumps({'lens_sha256':hashlib.sha256(tgz).hexdigest(),'files':[{'file':x['file'],'hits':len(x['hits'])} for x in found]},indent=2))
