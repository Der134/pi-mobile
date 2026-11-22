from pathlib import Path
import datetime
import json
import os
import shutil
import subprocess
import sys

out = Path(__file__).resolve().parent
repo = Path(json.loads((out / 'TEMP.json').read_text())['repo'])
app = repo / 'app'
shutil.copyfile(out / 'debug_state_snapshot_test.dart', app / 'test/runtime/debug_state_snapshot_test.dart')
env = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN', 'SECRET', 'API_KEY', 'CREDENTIAL'])}
env['DEBUG_STATE_PROOF'] = str(out / 'DEBUG-STATE-ACTUAL-RUNTIME.json')
tag = sys.argv[1]
assert tag in ['red', 'green']
commands = []
if tag == 'red':
    argv = ['F:/flutter-sdk/bin/flutter.bat', 'pub', 'get', '--offline', '--enforce-lockfile']
    r = subprocess.run(argv, cwd=app, env=env, capture_output=True, timeout=90)
    (out / 'pub.stdout').write_bytes(r.stdout); (out / 'pub.stderr').write_bytes(r.stderr)
    commands.append({'argv': argv, 'exit': r.returncode})
    assert r.returncode == 0
argv = ['F:/flutter-sdk/bin/flutter.bat', 'test', '--no-pub', '--reporter', 'expanded', '--concurrency=1', 'test/runtime/debug_state_snapshot_test.dart']
r = subprocess.run(argv, cwd=app, env=env, capture_output=True, timeout=90)
(out / ('DEBUG-STATE-' + tag + '.stdout')).write_bytes(r.stdout)
(out / ('DEBUG-STATE-' + tag + '.stderr')).write_bytes(r.stderr)
commands.append({'argv': argv, 'cwd': str(app), 'exit': r.returncode, 'scope': 'Actual SessionManager + EngineService with fake process boundary; no device or paid model'})
(out / ('DEBUG-STATE-' + tag + '.json')).write_text(json.dumps({'at': datetime.datetime.now().astimezone().isoformat(), 'commands': commands}, indent=2), encoding='utf8')
print(json.dumps({'tag': tag, 'exit': r.returncode, 'tail': r.stdout.decode('utf8', errors='replace')[-1600:]}))
