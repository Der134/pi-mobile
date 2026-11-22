from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parent
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
manifest=root/'SHA256.json'
if len(sys.argv)>1 and sys.argv[1]=='--write':
 rows=[]
 for p in sorted(root.rglob('*')):
  if p.is_file() and p!=manifest:
   rows.append({'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
 manifest.write_text(json.dumps({'format':'C3-R3 output manifest; excludes itself','files':rows},ensure_ascii=False,indent=2),encoding='utf8')
 print('wrote',len(rows),'output hashes')
else:
 data=json.loads(manifest.read_text(encoding='utf8')); bad=[]
 expected={x['path'] for x in data['files']}
 actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p!=manifest}
 for x in data['files']:
  p=root/x['path']
  if not p.is_file() or p.stat().st_size!=x['bytes'] or digest(p)!=x['sha256']:bad.append(x['path'])
 print(json.dumps({'count':len(data['files']),'mismatch':bad,'added':sorted(actual-expected),'missing':sorted(expected-actual)}))
 if bad or actual!=expected:sys.exit(1)
