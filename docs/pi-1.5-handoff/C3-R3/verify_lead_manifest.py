import pathlib,json,hashlib
out=pathlib.Path(__file__).parent;root=out.parent/'lead/C1-R2-review'
manifest=json.loads((root/'SHA256.json').read_text(encoding='utf8'));rows=[]
for entry in manifest:
 q=pathlib.PurePosixPath(entry['path'].replace('\\','/'))
 if q.is_absolute() or '..' in q.parts or q.name.lower()=='auth.json':raise RuntimeError('unsafe manifest entry')
 p=root.joinpath(*q.parts)
 if not p.is_file():actual=None
 else:
  h=hashlib.sha256()
  with p.open('rb') as f:
   for b in iter(lambda:f.read(1048576),b''):h.update(b)
  actual=h.hexdigest()
 rows.append({'path':str(q),'expected':entry['sha256'],'actual':actual,'match':actual==entry['sha256']})
(out/'lead-c1r2-manifest-check.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
print('entries',len(rows),'mismatches',sum(not x['match'] for x in rows))
