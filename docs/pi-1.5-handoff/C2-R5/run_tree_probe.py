import json
from pathlib import Path
import shlex
import subprocess

out = Path(__file__).resolve().parent
resume = out.parent / 'C2-R4/resume-20261105'
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
stage = '/data/local/tmp/pipocket-c2-r5-probe'
base = '/data/data/' + pkg + '/files/c2r5-probe'
rows = []
def run(name, args, required=True, timeout=180):
    p = subprocess.run(args, capture_output=True, timeout=timeout)
    (out / ('tree-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('tree-' + name + '.stderr')).write_bytes(p.stderr)
    rows.append({'name':name, 'argv':args, 'exit':p.returncode})
    (out / 'tree-commands.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    print(name, p.returncode, flush=True)
    if required and p.returncode:
        raise RuntimeError(name + ' failed')
    return p.stdout.decode(errors='replace').strip()
def shell(name, cmd, **kw):
    return run(name, [adb, '-s', serial, 'shell', cmd], **kw)
def runas(name, cmd, **kw):
    return shell(name, 'run-as ' + pkg + ' sh -c ' + shlex.quote(cmd), **kw)
if run('avd-name', [adb, '-s', serial, 'emu', 'avd', 'name']).splitlines()[0] != 'pipocket_c2_r5_isolated':
    raise RuntimeError('wrong AVD')
run('install', [adb, '-s', serial, 'install', str(resume / 'app-c2-cli-probe-debug.apk')], timeout=240)
apkpath = shell('package-path', 'pm path ' + pkg).splitlines()[0]
if not apkpath.startswith('package:') or not apkpath.endswith('/base.apk'):
    raise RuntimeError('unexpected package path')
native = apkpath[len('package:'):-len('/base.apk')] + '/lib/arm64'
shell('make-stage', 'test ! -e ' + shlex.quote(stage) + ' && mkdir ' + shlex.quote(stage) + ' && chmod 755 ' + shlex.quote(stage))
for name, source in [('lens.tar', resume / 'android-lens-fixture.tar'), ('lsp.tar', resume / 'android-lsp-fixture.tar'), ('tree_probe.cjs', out / 'tree_probe.cjs')]:
    run('push-' + name, [adb, '-s', serial, 'push', str(source), stage + '/' + name], timeout=240)
shell('stage-mode', 'chmod 644 ' + shlex.quote(stage) + '/*')
runas('unpack', 'test ! -e ' + shlex.quote(base) + ' && mkdir ' + shlex.quote(base) + ' && cd ' + shlex.quote(base) + ' && tar xf ' + shlex.quote(stage + '/lens.tar') + ' && tar xzf fixed-npm.tgz && rm fixed-npm.tgz && tar xf ' + shlex.quote(stage + '/lsp.tar') + ' && cp ' + shlex.quote(stage + '/tree_probe.cjs') + ' .', timeout=240)
cmd = 'cd ' + shlex.quote(base) + ' && LD_LIBRARY_PATH=' + shlex.quote(base + '/libs') + ' ' + shlex.quote(native + '/libnode.so') + ' ' + shlex.quote(base + '/tree_probe.cjs') + ' ' + shlex.quote(base)
runas('probe', cmd, required=False, timeout=120)
shell('cleanup-stage', 'rm -r ' + shlex.quote(stage) + ' && test ! -e ' + shlex.quote(stage))
