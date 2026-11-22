import pathlib,json,hashlib
r=pathlib.Path(__file__).parent;h=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff');out=r/'evidence/retained';out.mkdir();names=['C1/oauth/reject-file.json','C1/oauth/reject-custom.json','C1/oauth/auto-cimd.json','C1-R2/header-hook-r2/normal.json','C1-R2/header-hook-r2/remove.json','C1-R2/identity-r2/result.json'];records=[]
for name in names:
 p=h/name;value=json.loads(p.read_text());q=out/name.replace('/','__');q.write_bytes(p.read_bytes());records.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'copy':q.relative_to(r/'evidence').as_posix(),'newCalls':0,'keys':list(value) if isinstance(value,dict) else 'array'})
(out/'index.json').write_text(json.dumps(records,indent=2));print([(x['path'].split('/')[-1],x['keys']) for x in records])
