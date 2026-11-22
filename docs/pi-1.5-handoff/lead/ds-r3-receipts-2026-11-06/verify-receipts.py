import hashlib
import io
import json
import tarfile
import zipfile
from collections import Counter
from pathlib import Path

project=Path('F:/workspace/pi-mobile')
base=project/'docs/pi-1.5-handoff/deepseek-workers'
out=Path(__file__).parent
def sha(path):
    with path.open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()
result={}
for name in ['DS1-after-lead16-R3','DS2-after-lead16-R3','DS4-after-lead16-R2']:
    root=base/name
    manifestPath=root/'SHA256.json'; identity=sha(manifestPath)
    m=json.loads(manifestPath.read_text(encoding='utf-8-sig'))
    raw=m.get('entries',m.get('files'))
    rows=raw if isinstance(raw,list) else [{'path':p,'sha256':v} if isinstance(v,str) else {'path':p,**v} for p,v in raw.items()]
    for _ in range(2):
        for row in rows:
            p=root/row['path']; p.resolve().relative_to(root.resolve())
            if sha(p)!=row['sha256'] or ('bytes' in row and p.stat().st_size!=row['bytes']): raise ValueError('Member mismatch: '+str(p))
    if sha(manifestPath)!=identity: raise ValueError('Manifest changed during read')
    listed={r['path'] for r in rows}
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    excludes=set(m.get('scopeExcluded',m.get('excludes',m.get('selfExcluded',[]))))
    if len(listed)!=len(rows) or actual-listed!=excludes: raise ValueError('Unexpected scope: '+name)
    result[name]={'manifestSha256':identity,'listed':len(listed),'actual':len(actual),'doubleReadMismatches':0,
                  'excluded':{p:sha(root/p) for p in sorted(excludes)},'hasReport':(root/'REPORT.md').exists()}
(out/'INPUT-VERIFY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

ds2=base/'DS2-after-lead16-R3'
apkMeta=json.loads((ds2/'checks/apk-r3.json').read_text(encoding='utf-8'))
candidate=Path(apkMeta['signed']['path'])
original=project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk'
artifacts={'candidatePath':str(candidate),'durablyListedInR3Manifest':False}
if candidate.exists():
    artifacts['candidateSha256']=sha(candidate)
    artifacts['matchesR3Metadata']=artifacts['candidateSha256']==apkMeta['signed']['sha256']
    with zipfile.ZipFile(candidate) as new, zipfile.ZipFile(original) as old:
        key='assets/flutter_assets/kernel_blob.bin'
        artifacts['dartKernel']={'bytes':len(new.read(key)),'newSha256':hashlib.sha256(new.read(key)).hexdigest(),
          'baselineSha256':hashlib.sha256(old.read(key)).hexdigest(),'sameAsBaseline':new.read(key)==old.read(key)}
        lens=next(n for n in new.namelist() if n.endswith('/lens-assets.tgz'))
        data=new.read(lens)
        with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as tar:
            members=[m for m in tar.getmembers() if m.isfile()]
            artifacts['apkLens']={'sha256':hashlib.sha256(data).hexdigest(),'files':len(members),
                                  'topLevelFileCounts':dict(Counter(m.name.split('/')[0] for m in members))}
    if sha(candidate)!=artifacts['candidateSha256']: raise ValueError('Live artifact changed during audit')
else:
    artifacts['candidateCurrentState']='UNKNOWN: temporary file no longer accessible; metadata alone not a binary verification'
assets=[]
for p in ds2.rglob('*.tgz'):
    with tarfile.open(p,'r:gz') as tar:
        files=[m for m in tar.getmembers() if m.isfile()]
        assets.append({'path':str(p),'sha256':sha(p),'files':len(files),
                       'topLevelFileCounts':dict(Counter(m.name.split('/')[0] for m in files))})
artifacts['durableTgz']=assets
artifacts['noticeRows']=json.loads((ds2/'checks/patches-r3.json').read_text(encoding='utf-8'))['noticeAsset']['added']
(out/'DS2-ARTIFACT-AUDIT.json').write_text(json.dumps(artifacts,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'receipts':result,'candidateKernelSame':artifacts.get('dartKernel',{}).get('sameAsBaseline'),
                  'noticeMissingCount':sum(r.get('status')=='NOTICE_TEXT_MISSING' for r in artifacts['noticeRows'])},indent=2))
