from pathlib import Path
import datetime
import hashlib
import json
import subprocess

out = Path(__file__).resolve().parent
device = out / 'tablet'
device.mkdir(exist_ok=True)
apk = json.loads((out / 'APK.json').read_text())
target = out / apk['path']
assert hashlib.sha256(target.read_bytes()).hexdigest() == apk['sha256']
adb = 'D:/Android/sdk/platform-tools/adb.exe'
serial = '02888C1205441540'
pkg = apk['package']
commands = []
def run(name, tail, timeout=60):
    argv = [adb, '-s', serial, *tail]
    p = subprocess.run(argv, capture_output=True, timeout=timeout)
    (device / (name + '.stdout')).write_bytes(p.stdout)
    (device / (name + '.stderr')).write_bytes(p.stderr)
    commands.append({'argv': argv, 'exit': p.returncode, 'at': datetime.datetime.now().astimezone().isoformat()})
    (device / 'INSTALL-COMMANDS.json').write_text(json.dumps(commands, indent=2), encoding='utf8')
    assert p.returncode == 0, p.stderr
    return p.stdout.decode('utf8', 'replace').strip()
assert serial + '\tdevice' in run('devices-before', ['devices'])
assert not run('package-list-before', ['shell', 'pm', 'list', 'packages', pkg]), 'existing package must not be overwritten'
assert run('abi', ['shell', 'getprop', 'ro.product.cpu.abi']) == 'arm64-v8a'
result = run('install', ['install', str(target)], 300)
assert 'Success' in result, result
path = run('package-after', ['shell', 'pm', 'path', pkg])
assert path.startswith('package:') and '\n' not in path
base = device / 'installed-base.apk'
run('pull-installed', ['pull', path.removeprefix('package:'), str(base)], 300)
assert hashlib.sha256(base.read_bytes()).hexdigest() == apk['sha256']
(device / 'INSTALL.json').write_text(json.dumps({'serial': serial, 'package': pkg, 'absentBeforeInstall': True, 'installedSha256': apk['sha256'], 'deliveryMirrorAndInstalledMatch': True, 'formalAndExistingDebugPackagesUntouched': True, 'scope': 'Installation identity only; function acceptance still pending'}, indent=2), encoding='utf8')
print(json.dumps({'installed': pkg, 'serial': serial, 'sha256': apk['sha256']}))
