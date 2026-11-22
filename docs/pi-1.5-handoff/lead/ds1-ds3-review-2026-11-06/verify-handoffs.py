import hashlib
import json
from pathlib import Path

base = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers')
result = {}
for name in ('DS1-after-lead16', 'DS3-after-lead16'):
    root = base / name
    manifest = json.loads((root / 'SHA256.json').read_text(encoding='utf-8'))
    entries = manifest['entries'] if name.startswith('DS1') else [
        {'path': p, 'sha256': h} for p, h in manifest['files'].items()]
    rounds = []
    for _ in range(2):
        bad = []
        for e in entries:
            p = root / e['path']
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            if h != e['sha256'] or ('bytes' in e and p.stat().st_size != e['bytes']):
                bad.append(e['path'])
        rounds.append(bad)
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    listed = {e['path'].replace('\\', '/') for e in entries}
    unlisted = sorted(actual - listed)
    result[name] = {'entries': len(entries), 'actualFiles': len(actual),
                    'mismatches': rounds, 'unlisted': {
                        p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in unlisted}}
out = Path(__file__).with_name('HANDOFF-VERIFY.json')
out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
