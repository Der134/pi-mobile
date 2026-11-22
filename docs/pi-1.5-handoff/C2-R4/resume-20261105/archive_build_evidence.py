import hashlib,json,shutil,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
for n in (1,2):
 src=task/('build-'+str(n)); dest=out/('build-evidence-'+str(n));dest.mkdir()
 for p in src.iterdir():
  if p.is_file():shutil.copyfile(p,dest/p.name)
archive=out/'cargo-offline-registry.tar'
with tarfile.open(archive,'w') as t:
 for part in ('cache','index'):
  p=task/'cargo/registry'/part
  if not p.is_dir():raise SystemExit('missing '+str(p))
  t.add(p,arcname='registry/'+part,recursive=True)
h=hashlib.sha256()
with archive.open('rb') as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
(out/'cargo-offline-registry.json').write_text(json.dumps({'file':archive.name,'sha256':h.hexdigest(),'bytes':archive.stat().st_size,'content':'CARGO_HOME registry/cache and registry/index; no user cargo configuration'},indent=2),encoding='utf-8')
print('registry archive bytes',archive.stat().st_size,'sha256',h.hexdigest())
