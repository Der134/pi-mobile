import hashlib,json,pathlib,tarfile
base=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
archive=base/'matrix/candidate-managed-version-v6/lens-assets.tgz'
log=base/'lens-v6-raw/spawn-1793976253304295300-1ae8dfc0170f43b59ae227b7df0a9128.jsonl'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='982189f307474cb06631ad91f6b239f01d26d3de0b581b93b16c33fac6ffdd5a'
with tarfile.open(archive) as t: data=t.extractfile('package/npm/node_modules/pi-lens/dist/index.js').read()
assert hashlib.sha256(data).hexdigest()=='c0978a19bba10d279895bc1d3915c8a503a4505bc6fec0225874c45d22a93a9a'
lines=data.decode().splitlines()
refs=[(146475,460),(146475,238),(146480,279),(146485,559),(146485,3192),(146485,2890)]
entries=[]
for line,col in refs:
 s=lines[line-1]; entries.append({'line':line,'column':col,'lineLength':len(s),'excerpt':s[max(0,col-240):min(len(s),col+240)]})
spawn=[{'line':i+1,'text':s[:300]} for i,s in enumerate(lines) if 'spawn(' in s or 'spawn2(' in s or 'child_process' in s]
snippets = {f'{a}-{b}':'\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,b)) for a,b in [(15135,15212),(42820,42915),(43500,43575),(43695,43765)]}
out={'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'indexSha256':hashlib.sha256(data).hexdigest(),'traceSha256':hashlib.sha256(log.read_bytes()).hexdigest(),'frames':entries,'spawnSites':spawn,'snippets':snippets}
(base/'heartbeat-diagnostic/SPAWN-FRAMES.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out['snippets'],indent=2))
