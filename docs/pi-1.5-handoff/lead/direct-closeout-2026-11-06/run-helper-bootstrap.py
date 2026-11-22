from pathlib import Path
import json
import os
import shutil
import subprocess
import sys

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
repo, work = Path(meta['repo']), Path(meta['root'])
shutil.copyfile(out / 'helper_bootstrap_test.dart', repo / 'app/test/runtime/helper_bootstrap_test.dart')
tag = sys.argv[1]; assert tag in ['red', 'green']
temp = work / 'unit-temp'; temp.mkdir(exist_ok=True)
env = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN', 'SECRET', 'API_KEY', 'CREDENTIAL'])}
env.update(LOCK_BOOTSTRAP_NODE='D:/Programs/nodejs/node.exe', LOCK_BOOTSTRAP_ENGINE_CLI=str(work / 'engine/pi-apk/dist/bundle/cli.js'), TEMP=str(temp), TMP=str(temp))
argv = ['F:/flutter-sdk/bin/flutter.bat', 'test', '--no-pub', '--reporter', 'expanded', '--concurrency=1', 'test/runtime/helper_bootstrap_test.dart']
result = subprocess.run(argv, cwd=repo / 'app', env=env, capture_output=True, timeout=60)
(out / ('HELPER-BOOTSTRAP-' + tag + '.stdout')).write_bytes(result.stdout)
(out / ('HELPER-BOOTSTRAP-' + tag + '.stderr')).write_bytes(result.stderr)
(out / ('HELPER-BOOTSTRAP-' + tag + '.json')).write_text(json.dumps({'argv': argv, 'cwd': str(repo / 'app'), 'exit': result.returncode, 'scope': 'Actual EngineService lock helper with actual Node and bundled proper-lockfile; platform dependency preparation observed, lens deliberately unavailable, no device/model'}, indent=2), encoding='utf8')
print(json.dumps({'tag': tag, 'exit': result.returncode, 'tail': result.stdout.decode('utf8', errors='replace')[-1400:]}))
