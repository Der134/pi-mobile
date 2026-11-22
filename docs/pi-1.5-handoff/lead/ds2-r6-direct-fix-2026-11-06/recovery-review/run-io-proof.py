import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
source = here / 'isolate-pending-io.dart'
before = hashlib.sha256(source.read_bytes()).hexdigest()
runs = []
for _ in range(5):
    result = subprocess.run(['F:/flutter-sdk/bin/dart.bat', str(source)], capture_output=True,
                            text=True, encoding='utf-8', errors='replace', timeout=30)
    entry = {'exitCode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
    if result.returncode == 0:
        observed = json.loads(result.stdout)
        target = pathlib.Path(observed['root']).resolve()
        if target.parent != pathlib.Path('D:/PiAndroidTemp/temp').resolve() or not target.name.startswith('pipocket-isolate-io-'):
            raise RuntimeError('unexpected temporary directory')
        shutil.rmtree(target)
        observed['cleanupAbsentAfterProcessExit'] = not target.exists()
        entry['observed'] = observed
    runs.append(entry)
after = hashlib.sha256(source.read_bytes()).hexdigest()
data = {'sourceSha256Before': before, 'sourceSha256After': after, 'runs': runs,
        'scope': 'Windows host only; not the actual asset recovery transaction or Android.'}
(here / 'PENDING-IO-WINDOWS.json').write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
if before != after or any(run['exitCode'] != 0 for run in runs):
    sys.exit(1)
