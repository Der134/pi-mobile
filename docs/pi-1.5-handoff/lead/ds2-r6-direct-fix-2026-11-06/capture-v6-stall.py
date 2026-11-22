import json
import subprocess
import time
from pathlib import Path

prefix = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'shell', 'run-as', 'com.pipocket.pipoc.codexlensv6.debug']
rows = []
for args in [['cat', 'files/logs/engine-2026-11-06.log'], ['cat', 'files/.pi-lens/sessionstart.log'], *([['cat', f'/proc/{pid}/{leaf}'] for pid in (9553, 9806) for leaf in ('stat', 'status', 'wchan', 'cmdline')])]:
    p = subprocess.run(prefix + args, capture_output=True, timeout=20)
    rows.append({'argv': prefix + args, 'exit': p.returncode, 'stdout': p.stdout.decode('utf8', 'replace').replace('\0', ' '), 'stderr': p.stderr.decode('utf8', 'replace')})
out = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06') / ('lens-v6-stall-' + str(time.time_ns()) + '.json')
with out.open('x', encoding='utf8') as f:
    json.dump({'observedAtUnix': time.time(), 'rows': rows}, f, indent=2)
print(out)
