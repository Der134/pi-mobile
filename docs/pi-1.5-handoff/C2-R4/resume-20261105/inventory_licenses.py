import hashlib,json,shutil
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
meta=json.loads((task/'build-1/metadata.stdout').read_text(encoding='utf-8'))
licenses=out/'crate-license-texts'
licenses.mkdir(exist_ok=False)
rows=[]
for pkg in meta['packages']:
 root=Path(pkg['manifest_path']).parent
 found=[]
 for p in root.rglob('*'):
  if not p.is_file(): continue
  if p.name.lower().startswith(('license','licence','copying','notice','thirdpartynotice')) and p.stat().st_size<=1048576:
   rel=p.relative_to(root)
   dest=licenses/(pkg['name']+'@'+pkg['version'])/rel
   dest.parent.mkdir(parents=True,exist_ok=True)
   shutil.copyfile(p,dest)
   found.append({'source':str(p),'archived':str(dest.relative_to(out)),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'bytes':dest.stat().st_size})
 rows.append({'name':pkg['name'],'version':pkg['version'],'source':pkg.get('source'),'license':pkg.get('license'),'license_file':pkg.get('license_file'),'repository':pkg.get('repository'),'manifest':pkg['manifest_path'],'files':found})
(out/'crate-license-inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('packages',len(rows),'without license files',sum(not x['files'] for x in rows),'without license metadata',sum(not x['license'] and not x['license_file'] for x in rows))
print('Inventory is evidence, not a legal completeness conclusion.')
