import hashlib
import json
import subprocess
import time
from pathlib import Path

adb = 'D:/Android/sdk/platform-tools/adb.exe'
base = [adb, '-s', 'emulator-5610', 'shell', 'run-as', 'com.pipocket.pipoc.codexlifecycle.debug']
root = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
data = {'pid': 6428, 'observedAtUnix': time.time(), 'commands': []}
for args in [['cat', '/proc/6428/stat'], ['cat', '/proc/6428/status'], ['cat', '/proc/6428/cmdline'], ['readlink', '/proc/6428/cwd'], ['cat', 'files/logs/engine-2026-11-06.log']]:
    p = subprocess.run(base + args, capture_output=True, timeout=20)
    raw = p.stdout
    data['commands'].append({'args': args, 'exit': p.returncode, 'stdout': raw.decode('utf-8', 'replace').replace('\0', ' '), 'stderr': p.stderr.decode('utf-8', 'replace'), 'stdoutSha256': hashlib.sha256(raw).hexdigest()})
out = root / ('orphan-' + str(time.time_ns()) + '.json')
out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
print(str(out))
