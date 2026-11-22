#!/usr/bin/env python3
import hashlib,io,json,tarfile,zipfile
from pathlib import Path
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(root/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    names=[x for x in z.namelist() if x.endswith('/assets/engine/pi.tgz')]; tgz=z.read(names[0])
if hashlib.sha256(tgz).hexdigest()!='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505': raise ValueError('asset mismatch')
terms=[b'async checkAuth(',b'checkAuth(providerId',b'async emit(event',b'async emit(',b'model_select']
found=[]
with tarfile.open(fileobj=io.BytesIO(tgz),mode='r:gz') as tar:
    for m in tar.getmembers():
        if not m.isfile() or not m.name.endswith(('.js','.mjs')) or '/dist/bundle/' in m.name or m.size>4_000_000: continue
        raw=tar.extractfile(m).read()
        if not any(term in raw for term in terms): continue
        lines=raw.decode('utf8','replace').splitlines(); hits=[]
        for i,line in enumerate(lines):
            selected=[term.decode() for term in terms if term.decode() in line]
            if selected: hits.append({'line':i+1,'terms':selected,'context':'\n'.join(lines[max(0,i-2):min(len(lines),i+30)])[:8000]})
        found.append({'file':m.name,'sha256':hashlib.sha256(raw).hexdigest(),'hits':hits})
out=root/'matrix/checks/SETMODEL-AUTH-EVENTS.json'
with out.open('x',encoding='utf8') as f:json.dump(found,f,indent=2);f.write('\n')
print(json.dumps([{'file':x['file'],'hits':len(x['hits'])} for x in found],indent=2))
