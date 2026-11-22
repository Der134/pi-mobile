import json
from pathlib import Path
import shlex
import subprocess

out = Path(__file__).resolve().parent
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
src = '/data/local/tmp/pipocket-c2-r5-engine-probe.ts'
dst = '/data/data/' + pkg + '/files/pihome/extensions/c2r5-tree-probe.ts'
rows = []
def run(name, args):
    p = subprocess.run(args, capture_output=True, timeout=60)
    (out / ('engine-stage-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('engine-stage-' + name + '.stderr')).write_bytes(p.stderr)
    rows.append({'name':name, 'argv':args, 'exit':p.returncode})
    (out / 'engine-stage-commands.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    print(name, p.returncode, flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name, cmd): return run(name, [adb, '-s', serial, 'shell', cmd])
if run('avd', [adb, '-s', serial, 'emu', 'avd', 'name']).splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
shell('check', 'test ! -e ' + shlex.quote(src))
run('push', [adb, '-s', serial, 'push', str(out / 'tree_engine_probe.ts'), src])
shell('mode', 'chmod 644 ' + shlex.quote(src))
cmd = 'test ! -e ' + shlex.quote(dst) + ' && mkdir -p ' + shlex.quote(str(Path(dst).parent).replace('\\', '/')) + ' && cp ' + shlex.quote(src) + ' ' + shlex.quote(dst) + ' && sha256sum ' + shlex.quote(dst)
shell('install', 'run-as ' + pkg + ' sh -c ' + shlex.quote(cmd))
shell('cleanup', 'rm ' + shlex.quote(src) + ' && test ! -e ' + shlex.quote(src))
