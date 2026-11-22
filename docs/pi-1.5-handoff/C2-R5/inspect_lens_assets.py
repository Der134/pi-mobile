import json
from pathlib import Path

out=Path(__file__).resolve().parent
task=Path((out/'temp-path.txt').read_text(encoding='utf-8').strip())
npm=task/'fixed-npm/npm'
graph=json.loads((out/'lens-lock-graph.json').read_text(encoding='utf-8'))
selected=[r for r in graph['packages'] if r['present_in_fixed_archive'] and r['os'] is None]
rows=[]
for r in selected:
    base=npm/r['lock_path']
    files=[p for p in base.rglob('*') if p.is_file() and not p.is_symlink()]
    links=[p.relative_to(npm).as_posix() for p in base.rglob('*') if p.is_symlink()]
    rows.append({'lock_path':r['lock_path'],'version':r['version'],'files':len(files),'bytes':sum(p.stat().st_size for p in files),'symlinks':links})
result={'scope':'candidate lock graph packages present in fixed npm and without OS restriction; not verified runtime closure','packages':rows}
(out/'lens-asset-candidates.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('packages',len(rows),'files',sum(r['files'] for r in rows),'bytes',sum(r['bytes'] for r in rows),'symlinks',sum(len(r['symlinks']) for r in rows))
