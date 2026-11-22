import hashlib
import json
import pathlib
import subprocess
import time
import uuid

base = pathlib.Path(__file__).resolve().parent
directory = 'files/probe-spawn-0a5c31e9b24d489cbf7e02a934c76d81'
filename = 'spawn-10872-5dba3ec3c48ebc51.jsonl'
cmd = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'exec-out',
       'run-as', 'com.pipocket.pipoc.codexlensv6.debug', 'cat', directory + '/' + filename]
result = subprocess.run(cmd, capture_output=True, timeout=30)
if result.returncode:
    raise SystemExit(result.stderr.decode('utf-8', 'replace'))
lines = [json.loads(line) for line in result.stdout.splitlines()]
if not lines or lines[0].get('event') != 'installed' or any(x.get('pid') != 10872 for x in lines):
    raise SystemExit('trace identity invalid')
stamp = str(time.time_ns()) + '-' + uuid.uuid4().hex
target = base / 'lens-v6-raw' / ('spawn-' + stamp + '.jsonl')
with target.open('xb') as out:
    out.write(result.stdout)
digest = hashlib.sha256(result.stdout).hexdigest()
print(json.dumps({'path': str(target), 'sha256': digest, 'bytes': len(result.stdout),
                  'lines': len(lines), 'last': lines[-1]}, ensure_ascii=False))
