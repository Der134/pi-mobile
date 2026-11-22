import hashlib
import json
import subprocess
import time
import uuid
from pathlib import Path

adb = 'D:/Android/sdk/platform-tools/adb.exe'
event = '/storage/emulated/0/Android/data/com.pipocket.pipoc.codexlifecycle.debug/files/ds2-probe-f437329f402a4910a26cdaaf93f676c1/device-events.jsonl'
root = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix-raw')
root.mkdir(exist_ok=True)
deadline = time.monotonic() + 25
while time.monotonic() < deadline:
    p = subprocess.run([adb, '-s', 'emulator-5610', 'exec-out', 'cat', event], capture_output=True, timeout=10)
    if p.returncode == 0 and p.stdout:
        name = str(time.time_ns()) + '-' + uuid.uuid4().hex
        output = root / (name + '.jsonl')
        with output.open('xb') as f:
            f.write(p.stdout)
        digest = hashlib.sha256(p.stdout).hexdigest()
        if hashlib.sha256(output.read_bytes()).hexdigest() != digest:
            raise RuntimeError('raw event snapshot readback mismatch')
        with (root / (name + '.json')).open('x', encoding='utf8') as f:
            json.dump({'device': 'emulator-5610', 'source': event, 'atUnix': time.time(), 'bytes': len(p.stdout), 'sha256': digest, 'exit': p.returncode}, f, indent=2)
        print(json.dumps({'path': str(output), 'bytes': len(p.stdout), 'sha256': digest}))
        break
    time.sleep(3)
else:
    print('no event bytes during this interval; no success asserted')
