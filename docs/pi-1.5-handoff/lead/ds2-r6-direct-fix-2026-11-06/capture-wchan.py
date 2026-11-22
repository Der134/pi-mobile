import json
import subprocess
import time
from pathlib import Path

adb = 'D:/Android/sdk/platform-tools/adb.exe'
prefix = [adb, '-s', 'emulator-5610', 'shell', 'run-as', 'com.pipocket.pipoc.codexlifecycle.debug']
result = {'observedAtUnix': time.time(), 'serial': 'emulator-5610', 'commands': []}
for pid in (7701, 7740):
    for leaf in ('stat', 'status', 'wchan', 'cmdline'):
        cmd = prefix + ['cat', f'/proc/{pid}/{leaf}']
        p = subprocess.run(cmd, capture_output=True, timeout=20)
        result['commands'].append({'pid': pid, 'leaf': leaf, 'argv': cmd, 'exit': p.returncode, 'stdout': p.stdout.decode('utf8', 'replace').replace('\0', ' '), 'stderr': p.stderr.decode('utf8', 'replace')})
out = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic') / ('wchan-' + str(time.time_ns()) + '.json')
with out.open('x', encoding='utf8') as f:
    json.dump(result, f, indent=2)
print(out)
