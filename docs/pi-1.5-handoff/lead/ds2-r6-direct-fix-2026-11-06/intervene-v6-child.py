import json
import re
import subprocess
import time
from pathlib import Path

prefix = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'shell', 'run-as', 'com.pipocket.pipoc.codexlensv6.debug']
records = []
def run(args):
    started = time.time()
    p = subprocess.run(prefix + args, capture_output=True, timeout=20)
    records.append({'argv': prefix + args, 'startUnix': started, 'endUnix': time.time(), 'exit': p.returncode, 'stdout': p.stdout.decode('utf8', 'replace').replace('\0', ' '), 'stderr': p.stderr.decode('utf8', 'replace')})
    if p.returncode:
        raise RuntimeError('identity or signal command failed')
    return p.stdout.decode('utf8', 'strict')
try:
    for pid, expected_start, expected_parent in ((10082, '443263', '9996'), (10374, '455304', '10082')):
        stat = run(['cat', f'/proc/{pid}/stat'])
        fields = stat[stat.rfind(')') + 2:].split()
        status = run(['cat', f'/proc/{pid}/status'])
        cmdline = run(['cat', f'/proc/{pid}/cmdline'])
        run(['cat', f'/proc/{pid}/wchan'])
        if len(fields) < 20 or fields[1] != expected_parent or fields[19] != expected_start or not re.search(r'^Uid:\s+10219\s+10219\s+10219\s+10219', status, re.M) or 'libnode.so' not in cmdline or 'com.pipocket.pipoc.codexlensv6.debug' not in cmdline:
            raise RuntimeError(f'identity mismatch for {pid}; no signal')
    run(['kill', '-KILL', '10374'])
    result = 'signal-sent'
except Exception as e:
    result = 'stopped-on-error: ' + str(e)
out = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-child-intervention.json')
with out.open('x', encoding='utf8') as f:
    json.dump({'result': result, 'records': records}, f, indent=2)
print(result, out)
if result != 'signal-sent':
    raise SystemExit(1)
