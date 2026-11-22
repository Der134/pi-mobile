import json
import re
import subprocess
import time
from pathlib import Path

prefix = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'shell', 'run-as', 'com.pipocket.pipoc.codexlifecycle.debug']
def read(pid, leaf):
    p = subprocess.run(prefix + ['cat', f'/proc/{pid}/{leaf}'], capture_output=True, timeout=20, check=True)
    return p.stdout.decode('utf8', 'strict')
for pid, expected_start, expected_parent in ((7701, '184927', '7627'), (7740, '187702', '7701')):
    stat = read(pid, 'stat')
    fields = stat[stat.rfind(')')+2:].split()
    status = read(pid, 'status')
    cmdline = read(pid, 'cmdline')
    if len(fields) < 20 or fields[1] != expected_parent or fields[19] != expected_start or not re.search(r'^Uid:\s+10218\s+10218\s+10218\s+10218', status, re.M) or 'libnode.so' not in cmdline or 'com.pipocket.pipoc.codexlifecycle.debug' not in cmdline:
        raise SystemExit(f'identity mismatch for {pid}; no signal sent')
p = subprocess.run(prefix + ['kill', '-KILL', '7740'], capture_output=True, timeout=20)
record = {'atUnix': time.time(), 'serial': 'emulator-5610', 'uid': 10218, 'parent': {'pid': 7701, 'starttime': '184927'}, 'child': {'pid': 7740, 'starttime': '187702'}, 'signal': 'KILL', 'exit': p.returncode, 'stdout': p.stdout.decode('utf8', 'replace'), 'stderr': p.stderr.decode('utf8', 'replace')}
out = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic/child-intervention.json')
with out.open('x', encoding='utf8') as f:
    json.dump(record, f, indent=2)
if p.returncode:
    raise SystemExit('signal failed; not retried')
print(json.dumps(record))
