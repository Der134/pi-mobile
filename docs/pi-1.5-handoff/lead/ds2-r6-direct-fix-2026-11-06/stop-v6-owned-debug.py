import json
import pathlib
import re
import subprocess
import time

adb = 'D:/Android/sdk/platform-tools/adb.exe'
serial = 'emulator-5610'
package = 'com.pipocket.pipoc.codexlensv6.debug'
base = pathlib.Path(__file__).resolve().parent
steps = []

def run(args):
    p = subprocess.run([adb, '-s', serial, *args], capture_output=True, text=True, timeout=30)
    steps.append({'argv': [adb, '-s', serial, *args], 'exit': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr})
    if p.returncode:
        raise RuntimeError('device command failed')
    return p.stdout

try:
    if run(['shell', 'getprop', 'ro.kernel.qemu']).strip() != '1':
        raise RuntimeError('target is not an emulator')
    pkg = run(['shell', 'dumpsys', 'package', package])
    match = re.search(r'\b(?:userId|appId)=(\d+)\b', pkg)
    if not match or int(match.group(1)) != 10219 or package not in pkg:
        raise RuntimeError('package UID does not match expected debug package')
    before = run(['shell', 'ps', '-A', '-o', 'USER,PID,PPID,NAME'])
    run(['shell', 'am', 'force-stop', package])
    time.sleep(2)
    after = run(['shell', 'ps', '-A', '-o', 'USER,PID,PPID,NAME'])
    remaining = [line for line in after.splitlines() if line.split() and line.split()[0] == 'u0_a219']
    if remaining:
        raise RuntimeError('debug UID still has processes: ' + repr(remaining))
    status = 'PASS'
    error = None
except Exception as exc:
    status = 'FAILED'
    error = str(exc)

record = {'status': status, 'error': error, 'serial': serial, 'package': package,
          'at_unix': time.time(), 'steps': steps}
path = base / 'lens-v6-raw/STOP-OWNED-DEBUG-r2.json'
with path.open('x', encoding='utf-8') as out:
    json.dump(record, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps({'status': status, 'error': error, 'record': str(path)}, ensure_ascii=False))
raise SystemExit(0 if status == 'PASS' else 1)
