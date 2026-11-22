import json
import subprocess
import time
from pathlib import Path

adb = 'D:/Android/sdk/platform-tools/adb.exe'
base = [adb, '-s', 'emulator-5610', 'shell']
p = subprocess.run(base + ['ps', '-A', '-o', 'UID,PID,PPID,ARGS'], capture_output=True, timeout=30, check=True)
rows = [line for line in p.stdout.decode('utf8', 'replace').splitlines() if line.split() and line.split()[0] == '10218']
items = []
for line in rows:
    fields = line.split(None, 3)
    pid = fields[1]
    if not pid.isdigit():
        raise SystemExit('unexpected ps format')
    r = subprocess.run(base + ['run-as', 'com.pipocket.pipoc.codexlifecycle.debug', 'cat', '/proc/' + pid + '/stat'], capture_output=True, timeout=20)
    items.append({'ps': line, 'statExit': r.returncode, 'stat': r.stdout.decode('utf8', 'replace'), 'statStderr': r.stderr.decode('utf8', 'replace')})
out = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06') / ('processes-' + str(time.time_ns()) + '.json')
with out.open('x', encoding='utf8') as f:
    json.dump({'serial': 'emulator-5610', 'uid': 10218, 'processes': items}, f, indent=2)
print(out)
