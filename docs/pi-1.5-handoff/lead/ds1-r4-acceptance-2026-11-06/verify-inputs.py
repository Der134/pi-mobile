from pathlib import Path
import hashlib,json
out=Path(__file__).parent
base=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers')
expected={'DS1-after-lead16-R4':'57ccbe4de37a279f2736e53f6a47e6f237396b3fe4cd99ea4fa3d0eea42c4906',
          'DS-R-02':'019dce18b8f1a0a0660bf450f76cf208d9e5b1ebea17e2be9d1834ba3d542f81'}
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
records={}
for name,value in expected.items():
    d=base/name;m=d/'SHA256.json'
    if sha(m)!=value:raise ValueError('Manifest changed')
    data=json.loads(m.read_text(encoding='utf8'))
    exclusions={r['path'] for r in data.get('excluded',[])} or {'SHA256.json'}
    total=0
    for reading in range(2):
        for rel,row in data['files'].items():
            p=(d/rel).resolve();p.relative_to(d.resolve())
            wanted=row.get('sha256') if isinstance(row,dict) else row
            if sha(p)!=wanted:raise ValueError('Member mismatch: '+rel)
            if reading==0:total+=p.stat().st_size
    actual={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()}
    if actual!=set(data['files'])|exclusions:raise ValueError('Unexpected files')
    if total!=data['totalBytes']:raise ValueError('Declared bytes mismatch')
    records[name]={'manifestSha256':value,'listed':len(data['files']),'actual':len(actual),'listedBytes':total,
                   'exclusions':{rel:sha(d/rel) for rel in sorted(exclusions)},'doubleRead':'MATCH'}
(out/'INPUT-VERIFY.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf8')
print(json.dumps(records,indent=2))
