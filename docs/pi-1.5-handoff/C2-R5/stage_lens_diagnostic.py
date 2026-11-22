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
base = '/data/data/' + pkg + '/files'
root = base + '/c2r5-probe'
stage = '/data/local/tmp/pipocket-c2-r5-lens'
rows = []
def run(name, args, timeout=90):
    p = subprocess.run(args, capture_output=True, timeout=timeout)
    (out / ('lens-stage-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('lens-stage-' + name + '.stderr')).write_bytes(p.stderr)
    rows.append({'name':name, 'argv':args, 'exit':p.returncode})
    (out / 'lens-stage-commands.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    print(name, p.returncode, flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name, cmd): return run(name, [adb, '-s', serial, 'shell', cmd])
def runas(name, cmd): return shell(name, 'run-as ' + pkg + ' sh -c ' + shlex.quote(cmd))
if run('avd', [adb, '-s', serial, 'emu', 'avd', 'name']).splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
index = root + '/npm/node_modules/pi-lens/dist/index.js'
before = runas('original-hash', 'sha256sum ' + shlex.quote(index)).split()[0]
if before != '59e40189c1b4c00b5bd928ee93f474762b9df8530debca90eb363d5ab2c1749c': raise RuntimeError('unexpected installed lens')
shell('make-stage', 'test ! -e ' + shlex.quote(stage) + ' && mkdir ' + shlex.quote(stage) + ' && chmod 755 ' + shlex.quote(stage))
for name, source in [('index.js', task / 'lens-tree-diagnostic.js'), ('faux.ts', out / 'tree_faux.ts')]:
    run('push-' + name, [adb, '-s', serial, 'push', str(source), stage + '/' + name])
shell('stage-mode', 'chmod 644 ' + shlex.quote(stage) + '/*')
cmd = ' && '.join(['test ! -e ' + shlex.quote(base + '/pihome/extensions/c2r5-lens.js'), 'test ! -e ' + shlex.quote(base + '/pihome/extensions/c2r5-faux.ts'), 'cp ' + shlex.quote(stage + '/index.js') + ' ' + shlex.quote(index), 'cp ' + shlex.quote(stage + '/faux.ts') + ' ' + shlex.quote(base + '/pihome/extensions/c2r5-faux.ts'), 'ln -s ' + shlex.quote(index) + ' ' + shlex.quote(base + '/pihome/extensions/c2r5-lens.js'), "printf 'export function alpha(value: number): number { return value; }\\n' > " + shlex.quote(root + '/sample.ts'), 'sha256sum ' + shlex.quote(index)])
actual = runas('install', cmd).split()[0]
if actual != hashlib.sha256((task / 'lens-tree-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('diagnostic hash mismatch')
shell('cleanup', 'rm -r ' + shlex.quote(stage) + ' && test ! -e ' + shlex.quote(stage))
