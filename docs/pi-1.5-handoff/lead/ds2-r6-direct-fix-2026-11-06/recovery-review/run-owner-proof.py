import hashlib
import json
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
task = pathlib.Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/recovery-lock-review')
app = task / 'app'
dart = 'F:/flutter-sdk/bin/dart.bat'
inputs = [here / 'native-finalizer-probe.dart', here / 'native-finalizer-probe.c',
          here / 'isolate-owner-coordinator.dart', task / 'finalizer_probe.dll',
          app / 'lib/asset_transaction_lock.dart']
def digests():
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}

before = digests()
output = {}
for name, command in {
    'nativeFinalizer': [dart, str(here / 'native-finalizer-probe.dart'), str(task / 'finalizer_probe.dll')],
    'coordinator': [dart, '--packages=.dart_tool/package_config.json', str(here / 'isolate-owner-coordinator.dart')],
}.items():
    runs = []
    for _ in range(10):
        result = subprocess.run(command, cwd=app, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30)
        runs.append({'exitCode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
    output[name] = runs
after = digests()
proof = {'inputsBefore': before, 'inputsAfter': after, 'inputsUnchanged': before == after,
         'runs': output, 'scope': 'Windows host primitive only; not production transaction or Android.'}
(here / 'OWNER-PROOF-WINDOWS.json').write_text(json.dumps(proof, indent=2, ensure_ascii=False), encoding='utf-8')
if before != after or any(r['exitCode'] != 0 for runs in output.values() for r in runs):
    sys.exit(1)
