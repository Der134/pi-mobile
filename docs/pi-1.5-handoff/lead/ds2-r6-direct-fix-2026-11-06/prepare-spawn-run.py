import hashlib
import json
import pathlib
import subprocess
import time
import uuid

base = pathlib.Path(__file__).resolve().parent
adb = 'D:/Android/sdk/platform-tools/adb.exe'
serial = 'emulator-5610'
root = '/storage/emulated/0/Android/data/com.pipocket.pipoc.codexlensv6.debug/files/ds2-probe-7e0f19abc8a94a22b497eb60fc97ad83'
old = '67412ac5de39e0669e5cb6316e061b8f0a0dfa5a2f19a265a19201dce7f51bcd'
outdir = pathlib.Path('D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1/spawn-run-identities')
steps = []
def run(args):
    cmd = [adb, '-s', serial, *args]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    steps.append({'argv': cmd, 'exit': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr})
    if p.returncode:
        raise RuntimeError('failed: ' + repr(args))
    return p.stdout.strip()
try:
    if run(['shell', 'getprop', 'ro.kernel.qemu']) != '1':
        raise RuntimeError('not an emulator')
    if any(x.split() and x.split()[0] == 'u0_a219' for x in run(['shell', 'ps', '-A', '-o', 'USER,PID,PPID,STAT,NAME']).splitlines()):
        raise RuntimeError('debug app still running')
    before = run(['shell', 'sha256sum', root + '/device-events.jsonl']).split()[0]
    if before != old:
        raise RuntimeError('existing event bytes differ from archived final snapshot')
    suffix = uuid.uuid4().hex
    dest = root + '/device-events.completed-' + suffix + '.jsonl'
    # Destination is a freshly generated name, under the exact owned project directory.
    run(['shell', 'mv', '-n', root + '/device-events.jsonl', dest])
    after = run(['shell', 'sha256sum', dest]).split()[0]
    if after != old:
        raise RuntimeError('archived device events differ')
    outdir.mkdir(exist_ok=False)
    values = {'run-id.txt': uuid.uuid4().hex, 'run-nonce.txt': uuid.uuid4().hex + uuid.uuid4().hex,
              'series-id.txt': uuid.uuid4().hex}
    for name, value in values.items():
        source = outdir / name
        source.write_text(value + '\n', encoding='ascii', newline='\n')
        run(['push', str(source), root + '/' + name])
        actual = run(['shell', 'sha256sum', root + '/' + name]).split()[0]
        if actual != hashlib.sha256(source.read_bytes()).hexdigest():
            raise RuntimeError('identity file hash mismatch: ' + name)
    record = {'status': 'PASS', 'error': None, 'identities': values, 'archive_path': dest, 'archive_sha256': after}
except Exception as exc:
    record = {'status': 'FAILED', 'error': str(exc)}
record.update(at_unix=time.time(), steps=steps)
target = base / 'lens-v6-raw/SPAWN-RUN-PREPARE.json'
with target.open('x', encoding='utf-8') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({k: v for k, v in record.items() if k != 'steps'}, ensure_ascii=False))
raise SystemExit(0 if record['status'] == 'PASS' else 1)
