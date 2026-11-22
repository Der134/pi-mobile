import hashlib,json,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent
tmp=Path((out/'baseline/location.txt').read_text(encoding='utf-8').strip())
repo=tmp/'repo'
def hfile(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
rows=[]
for p in sorted(repo.rglob('*')):
    if not p.is_file() or '.git' in p.relative_to(repo).parts: continue
    if p.name.lower()=='auth.json': raise RuntimeError('auth.json unexpectedly present')
    rows.append({'path':p.relative_to(repo).as_posix(),'bytes':p.stat().st_size,'sha256':hfile(p)})
(out/'baseline/final-files.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
archive_rows=[]
with tarfile.open(tmp/'tracked.tar') as tar:
    for member in tar:
        if not member.isfile(): continue
        if Path(member.name).name.lower()=='auth.json': raise RuntimeError('auth.json unexpectedly present')
        h=hashlib.sha256()
        with tar.extractfile(member) as f:
            for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
        archive_rows.append({'path':member.name,'bytes':member.size,'sha256':h.hexdigest()})
(out/'baseline/tracked-files.json').write_text(json.dumps(archive_rows,indent=2),encoding='utf-8')
old={x['path']:x for x in archive_rows}; new={x['path']:x for x in rows}
changes=[{'path':k,'before':old.get(k),'after':new.get(k)} for k in sorted(old.keys()|new.keys()) if old.get(k)!=new.get(k)]
(out/'baseline/differences.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
print('tracked',len(archive_rows),'final',len(rows),'changed',len(changes))
