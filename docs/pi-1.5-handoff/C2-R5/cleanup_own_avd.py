import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

out = Path(__file__).resolve().parent
state = json.loads((out/'avd-run.json').read_text(encoding='utf8'))
root = Path((out/'temp-path.txt').read_text(encoding='utf8').strip()).resolve()
if root != Path(state['cwd']).resolve() or root.parent != Path(tempfile.gettempdir()).resolve() or not root.name.startswith('pipocket-c2-r5-'):
    raise RuntimeError('temporary root identity mismatch')
adb = r'D:\Android\sdk\platform-tools\adb.exe'
serial = state['serial']
pkg = 'com.pipocket.pipoc.debug'
rows = []
def run(name, *args, required=True):
    p = subprocess.run([adb, '-s', serial, *args], capture_output=True, timeout=30)
    (out/('cleanup-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('cleanup-'+name+'.stderr')).write_bytes(p.stderr)
    rows.append({'name':name, 'args':args, 'exit':p.returncode})
    (out/'cleanup-commands.json').write_text(json.dumps(rows, indent=2)+'\n',encoding='utf8')
    if required and p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace')
if run('identity','emu','avd','name').splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('not own AVD')
run('events','shell','run-as',pkg,'cat','files/c2r5-matrix/matrix-events.jsonl',required=False)
run('before-processes','shell','ps','-A','-o','USER,PID,PPID,ARGS')
run('stop-app','shell','am','force-stop',pkg)
time.sleep(2)
processes = run('after-stop-processes','shell','ps','-A','-o','USER,PID,PPID,ARGS')
for line in processes.splitlines():
    if pkg in line and 'ndk_translation_program_runner_binfmt_misc_arm64' in line:
        pid = int(line.split()[1])
        run('term-'+str(pid),'shell','run-as',pkg,'kill',str(pid),required=False)
        time.sleep(2)
        remaining = run('after-term-'+str(pid),'shell','ps','-A','-o','USER,PID,PPID,ARGS')
        if any(len(x.split())>1 and x.split()[1]==str(pid) and pkg in x for x in remaining.splitlines()):
            run('kill-'+str(pid),'shell','run-as',pkg,'kill','-9',str(pid))
final = run('final-processes','shell','ps','-A','-o','USER,PID,PPID,ARGS')
if any(pkg in x and 'ndk_translation_program_runner_binfmt_misc_arm64' in x for x in final.splitlines()): raise RuntimeError('own node remains')
run('uninstall','uninstall',pkg)
packages = run('package-check','shell','pm','list','packages',pkg)
if 'package:'+pkg in packages: raise RuntimeError('debug package remains')
run('emu-kill','emu','kill')
for i in range(30):
    p = subprocess.run([adb, 'devices', '-l'], capture_output=True, timeout=10)
    (out/'cleanup-devices.stdout').write_bytes(p.stdout)
    (out/'cleanup-devices.stderr').write_bytes(p.stderr)
    if p.returncode == 0 and serial.encode() not in p.stdout: break
    time.sleep(1)
else: raise RuntimeError('own emulator remains')
source = out/'avd.stdout'
compressed = out/'avd.stdout.gz'
original = hashlib.sha256()
with source.open('rb') as f, compressed.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as z:
    while chunk := f.read(1024*1024):
        original.update(chunk)
        z.write(chunk)
verified = hashlib.sha256()
with gzip.open(compressed,'rb') as f:
    while chunk := f.read(1024*1024): verified.update(chunk)
if original.digest() != verified.digest(): raise RuntimeError('compressed output differs')
source.unlink()
if root.is_symlink(): raise RuntimeError('temporary root is symlink')
shutil.rmtree(root)
result = {'serial':serial,'package_absent':True,'own_node_absent':True,'emulator_absent':True,'temporary_root':str(root),'temporary_root_absent':not root.exists(),'original_log_sha256':original.hexdigest(),'gzip_readback_sha256':verified.hexdigest(),'cleanup_note':'TERM did not always stop the previous orphan; inspect command logs for any KILL; no graceful process shutdown claimed'}
(out/'cleanup-result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2))
