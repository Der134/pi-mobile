import hashlib
import json
from pathlib import Path
import shlex
import subprocess

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
root = '/data/data/' + pkg + '/files/c2r5-probe'
stage = '/data/local/tmp/pipocket-c2-r5-realpath.js'
index = root + '/npm/node_modules/pi-lens/dist/index.js'
rows = []
def run(name, args):
    p = subprocess.run(args, capture_output=True, timeout=90)
    (out / ('fix-stage-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('fix-stage-' + name + '.stderr')).write_bytes(p.stderr)
    rows.append({'name':name, 'argv':args, 'exit':p.returncode})
    (out / 'fix-stage-commands.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    print(name, p.returncode, flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name, cmd): return run(name, [adb, '-s', serial, 'shell', cmd])
def runas(name, cmd): return shell(name, 'run-as ' + pkg + ' sh -c ' + shlex.quote(cmd))
if run('avd', [adb, '-s', serial, 'emu', 'avd', 'name']).splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
if runas('before-hash', 'sha256sum ' + shlex.quote(index)).split()[0] != hashlib.sha256((task / 'lens-tree-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('unexpected pre-fix file')
shell('check-stage', 'test ! -e ' + shlex.quote(stage))
run('push', [adb, '-s', serial, 'push', str(task / 'lens-realpath-diagnostic.js'), stage])
shell('mode', 'chmod 644 ' + shlex.quote(stage))
cmd = ' && '.join(['test ! -e ' + shlex.quote(root + '/lens-tree-trace-before.jsonl'), 'mv ' + shlex.quote(root + '/lens-tree-trace.jsonl') + ' ' + shlex.quote(root + '/lens-tree-trace-before.jsonl'), 'mv ' + shlex.quote(root + '/faux-events.jsonl') + ' ' + shlex.quote(root + '/faux-events-before.jsonl'), 'mv ' + shlex.quote(root + '/tree-engine-events.jsonl') + ' ' + shlex.quote(root + '/tree-engine-events-before.jsonl'), 'cp ' + shlex.quote(stage) + ' ' + shlex.quote(index), 'sha256sum ' + shlex.quote(index)])
if runas('install', cmd).split()[0] != hashlib.sha256((task / 'lens-realpath-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('candidate hash mismatch')
shell('cleanup', 'rm ' + shlex.quote(stage) + ' && test ! -e ' + shlex.quote(stage))
