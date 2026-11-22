import hashlib
import json
from pathlib import Path

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
root = task / 'fixed-npm/npm/node_modules'
rows = []
for manifest in sorted(root.rglob('package.json')):
    # Record package roots, not package.json files inside test fixtures.
    parts = manifest.relative_to(root).parts
    if len(parts) > 3 or (len(parts) == 3 and not parts[0].startswith('@')):
        continue
    try:
        data = json.loads(manifest.read_text(encoding='utf-8'))
    except (UnicodeError, json.JSONDecodeError):
        continue
    notices = []
    for p in sorted(manifest.parent.iterdir()):
        if p.is_file() and p.name.lower().startswith(('license', 'licence', 'copying', 'notice', 'copyright')):
            notices.append({'name':p.name, 'sha256':hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes':p.stat().st_size})
    rows.append({'path':manifest.parent.relative_to(root).as_posix(), 'name':data.get('name'), 'version':data.get('version'), 'license_declared':data.get('license'), 'repository':data.get('repository'), 'package_json_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(), 'root_notice_files':notices})
result = {'scope':'top-level package inventory in fixed npm archive; not a final link or distribution closure', 'count':len(rows), 'packages':rows}
(out / 'npm-inventory.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print('packages', len(rows), 'without root notice', sum(not r['root_notice_files'] for r in rows))
