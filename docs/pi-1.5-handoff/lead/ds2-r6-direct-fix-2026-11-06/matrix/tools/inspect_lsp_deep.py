#!/usr/bin/env python3
import hashlib,io,tarfile,zipfile
from pathlib import Path
r=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
with zipfile.ZipFile(r/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk') as z:
    b=z.read([n for n in z.namelist() if n.endswith('lens-assets.tgz')][0])
if hashlib.sha256(b).hexdigest()!='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7':raise ValueError('mismatch')
with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as t:lines=t.extractfile('package/npm/node_modules/pi-lens/dist/index.js').read().decode('utf8','replace').splitlines()
terms=['function safeSpawnAsync(', 'function safeSpawnSync(', 'function findNpmGlobalToolPath(', 'function findPipUserToolPath(', 'function verifyToolBinary(', 'function spawnServer(', 'lsp spawn ${server.id}: start', 'pi.on("resources_discover"', "pi.on('resources_discover'", 'getToolVerificationTimeout(tool)', 'getToolVerificationTimeout(spec)']
out=r/'matrix/checks/LENS-LSP-DEEP.txt'
with out.open('x',encoding='utf8') as f:
    for i,line in enumerate(lines):
        if any(s in line for s in terms):
            f.write('\nline '+str(i+1)+'\n'+'\n'.join(str(j+1)+': '+lines[j] for j in range(max(0,i-4),min(len(lines),i+80)))+'\n')
print(out)
