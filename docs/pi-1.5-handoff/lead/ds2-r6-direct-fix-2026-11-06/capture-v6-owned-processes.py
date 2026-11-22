import json
import pathlib
import subprocess
import time

adb = 'D:/Android/sdk/platform-tools/adb.exe'
serial = 'emulator-5610'
package = 'com.pipocket.pipoc.codexlensv6.debug'
base = [adb, '-s', serial, 'shell']
p = subprocess.run(base + ['ps', '-A', '-o', 'UID,PID,PPID,ARGS'], capture_output=True, timeout=30, check=True)
rows = [line for line in p.stdout.decode('utf-8', 'replace').splitlines()
        if line.split() and line.split()[0] == '10219']
items = []
for row in rows:
    parts = row.split(None, 3)
    pid = parts[1]
    if not pid.isdigit():
        raise SystemExit('unexpected process list')
    values = {}
    for name in ('stat', 'wchan'):
        result = subprocess.run(base + ['run-as', package, 'cat', '/proc/' + pid + '/' + name],
                                capture_output=True, timeout=20)
        values[name] = {'exit': result.returncode, 'stdout': result.stdout.decode('utf-8', 'replace'),
                        'stderr': result.stderr.decode('utf-8', 'replace')}
    items.append({'ps': row, 'proc': values})
out = pathlib.Path(__file__).resolve().parent / 'lens-v6-raw' / ('spawn-processes-' + str(time.time_ns()) + '.json')
with out.open('x', encoding='utf-8') as f:
    json.dump({'serial': serial, 'uid': 10219, 'processes': items}, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'path': str(out), 'pids': [x['ps'].split()[1] for x in items]}, ensure_ascii=False))
