import hashlib
import json
from pathlib import Path

out = Path(__file__).resolve().parent
task = Path((out/'temp-path.txt').read_text(encoding='utf-8').strip())
npm = task/'fixed-npm/npm'
lockfile = npm/'package-lock.json'
lock = json.loads(lockfile.read_text(encoding='utf-8'))['packages']
def resolve(parent, dependency):
    current = parent
    while True:
        candidate = (current + '/' if current else '') + 'node_modules/' + dependency
        if candidate in lock: return candidate
        marker = current.rfind('/node_modules/')
        if marker < 0:
            if current.startswith('node_modules/'): current = ''
            else: return None
        else: current = current[:marker]
queue = ['node_modules/pi-lens']
seen = set()
rows = []
while queue:
    key = queue.pop(0)
    if key in seen: continue
    seen.add(key)
    record = lock[key]
    deps = []
    optional = record.get('optionalDependencies',{})
    for name, spec in sorted({**record.get('dependencies',{}), **optional}.items()):
        target = resolve(key,name)
        deps.append({'name':name,'spec':spec,'optional':name in optional,'target':target})
        if target and target not in seen: queue.append(target)
    package = npm/key
    notices = []
    if package.is_dir():
        for p in sorted(package.iterdir()):
            if p.is_file() and p.name.lower().startswith(('license','licence','copying','notice','copyright')):
                notices.append({'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    rows.append({'lock_path':key,'version':record.get('version'),'resolved':record.get('resolved'),'integrity':record.get('integrity'),'license':record.get('license'),'os':record.get('os'),'cpu':record.get('cpu'),'present_in_fixed_archive':package.is_dir(),'root_notice_files':notices,'dependencies':deps,'peer_dependencies':record.get('peerDependencies',{})})
result = {'scope':'package-lock dependency and optional dependency graph rooted at pi-lens; not actual linked or distributed closure', 'package_lock_sha256':hashlib.sha256(lockfile.read_bytes()).hexdigest(),'count':len(rows),'packages':rows}
(out/'lens-lock-graph.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print('lock graph nodes',len(rows),'not present',sum(not r['present_in_fixed_archive'] for r in rows),'unresolved edges',sum(d['target'] is None for r in rows for d in r['dependencies']))
