import pathlib,json,hashlib
out=pathlib.Path(__file__).parent
manifest=json.loads((out/'SHA256.json').read_text(encoding='utf8'))
mismatches=[]
for row in manifest['outputs']:
 p=out.joinpath(*pathlib.PurePosixPath(row['path']).parts)
 h=hashlib.sha256()
 if not p.is_file():mismatches.append([row['path'],'missing']);continue
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 if h.hexdigest()!=row['sha256']:mismatches.append([row['path'],'hash mismatch'])
print('checked',len(manifest['outputs']),'mismatches',len(mismatches))
for r in mismatches:print(r)
if mismatches:raise SystemExit(1)
