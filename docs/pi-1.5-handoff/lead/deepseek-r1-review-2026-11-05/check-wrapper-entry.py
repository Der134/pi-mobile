from pathlib import Path
import datetime
import json
import os
import subprocess
import sys

out = Path(__file__).resolve().parent
work = Path(json.loads((out / 'TEMP.json').read_text(encoding='utf8'))['root'])
cwd = work / 'ds3'
env = {k: v for k, v in os.environ.items() if k.upper() != 'PYTHONPATH' and not any(s in k.upper() for s in ['API_KEY', 'TOKEN', 'SECRET', 'CREDENTIAL'])}
env.update(TEMP=str(work / 'negative-temp'), TMP=str(work / 'negative-temp'))
rows = []
for name, action, fixed in [('module-red', 'archived-probe', False), ('module-green', 'archived-probe', True), ('negatives-final', 'negatives', True)]:
    target = out / ('WRAPPER-' + name + '.json')
    child_env = dict(env)
    if fixed:
        child_env['PYTHONPATH'] = str(cwd / 'tools')
    argv = [sys.executable, '-B', '-m', 'ds3r1.cli', action, '--out', str(target)]
    started = datetime.datetime.now().astimezone().isoformat()
    result = subprocess.run(argv, cwd=cwd, env=child_env, capture_output=True, timeout=60)
    (out / ('WRAPPER-' + name + '.stdout')).write_bytes(result.stdout)
    (out / ('WRAPPER-' + name + '.stderr')).write_bytes(result.stderr)
    rows.append({'name': name, 'argv': argv, 'cwd': str(cwd), 'startedAt': started, 'exit': result.returncode, 'PYTHONPATH': child_env.get('PYTHONPATH'), 'targetExists': target.exists()})
assert rows[0]['exit'] != 0 and not rows[0]['targetExists']
assert rows[1]['exit'] == rows[2]['exit'] == 0
assert json.loads((out / 'WRAPPER-module-green.json').read_text(encoding='utf8'))['allAssertionsPass']
negatives = json.loads((out / 'WRAPPER-negatives-final.json').read_text(encoding='utf8'))
assert negatives['tests'] == negatives['passed'] == 18 and negatives['realSubprocessCalls'] == 0
(out / 'WRAPPER-ENTRY-CHECK.json').write_text(json.dumps({'scope': 'PowerShell wrapper module action tested as Python command; wrapper itself NOT executed; no execution-policy override', 'commands': rows}, indent=2), encoding='utf8')
print(json.dumps({'redExit': rows[0]['exit'], 'greenExit': rows[1]['exit'], 'negatives': '18/18', 'realSubprocessCallsInNegativeSuite': negatives['realSubprocessCalls']}))
