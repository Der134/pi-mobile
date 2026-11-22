import pathlib,json,hashlib,zipfile
out=pathlib.Path(__file__).parent;temp=pathlib.Path((out/'temp-path.txt').read_text().strip());repo=temp/'repo'
rows=json.loads((out/'source-before.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
p=out/'candidate-source.zip'
if p.exists():raise RuntimeError('archive already exists')
with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for row in rows:
  path=pathlib.PurePosixPath(row['path'])
  if path.is_absolute() or '..' in path.parts or path.name.lower()=='auth.json':raise RuntimeError('unsafe file '+str(path))
  src=repo.joinpath(*path.parts)
  if not src.is_file() or sha(src)!=row['sha256']:raise RuntimeError('source changed '+str(path))
  z.write(src,path.as_posix())
with zipfile.ZipFile(p) as z:
 if z.testzip():raise RuntimeError('archive corruption')
 data={'sha256':sha(p),'bytes':p.stat().st_size,'entries':len(z.namelist()),'manifest':'source-before.json','integrity':'passed'}
(out/'candidate-archive.json').write_text(json.dumps(data,indent=2),encoding='utf8')
print(json.dumps(data))
