#!/usr/bin/env python3
import hashlib,io,json,re,tarfile,zipfile
from pathlib import Path
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
apk=root/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk'
with zipfile.ZipFile(apk) as z:
    paths=[x for x in z.namelist() if x.endswith('/assets/engine/pi.tgz')]
    if len(paths)!=1: raise ValueError('ambiguous engine asset')
    tgz=z.read(paths[0])
if hashlib.sha256(tgz).hexdigest()!='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505': raise ValueError('engine mismatch')
keywords=['checkAuth(', 'hasConfiguredAuth(', 'model_select', '_emitModelSelect', 'getApiKey(', 'session_start', 'modelSelected']
found=[]
with tarfile.open(fileobj=io.BytesIO(tgz),mode='r:gz') as tar:
    for member in tar.getmembers():
        if not member.isfile() or not member.name.endswith('.js') or '/dist/core/' not in member.name or member.size>3_000_000: continue
        raw=tar.extractfile(member).read(); lines=raw.decode('utf-8','replace').splitlines()
        hits=[]
        for i,line in enumerate(lines):
            selected=[x for x in keywords if x in line]
            if selected: hits.append({'line':i+1,'keywords':selected,'text':'\n'.join(lines[max(0,i-3):min(len(lines),i+20)])[:6000]})
        if hits: found.append({'file':member.name,'sha256':hashlib.sha256(raw).hexdigest(),'hits':hits})
out=root/'matrix/checks/SETMODEL-CALLPATH.json'
with out.open('x',encoding='utf-8') as f:json.dump(found,f,indent=2);f.write('\n')
print(json.dumps([{'file':x['file'],'hits':len(x['hits'])} for x in found],indent=2))
