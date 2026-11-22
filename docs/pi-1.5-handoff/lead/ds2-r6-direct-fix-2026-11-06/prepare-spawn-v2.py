import hashlib
import json
import pathlib
import re
import subprocess
import time
import uuid

base = pathlib.Path(__file__).resolve().parent
adb = 'D:/Android/sdk/platform-tools/adb.exe'
serial = 'emulator-5610'
package = 'com.pipocket.pipoc.codexlensv6.debug'
private = 'files/probe-spawn-0a5c31e9b24d489cbf7e02a934c76d81'
workspace = '/storage/emulated/0/Android/data/' + package + '/files/ds2-probe-7e0f19abc8a94a22b497eb60fc97ad83'
expected_event = '729ed94fbc418bf0747eaf853fff19b33bf4d0aca6b203696cb77c1c1ac1c50f'
old_core = '0a86068e21bb2f136bc35b4b36b10bb89753763f4d5b5e6341e2c56435060911'
new_core = '6fd5b7d19ee9e37be0982d63575c1c3c93c461e37e2064a1a210705cfc78e3db'
steps = []
def run(args, data=None):
    cmd = [adb, '-s', serial, *args]
    p = subprocess.run(cmd, input=data, capture_output=True, timeout=60)
    stdout, stderr = p.stdout.decode('utf-8', 'replace'), p.stderr.decode('utf-8', 'replace')
    steps.append({'argv': cmd, 'exit': p.returncode, 'stdout': stdout, 'stderr': stderr})
    if p.returncode:
        raise RuntimeError('failed: ' + repr(args))
    return stdout.strip()
try:
    if run(['shell', 'getprop', 'ro.kernel.qemu']) != '1':
        raise RuntimeError('not an emulator')
    pkg = run(['shell', 'dumpsys', 'package', package])
    if not re.search(r'\b(?:appId|userId)=10219\b', pkg):
        raise RuntimeError('unexpected package uid')
    if run(['shell', 'sha256sum', workspace + '/sample.ts']).split()[0] != 'd68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6':
        raise RuntimeError('sample is not restored')
    if run(['shell', 'sha256sum', workspace + '/device-events.jsonl']).split()[0] != expected_event:
        raise RuntimeError('event stream differs from archived bytes')
    core_bytes = (base / 'heartbeat-diagnostic/spawn-preload-v2/trace-core.cjs').read_bytes()
    if hashlib.sha256(core_bytes).hexdigest() != new_core:
        raise RuntimeError('host v2 core hash mismatch')
    run(['shell', 'am', 'force-stop', package])
    for _ in range(30):
        rows = run(['shell', 'ps', '-A', '-o', 'USER,PID,PPID,STAT,NAME']).splitlines()
        remaining = [x for x in rows if x.split() and x.split()[0] == 'u0_a219']
        if not remaining:
            break
        time.sleep(1)
    else:
        raise RuntimeError('debug package processes did not stop')
    info = run(['shell', 'run-as', package, 'stat', '-c', '%u:%F', private])
    if info != '10219:directory':
        raise RuntimeError('unexpected private directory identity')
    if run(['shell', 'run-as', package, 'sha256sum', private + '/trace-core.cjs']).split()[0] != old_core:
        raise RuntimeError('unexpected old diagnostic core')
    run(['shell', 'run-as', package, 'cp', private + '/trace-core.cjs', private + '/trace-core-v1-preserved.cjs'])
    if run(['shell', 'run-as', package, 'sha256sum', private + '/trace-core-v1-preserved.cjs']).split()[0] != old_core:
        raise RuntimeError('old core backup mismatch')
    temp = private + '/trace-core-v2-new.cjs'
    run(['exec-in', 'run-as', package, 'sh', '-c', 'umask 077; cat > ' + temp], core_bytes)
    if run(['shell', 'run-as', package, 'sha256sum', temp]).split()[0] != new_core:
        raise RuntimeError('new core device hash mismatch')
    run(['shell', 'run-as', package, 'mv', temp, private + '/trace-core.cjs'])
    if run(['shell', 'run-as', package, 'sha256sum', private + '/trace-core.cjs']).split()[0] != new_core:
        raise RuntimeError('installed core hash mismatch')
    nonce = uuid.uuid4().hex
    archived = workspace + '/device-events.completed-' + nonce + '.jsonl'
    run(['shell', 'mv', '-n', workspace + '/device-events.jsonl', archived])
    if run(['shell', 'sha256sum', archived]).split()[0] != expected_event:
        raise RuntimeError('event archive mismatch')
    outdir = pathlib.Path('D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1') / ('spawn-v2-ids-' + nonce)
    outdir.mkdir(exist_ok=False)
    values = {'run-id.txt': uuid.uuid4().hex, 'run-nonce.txt': uuid.uuid4().hex + uuid.uuid4().hex,
              'series-id.txt': uuid.uuid4().hex}
    for filename, value in values.items():
        p = outdir / filename
        p.write_text(value + '\n', encoding='ascii', newline='\n')
        run(['push', str(p), workspace + '/' + filename])
        if run(['shell', 'sha256sum', workspace + '/' + filename]).split()[0] != hashlib.sha256(p.read_bytes()).hexdigest():
            raise RuntimeError('run identity mismatch')
    record = {'status': 'PASS', 'error': None, 'archived_events': archived, 'identity': values}
except Exception as exc:
    record = {'status': 'FAILED', 'error': str(exc)}
record.update(at_unix=time.time(), steps=steps)
target = base / 'lens-v6-raw/SPAWN-V2-PREPARE.json'
with target.open('x', encoding='utf-8') as out:
    json.dump(record, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps({k: v for k, v in record.items() if k != 'steps'}, ensure_ascii=False))
raise SystemExit(0 if record['status'] == 'PASS' else 1)
