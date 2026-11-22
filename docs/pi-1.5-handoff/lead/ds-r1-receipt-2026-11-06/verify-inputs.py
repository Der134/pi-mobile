import hashlib
import json
from pathlib import Path

base = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers')
out = Path(__file__).parent
names = ['DS1-after-lead16-R1','DS2-after-lead16-R1','DS3-after-lead16-R1b',
         'DS4-after-lead16-R1/run2-20261106-0525']
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
results = {}
for name in names:
    root = base/name
    manifest = json.loads((root/'SHA256.json').read_text(encoding='utf-8-sig'))
    raw = manifest.get('entries',manifest.get('files'))
    direct = raw is None and all(isinstance(v,dict) and 'sha256' in v for v in manifest.values())
    if direct:
        raw = manifest
    if isinstance(raw,dict):
        rows = [{'path':p,'sha256':v} if isinstance(v,str) else {'path':p,**v} for p,v in raw.items()]
    elif isinstance(raw,list):
        rows = raw
    else:
        raise ValueError('Unknown manifest structure: '+name)
    listed = set()
    for _ in range(2):
        for item in rows:
            relative = item.get('path',item.get('file'))
            target = root/relative
            target.resolve().relative_to(root.resolve())
            expected = item.get('sha256',item.get('hash'))
            if sha(target)!=expected:
                raise ValueError('Input hash mismatch: '+str(target))
            if 'bytes' in item and target.stat().st_size!=item['bytes']:
                raise ValueError('Input bytes mismatch: '+str(target))
            listed.add(relative.replace('\\','/'))
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    results[name] = {'manifestSha256':sha(root/'SHA256.json'),'verifiedRows':len(rows),
        'uniquePaths':len(listed),'actualFiles':len(actual),'doubleReadMismatches':0,
        'unlisted':{p:sha(root/p) for p in sorted(actual-listed)},
        'manifestScope':{} if direct else {k:v for k,v in manifest.items() if k not in ['entries','files']}}
(out/'INPUT-VERIFY.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:{a:b for a,b in v.items() if a!='manifestScope'} for k,v in results.items()},ensure_ascii=False,indent=2))
