#!/usr/bin/env python3
import hashlib,io,json,tarfile,zipfile
from pathlib import Path
r=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(r/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    tgz=z.read([x for x in z.namelist() if x.endswith('/assets/engine/pi.tgz')][0])
if hashlib.sha256(tgz).hexdigest()!='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505':raise ValueError('engine mismatch')
terms=['read(provider', 'async read(', 'readCredential(', 'lock(', 'lockfile', 'proper-lockfile']
out=[]
with tarfile.open(fileobj=io.BytesIO(tgz),mode='r:gz') as t:
    for m in t.getmembers():
        if not m.isfile() or not m.name.endswith('.js') or '/dist/bundle/' in m.name or m.size>2_000_000:continue
        if not any(x in m.name for x in ('pi-ai/dist/', 'pi-coding-agent/dist/', 'pi-apk/dist/core/')):continue
        b=t.extractfile(m).read();lines=b.decode('utf8','replace').splitlines();hits=[]
        for i,line in enumerate(lines):
            if any(x in line for x in terms):hits.append({'line':i+1,'context':'\n'.join(lines[max(0,i-3):min(len(lines),i+22)])[:5000]})
        if hits:out.append({'file':m.name,'hits':hits})
dest=r/'matrix/checks/CREDENTIAL-LOCK-SOURCE.json'
with dest.open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps([{'file':x['file'],'hits':len(x['hits'])} for x in out],indent=2))
