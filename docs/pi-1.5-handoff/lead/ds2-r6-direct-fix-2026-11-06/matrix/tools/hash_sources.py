#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path

fixtures = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6/fixture')
matrix = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix')
paths = [fixtures / n for n in ('matrix-faux.ts', 'fresh-faux.ts', 'sample.ts', 'sample.initial.ts', 'tsconfig.json', 'package.json')]
paths.append(matrix / 'fixtures/mark-late.ts')
out = []
for p in paths:
    b = p.read_bytes()
    out.append({'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()})
expected = {'matrix-faux.ts': 'ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725',
            'mark-late.ts': 'ab29ef72bc63670e1f64be48b5ac87b312ea64711c04f5faff4f9c49628f73cf',
            'sample.initial.ts': 'd68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6',
            'tsconfig.json': '1228ecc4f7b38d9bbd2439b4c6cc51091df22c50f05ce8b4110a1fa53e178e89'}
for row in out:
    want = expected.get(Path(row['path']).name)
    if want and row['sha256'] != want:
        raise ValueError('hash mismatch: ' + row['path'])
dest = matrix / 'checks/FIXTURE-IDENTITIES.json'
with dest.open('x', encoding='utf-8') as f:
    json.dump(out, f, indent=2)
    f.write('\n')
print(json.dumps(out, indent=2))
