import hashlib, json, pathlib
root=pathlib.Path(__file__).parent
files={}
for p in sorted(root.rglob('*')):
    if p.is_file() and p.name != 'SHA256.json':
        files[p.relative_to(root).as_posix()]={'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
manifest={'excluded':['SHA256.json'],'files':files}
(root/'SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
loaded=json.loads((root/'SHA256.json').read_text(encoding='utf8'))
assert all((root/k).stat().st_size==v['size'] and hashlib.sha256((root/k).read_bytes()).hexdigest()==v['sha256'] for k,v in loaded['files'].items())
print(json.dumps({'count':len(files),'manifestSha256':hashlib.sha256((root/'SHA256.json').read_bytes()).hexdigest()}))
