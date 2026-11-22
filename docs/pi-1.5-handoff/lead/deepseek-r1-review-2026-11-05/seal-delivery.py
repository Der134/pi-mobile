from pathlib import Path
import datetime
import hashlib
import json

out = Path(__file__).resolve().parent
manifest = out / 'SHA256.json'
files = sorted((p for p in out.rglob('*') if p.is_file() and p != manifest), key=lambda p: p.relative_to(out).as_posix())
rows = [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
data = {'at': datetime.datetime.now().astimezone().isoformat(), 'selfIncluded': False, 'scope': 'leader independent R1 reviews, narrow patches and standalone R2 prompts', 'files': rows}
manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
for repeat in range(2):
    current = {p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file() and p != manifest}
    assert current == {r['path'] for r in rows}
    for row in rows:
        p = out / row['path']
        assert p.stat().st_size == row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest() == row['sha256'], (repeat, row['path'])
print(json.dumps({'members': len(rows), 'bytes': sum(r['bytes'] for r in rows), 'doubleReadAllMatch': True, 'manifestSha256': hashlib.sha256(manifest.read_bytes()).hexdigest(), 'manifest': str(manifest)}))
