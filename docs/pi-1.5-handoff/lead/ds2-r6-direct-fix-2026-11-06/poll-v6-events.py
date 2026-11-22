import hashlib
import json
import subprocess
import time
import uuid
from pathlib import Path

event = '/storage/emulated/0/Android/data/com.pipocket.pipoc.codexlensv6.debug/files/ds2-probe-7e0f19abc8a94a22b497eb60fc97ad83/device-events.jsonl'
root = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-raw')
root.mkdir(exist_ok=True)
p = subprocess.run(['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'exec-out', 'cat', event], capture_output=True, timeout=20)
if p.returncode or not p.stdout:
    print(json.dumps({'result': 'NOT_YET_CAPTURED', 'exit': p.returncode, 'stderr': p.stderr.decode('utf8', 'replace')[-300:]}))
    raise SystemExit(2)
name = str(time.time_ns()) + '-' + uuid.uuid4().hex
out = root / (name + '.jsonl')
with out.open('xb') as f:
    f.write(p.stdout)
digest = hashlib.sha256(p.stdout).hexdigest()
if hashlib.sha256(out.read_bytes()).hexdigest() != digest:
    raise SystemExit('raw snapshot hash mismatch')
with (root / (name + '.json')).open('x', encoding='utf8') as f:
    json.dump({'device': 'emulator-5610', 'source': event, 'observedAtUnix': time.time(), 'bytes': len(p.stdout), 'sha256': digest}, f, indent=2)
print(json.dumps({'path': str(out), 'bytes': len(p.stdout), 'sha256': digest}))
