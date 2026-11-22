import hashlib, json, pathlib
out=pathlib.Path(__file__).resolve().parent
root=out.parents[2]
temp=pathlib.Path((out/'temp-path.txt').read_text().strip())
repo=temp/'repo'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
old=json.loads((out.parent/'C3/inputs.json').read_text(encoding='utf8'))
res=[]
for e in old:
    p=root/e['path']
    actual=sha(p) if p.is_file() else None
    res.append({'path':e['path'],'expected':e['sha256'],'actual':actual,'match':actual==e['sha256']})
(out/'prior-input-check.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
skip={'.git','.dart_tool','build','.gradle'}
rows=[]
for p in repo.rglob('*'):
    if not p.is_file() or any(x in skip for x in p.relative_to(repo).parts): continue
    if p.name.lower()=='auth.json': raise RuntimeError('unexpected auth.json')
    rows.append({'path':p.relative_to(repo).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
rows.sort(key=lambda x:x['path'])
(out/'candidate-files.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
print('prior inputs',len(res),'changed',sum(not x['match'] for x in res),'candidate files',len(rows))
