#!/usr/bin/env python3
import hashlib,io,json,tarfile,zipfile
from pathlib import Path
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(root/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    names=[x for x in z.namelist() if x.endswith('/assets/engine/pi.tgz')]; tgz=z.read(names[0])
if hashlib.sha256(tgz).hexdigest()!='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505': raise ValueError('engine mismatch')
terms=['readCredential(', 'checkProviderAuth(', 'stdin', 'rebindSession()', 'handleCommand(', 'session_start', 'bindExtensions(', 'get_state', 'runRpcMode(']
files=['pi-apk/node_modules/@earendil-works/pi-ai/dist/models.js','pi-apk/dist/modes/rpc/rpc-mode.js','pi-apk/dist/core/extensions/runner.js','pi-apk/dist/core/sdk.js']
out=[]
with tarfile.open(fileobj=io.BytesIO(tgz),mode='r:gz') as tar:
    for name in files:
        raw=tar.extractfile(name).read(); lines=raw.decode('utf8','replace').splitlines(); hits=[]
        for i,line in enumerate(lines):
            selected=[x for x in terms if x in line]
            if selected: hits.append({'line':i+1,'terms':selected,'context':'\n'.join(lines[max(0,i-3):min(len(lines),i+24)])[:5000]})
        out.append({'file':name,'sha256':hashlib.sha256(raw).hexdigest(),'hits':hits})
dest=root/'matrix/checks/SETMODEL-RPC-TRACE-v2.json'
with dest.open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps([{'file':x['file'],'hits':len(x['hits'])} for x in out],indent=2))
