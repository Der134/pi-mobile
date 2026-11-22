import base64,hashlib,json,shutil,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
root=Path(r'F:\workspace\pi-mobile')
offline=root/'docs/pi-1.5-handoff/lead/C2-R3-review/offline-lsp'
stage=task/'lsp-fixture';stage.mkdir()
for x in json.loads((offline/'PACKAGES.json').read_text(encoding='utf-8')):
 p=offline/x['file']; data=p.read_bytes()
 if hashlib.sha256(data).hexdigest()!=x['sha256'] or 'sha512-'+base64.b64encode(hashlib.sha512(data).digest()).decode()!=x['integrity']:raise SystemExit('npm integrity mismatch')
 dest=stage/x['name'];dest.mkdir()
 with tarfile.open(p,'r:gz') as t:
  members=t.getmembers()
  if any(m.issym() or m.islnk() or not m.name.startswith('package/') for m in members):raise SystemExit('unexpected member')
  for m in members:
   m.name=m.name[len('package/'):]
   if m.name:t.extract(m,dest,filter='data')
libs=stage/'libs';libs.mkdir()
base=Path((out/'baseline/location.txt').read_text(encoding='utf-8').strip())/'repo/app/assets/engine'
for p in base.glob('*.so*'):shutil.copyfile(p,libs/p.name)
probe=(root/'docs/pi-1.5-handoff/C2-R3/lsp_probe.cjs').read_text(encoding='utf-8')
needle="const env = { PATH: process.env.PATH || '',"
if needle not in probe:raise SystemExit('probe pattern mismatch')
probe=probe.replace(needle,"const env = { LD_LIBRARY_PATH: process.env.LD_LIBRARY_PATH || '', PATH: process.env.PATH || '',",1)
(stage/'lsp_probe.cjs').write_text(probe,encoding='utf-8')
archive=out/'android-lsp-fixture.tar'
with tarfile.open(archive,'w') as t:
 for p in stage.iterdir():t.add(p,arcname=p.name)
h=hashlib.sha256()
with archive.open('rb') as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
(out/'android-lsp-fixture.json').write_text(json.dumps({'file':archive.name,'bytes':archive.stat().st_size,'sha256':h.hexdigest(),'probe_change':'Pass LD_LIBRARY_PATH through to child for embedded node dynamic libraries','packages':[{'name':x['name'],'version':x['version'],'sha256':x['sha256']} for x in json.loads((offline/'PACKAGES.json').read_text(encoding='utf-8'))]},indent=2),encoding='utf-8')
print('fixture',archive.stat().st_size,h.hexdigest())
