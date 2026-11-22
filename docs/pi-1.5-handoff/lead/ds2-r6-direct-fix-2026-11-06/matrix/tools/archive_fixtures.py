#!/usr/bin/env python3
"""Preserve read-only probe fixtures with hash checking, without device access."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import uuid

source = Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/device-config/mark-late.ts')
root = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix')
destination = root / 'fixtures/mark-late.ts'
want = 'ab29ef72bc63670e1f64be48b5ac87b312ea64711c04f5faff4f9c49628f73cf'
raw = source.read_bytes()
got = hashlib.sha256(raw).hexdigest()
if len(raw) != 11042 or got != want:
    raise ValueError('retained DS2 fixture differs from R6 recorded identity')
base = Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
work = base / ('lead-ds2-fixture-' + uuid.uuid4().hex)
work.mkdir()
(work / 'mark-late.ts').write_bytes(raw)
destination.parent.mkdir(parents=True, exist_ok=True)
with destination.open('xb') as f:
    f.write((work / 'mark-late.ts').read_bytes())
    f.flush()
    os.fsync(f.fileno())
if destination.read_bytes() != raw:
    raise IOError('destination readback differs')
report = {'source': str(source), 'destination': str(destination), 'bytes': len(raw), 'sha256': got}
checks = root / 'checks/FIXTURE-ARCHIVE.json'
with checks.open('x', encoding='utf-8') as f:
    json.dump(report, f, indent=2)
    f.write('\n')
if work.resolve().parent != base:
    raise RuntimeError('unexpected task root')
shutil.rmtree(work)
with (root / 'checks/CLEANUP-FIXTURE-ARCHIVE.json').open('x', encoding='utf-8') as f:
    json.dump({'owned_task_root': str(work), 'absent_after': not work.exists()}, f, indent=2)
    f.write('\n')
print(json.dumps(report, indent=2))
