import hashlib
import io
import json
import tarfile
import zipfile
from pathlib import Path

project=Path('F:/workspace/pi-mobile')
out=Path(__file__).parent
base=project/'docs/pi-1.5-handoff/deepseek-workers'
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
records={}
for name in ['DS1-after-lead16-R2','DS2-after-lead16-R2']:
    root=base/name
    manifest=json.loads((root/'SHA256.json').read_text(encoding='utf-8'))
    raw=manifest.get('entries',manifest.get('files'))
    rows=raw if isinstance(raw,list) else [{'path':p,**v} for p,v in raw.items()]
    for _ in range(2):
        for row in rows:
            path=root/row['path']
            path.resolve().relative_to(root.resolve())
            if sha(path)!=row['sha256'] or path.stat().st_size!=row['bytes']:
                raise ValueError('Delivery mismatch: '+str(path))
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    listed={r['path'] for r in rows}
    if len(listed)!=len(rows):
        raise ValueError('Duplicate manifest member')
    sealName='checks/SEAL-VERIFY-FINAL.json' if name.startswith('DS1') else 'checks/POST-SEAL-VERIFY.json'
    seal=json.loads((root/sealName).read_text(encoding='utf-8'))
    expected=seal.get('manifestSha256',seal.get('manifestSelfSha256'))
    if expected!=sha(root/'SHA256.json'):
        raise ValueError('Final seal does not bind current manifest')
    if actual-listed!={'SHA256.json',sealName}:
        raise ValueError('Unexpected unlisted member')
    records[name]={'manifestSha256':expected,'listedRows':len(rows),'actualFiles':len(actual),
        'unlisted':{p:sha(root/p) for p in sorted(actual-listed)},'doubleReadMismatches':0,'finalSealBindsManifest':True}
(out/'INPUT-VERIFY.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
print(json.dumps(records,indent=2))

# Inspect only the fixed packaged lens discovery implementation, without extracting it.
source=project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
with zipfile.ZipFile(source) as z:
    name=next(n for n in z.namelist() if n.endswith('/lens-assets.tgz'))
    data=z.read(name)
with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as tar:
    member=next(m for m in tar.getmembers() if m.name.endswith('/dist/index.js'))
    code=tar.extractfile(member).read().decode('utf-8')
hits={}
for needle in ['PIPOCKET_LENS_TOOLS_DIR','findGlobalBinary','SgRunner = class','probePlatformPackageBinary','getManagedTool']:
    offsets=[]
    pos=0
    while True:
        pos=code.find(needle,pos)
        if pos<0: break
        offsets.append(code[max(0,pos-300):pos+1100]); pos+=len(needle)
        if len(offsets)>=4: break
    hits[needle]=offsets
(out/'LENS-DISCOVERY-SOURCE.json').write_text(json.dumps({'archiveMember':member.name,'lensTgzSha256':hashlib.sha256(data).hexdigest(),'hits':hits},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:len(v) for k,v in hits.items()}))
for excerpt in hits['SgRunner = class']:
    print(excerpt)
