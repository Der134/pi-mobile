import hashlib
import json
from pathlib import Path
import shlex
import subprocess

out = Path(__file__).resolve().parent
resume = out.parent / 'C2-R4/resume-20261105'
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
stage = '/data/local/tmp/pipocket-c2-r5-retry'
base = '/data/data/' + pkg + '/files'
root = base + '/c2r5-probe'
rows = []
def run(name, args, timeout=240):
    p = subprocess.run(args, capture_output=True, timeout=timeout)
    (out / ('retry-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('retry-' + name + '.stderr')).write_bytes(p.stderr)
    rows.append({'name':name, 'argv':args, 'exit':p.returncode})
    (out / 'retry-commands.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    print(name, p.returncode, flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name, cmd): return run(name, [adb, '-s', serial, 'shell', cmd])
def runas(name, cmd): return shell(name, 'run-as ' + pkg + ' sh -c ' + shlex.quote(cmd))
if run('avd', [adb, '-s', serial, 'emu', 'avd', 'name']).splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
run('uninstall-old', [adb, '-s', serial, 'uninstall', pkg])
if pkg in shell('package-absent', 'pm list packages ' + pkg): raise RuntimeError('package still present')
run('install-grant', [adb, '-s', serial, 'install', '-g', str(resume / 'app-c2-cli-probe-debug.apk')])
shell('make-stage', 'test ! -e ' + shlex.quote(stage) + ' && mkdir ' + shlex.quote(stage) + ' && chmod 755 ' + shlex.quote(stage))
for name, source in [('lens.tar', resume / 'android-lens-fixture.tar'), ('lsp.tar', resume / 'android-lsp-fixture.tar'), ('index.js', task / 'lens-tree-diagnostic.js'), ('faux.ts', out / 'tree_faux.ts'), ('tree.ts', out / 'tree_engine_probe.ts')]:
    run('push-' + name, [adb, '-s', serial, 'push', str(source), stage + '/' + name])
shell('stage-mode', 'chmod 644 ' + shlex.quote(stage) + '/*')
cmd = ' && '.join(['test ! -e ' + shlex.quote(root), 'mkdir -p ' + shlex.quote(root), 'cd ' + shlex.quote(root), 'tar xf ' + shlex.quote(stage + '/lens.tar'), 'tar xzf fixed-npm.tgz', 'rm fixed-npm.tgz', 'tar xf ' + shlex.quote(stage + '/lsp.tar'), 'mkdir -p ' + shlex.quote(base + '/pihome/extensions'), 'cp ' + shlex.quote(stage + '/index.js') + ' ' + shlex.quote(root + '/npm/node_modules/pi-lens/dist/index.js'), 'cp ' + shlex.quote(stage + '/faux.ts') + ' ' + shlex.quote(base + '/pihome/extensions/c2r5-faux.ts'), 'cp ' + shlex.quote(stage + '/tree.ts') + ' ' + shlex.quote(base + '/pihome/extensions/c2r5-tree-probe.ts'), 'ln -s ' + shlex.quote(root + '/npm/node_modules/pi-lens/dist/index.js') + ' ' + shlex.quote(base + '/pihome/extensions/c2r5-lens.js'), "printf 'export function alpha(value: number): number { return value; }\\n' > " + shlex.quote(root + '/sample.ts'), 'sha256sum ' + shlex.quote(root + '/npm/node_modules/pi-lens/dist/index.js')])
actual = runas('unpack', cmd).split()[0]
if actual != hashlib.sha256((task / 'lens-tree-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('diagnostic hash mismatch')
shell('cleanup-stage', 'rm -r ' + shlex.quote(stage) + ' && test ! -e ' + shlex.quote(stage))
