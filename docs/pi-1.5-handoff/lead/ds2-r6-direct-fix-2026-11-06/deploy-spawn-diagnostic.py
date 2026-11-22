import hashlib
import json
import pathlib
import subprocess
import time

base = pathlib.Path(__file__).resolve().parent
adb = 'D:/Android/sdk/platform-tools/adb.exe'
serial = 'emulator-5610'
package = 'com.pipocket.pipoc.codexlensv6.debug'
name = 'probe-spawn-0a5c31e9b24d489cbf7e02a934c76d81'
relative = 'files/' + name
hashes = {'preload.cjs': '1e5877dcb7d6f302ddeb95b260bf54ffdfa80a4fc56460404a9168479fb3723b',
          'trace-core.cjs': '0a86068e21bb2f136bc35b4b36b10bb89753763f4d5b5e6341e2c56435060911'}
steps = []

def run(args, data=None):
    result = subprocess.run([adb, '-s', serial, *args], input=data, capture_output=True, timeout=60)
    steps.append({'argv': [adb, '-s', serial, *args], 'exit': result.returncode,
                  'stdout': result.stdout.decode('utf-8', 'replace'), 'stderr': result.stderr.decode('utf-8', 'replace')})
    if result.returncode:
        raise RuntimeError('command failed: ' + repr(args))
    return result.stdout.decode('utf-8', 'replace').strip()

try:
    if run(['shell', 'getprop', 'ro.kernel.qemu']) != '1':
        raise RuntimeError('not an emulator')
    procs = run(['shell', 'ps', '-A', '-o', 'USER,PID,PPID,STAT,NAME'])
    if any(row.split() and row.split()[0] == 'u0_a219' for row in procs.splitlines()):
        raise RuntimeError('debug package processes still alive')
    for filename, expected in hashes.items():
        data = (base / 'spawn-diagnostic-build' / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise RuntimeError('host source hash mismatch: ' + filename)
    run(['shell', 'run-as', package, 'mkdir', relative])
    stat = run(['shell', 'run-as', package, 'stat', '-c', '%u:%F', relative])
    if stat != '10219:directory':
        raise RuntimeError('unexpected directory identity: ' + stat)
    for filename, expected in hashes.items():
        data = (base / 'spawn-diagnostic-build' / filename).read_bytes()
        # The path and file names are fixed constants and the directory was just created.
        run(['exec-in', 'run-as', package, 'sh', '-c', 'umask 077; cat > ' + relative + '/' + filename], data)
        actual = run(['shell', 'run-as', package, 'sha256sum', relative + '/' + filename]).split()[0]
        if actual != expected:
            raise RuntimeError('device hash mismatch: ' + filename)
    status, error = 'PASS', None
except Exception as exc:
    status, error = 'FAILED', str(exc)

record = {'at_unix': time.time(), 'status': status, 'error': error, 'steps': steps,
          'scope': 'owned debug package on dedicated emulator', 'relative_directory': relative}
target = base / 'spawn-diagnostic-build/DEVICE-DEPLOY.json'
with target.open('x', encoding='utf-8') as out:
    json.dump(record, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps({'status': status, 'error': error, 'record': str(target)}, ensure_ascii=False))
raise SystemExit(0 if status == 'PASS' else 1)
