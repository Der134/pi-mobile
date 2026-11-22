import json
from pathlib import Path
import shlex
import subprocess
import time

out = Path(__file__).resolve().parent
adb = r'D:\Android\sdk\platform-tools\adb.exe'
serial = json.loads((out / 'avd-run.json').read_text())['serial']
pkg = 'com.pipocket.pipoc.debug'
base = '/data/data/' + pkg + '/files'
stage = '/data/local/tmp/pipocket-c2-r5-matrix-third.ts'
rows = []
def run(name, *args, required=True):
    p = subprocess.run([adb, '-s', serial, *args], capture_output=True, timeout=45)
    (out / ('matrix-run3-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('matrix-run3-' + name + '.stderr')).write_bytes(p.stderr)
    rows.append({'name':name, 'args':args, 'exit':p.returncode})
    (out / 'matrix-run3-commands.json').write_text(json.dumps(rows, indent=2)+'\n', encoding='utf8')
    if required and p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace')
def shell(name, command, required=True): return run(name, 'shell', command, required=required)
def runas(name, command): return shell(name, 'run-as '+pkg+' sh -c '+shlex.quote(command))
if run('avd', 'emu', 'avd', 'name').splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
runas('capture-prior', 'cat '+shlex.quote(base+'/c2r5-matrix/matrix-events.jsonl'))
shell('stop-app', 'am force-stop '+pkg)
time.sleep(2)
processes = shell('after-stop', 'ps -A -o USER,PID,PPID,ARGS')
for line in processes.splitlines():
    if pkg in line and 'ndk_translation_program_runner_binfmt_misc_arm64' in line:
        pid = int(line.split()[1])
        shell('term-'+str(pid), 'run-as '+pkg+' kill '+str(pid), required=False)
        time.sleep(2)
        remaining = shell('term-check-'+str(pid), 'ps -A -o USER,PID,PPID,ARGS')
        if any(len(x.split())>1 and x.split()[1]==str(pid) and pkg in x for x in remaining.splitlines()):
            shell('kill-'+str(pid), 'run-as '+pkg+' kill -9 '+str(pid))
shell('final-processes', 'ps -A -o USER,PID,PPID,ARGS')
shell('stage-check', 'test ! -e '+shlex.quote(stage))
run('push', 'push', str(out/'matrix_faux.ts'), stage)
shell('mode', 'chmod 644 '+shlex.quote(stage))
runas('install', 'mv '+shlex.quote(base+'/c2r5-matrix/matrix-events.jsonl')+' '+shlex.quote(base+'/c2r5-matrix/matrix-events-second.jsonl')+' && cp '+shlex.quote(stage)+' '+shlex.quote(base+'/pihome/extensions/c2r5-faux.ts'))
shell('stage-cleanup', 'rm '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
shell('launch', 'monkey -p '+pkg+' 1')
