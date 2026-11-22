import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
app = pathlib.Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/recovery-lock-review/app')
dart = pathlib.Path('F:/flutter-sdk/bin/dart.bat')
sources = [app / 'lib/asset_transaction_lock.dart', app / 'lib/engine_asset_transaction.dart',
           here / 'lock-transaction-test.dart', here / 'isolate-kill-lock-test.dart']
def digests():
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}

before = digests()
results = {}
for name, script in [('transaction', 'lock-transaction-test.dart'), ('isolate_kill', 'isolate-kill-lock-test.dart')]:
    completed = subprocess.run([str(dart), '--packages=.dart_tool/package_config.json', str(here / script)],
                               cwd=app, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
    (here / ('lock-proof-' + name + '.stdout.log')).write_text(completed.stdout, encoding='utf-8')
    (here / ('lock-proof-' + name + '.stderr.log')).write_text(completed.stderr, encoding='utf-8')
    entry = {'exitCode': completed.returncode, 'stdout': completed.stdout, 'stderr': completed.stderr}
    if name == 'isolate_kill' and completed.returncode == 0:
        parsed = json.loads(completed.stdout)
        target = pathlib.Path(parsed['root']).resolve()
        allowed_parent = pathlib.Path('D:/PiAndroidTemp/temp').resolve()
        if target.parent != allowed_parent or not target.name.startswith('pipocket-isolate-kill-'):
            raise RuntimeError('unexpected temporary directory')
        shutil.rmtree(target)
        parsed['cleanupAbsentAfterChildExit'] = not target.exists()
        entry['parsed'] = parsed
    results[name] = entry

after = digests()
proof = {'inputsBefore': before, 'inputsAfter': after, 'inputsUnchanged': before == after,
         'results': results, 'boundary': 'Windows host only; Android isolate termination unverified.'}
(here / 'LOCK-PROOF-WINDOWS.json').write_text(json.dumps(proof, indent=2, ensure_ascii=False), encoding='utf-8')
if before != after or any(x['exitCode'] != 0 for x in results.values()):
    sys.exit(1)
