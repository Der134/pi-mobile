import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

out = Path(__file__).resolve().parent
task = Path(tempfile.mkdtemp(prefix='pipocket-c2-r5-')).resolve()
(out / 'temp-path.txt').write_text(str(task) + '\n', encoding='utf-8')
home = task / 'avd'
name = 'pipocket_c2_r5_isolated'
avd = home / (name + '.avd')
avd.mkdir(parents=True)
(task / 'user').mkdir()
(home / (name + '.ini')).write_text('avd.ini.encoding=UTF-8\npath=' + str(avd) + '\ntarget=android-36\n', encoding='utf-8')
cfg = {'avd.ini.encoding':'UTF-8', 'avd.id':name, 'avd.name':name, 'abi.type':'x86_64', 'hw.cpu.arch':'x86_64', 'hw.cpu.ncore':'4', 'hw.ramSize':'3072', 'hw.lcd.width':'1080', 'hw.lcd.height':'1920', 'hw.lcd.density':'420', 'hw.gpu.enabled':'yes', 'hw.gpu.mode':'swiftshader_indirect', 'disk.dataPartition.size':'4G', 'image.sysdir.1':'system-images/android-36/google_apis/x86_64/', 'tag.id':'google_apis', 'tag.display':'Google APIs', 'PlayStore.enabled':'no'}
(avd / 'config.ini').write_text(''.join(k + ' = ' + v + '\n' for k, v in cfg.items()), encoding='utf-8')
env = dict(os.environ, ANDROID_AVD_HOME=str(home), ANDROID_USER_HOME=str(task / 'user'), ANDROID_SDK_HOME=str(task / 'user'), ANDROID_SDK_ROOT=r'D:\Android\sdk', ANDROID_HOME=r'D:\Android\sdk')
adb = r'D:\Android\sdk\platform-tools\adb.exe'
before = subprocess.run([adb, 'devices', '-l'], capture_output=True, timeout=20)
(out / 'avd-before.stdout').write_bytes(before.stdout)
(out / 'avd-before.stderr').write_bytes(before.stderr)
if before.returncode:
    raise SystemExit('adb unavailable')
port = None
for n in range(5620, 5640, 2):
    sockets = []
    try:
        for p in (n, n + 1):
            s = socket.socket()
            s.bind(('127.0.0.1', p))
            sockets.append(s)
        if ('emulator-' + str(n)).encode() not in before.stdout:
            port = n
            break
    except OSError:
        pass
    finally:
        for s in sockets:
            s.close()
if port is None:
    raise SystemExit('no free emulator port')
args = [r'D:\Android\sdk\emulator\emulator.exe', '-avd', name, '-port', str(port), '-no-window', '-no-snapshot', '-no-boot-anim', '-gpu', 'swiftshader_indirect']
with (out / 'avd.stdout').open('wb') as stdout, (out / 'avd.stderr').open('wb') as stderr:
    proc = subprocess.Popen(args, cwd=task, env=env, stdout=stdout, stderr=stderr, creationflags=subprocess.CREATE_NO_WINDOW)
    result = {'argv': args, 'cwd': str(task), 'pid': proc.pid, 'serial': 'emulator-' + str(port), 'avd_path': str(avd), 'booted': False}
    for _ in range(90):
        if proc.poll() is not None:
            break
        try:
            p = subprocess.run([adb, '-s', result['serial'], 'shell', 'getprop', 'sys.boot_completed'], capture_output=True, timeout=5)
            if p.returncode == 0 and p.stdout.strip() == b'1':
                result['booted'] = True
                break
        except subprocess.TimeoutExpired:
            pass
        time.sleep(2)
    result['emulator_exit'] = proc.poll()
    if not result['booted'] and proc.poll() is None:
        proc.terminate()
        proc.wait(timeout=15)
        result['terminated_exit'] = proc.returncode
    (out / 'avd-run.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)
    if not result['booted']:
        raise SystemExit(1)
