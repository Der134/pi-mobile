import hashlib
import json
import pathlib
import subprocess
import time

base = pathlib.Path(__file__).resolve().parent
events = base / 'lens-v6-raw/1793975640442613900-66b1a3c8772f42398661b8ca707157f3.jsonl'
expected = 'd68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6'
root = '/storage/emulated/0/Android/data/com.pipocket.pipoc.codexlensv6.debug/files/ds2-probe-7e0f19abc8a94a22b497eb60fc97ad83'
command = ['adb', '-s', 'emulator-5610', 'shell', 'sha256sum', root + '/sample.ts', root + '/sample.initial.ts']
result = subprocess.run(command, capture_output=True, text=True, timeout=20)
rows = [line.split(None, 1) for line in result.stdout.splitlines()]
matches = result.returncode == 0 and len(rows) == 2 and all(row[0] == expected for row in rows)
record = {'at_unix': time.time(), 'argv': command, 'exit_code': result.returncode,
          'stdout': result.stdout, 'stderr': result.stderr, 'expected_sha256': expected,
          'events_path': str(events), 'events_sha256': hashlib.sha256(events.read_bytes()).hexdigest(),
          'matches': matches, 'scope': 'owned debug package; run involved a targeted child-process termination'}
target = base / 'lens-v6-raw/DEVICE-SAMPLE-VERIFY.json'
with target.open('x', encoding='utf-8') as out:
    json.dump(record, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps(record, ensure_ascii=False))
raise SystemExit(0 if matches else 1)
