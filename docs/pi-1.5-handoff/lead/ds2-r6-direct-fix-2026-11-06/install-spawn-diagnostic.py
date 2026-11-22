import hashlib
import json
import pathlib
import subprocess
import time

base = pathlib.Path(__file__).resolve().parent
apk = base / 'spawn-diagnostic-build/pipocket-spawn-diagnostic-debug.apk'
expected = 'f423b9f1b0640a165f71bcac6a3660dcf3e359696b09d07121cd00574911ad6a'
target = base / 'spawn-diagnostic-build/DEVICE-INSTALL.json'
record = {'at_unix': time.time(), 'serial': 'emulator-5610', 'package': 'com.pipocket.pipoc.codexlensv6.debug',
          'apk': str(apk), 'expected_sha256': expected}
try:
    if hashlib.sha256(apk.read_bytes()).hexdigest() != expected:
        raise RuntimeError('APK hash mismatch')
    if json.loads((base / 'spawn-diagnostic-build/DEVICE-DEPLOY.json').read_text(encoding='utf-8'))['status'] != 'PASS':
        raise RuntimeError('diagnostic source deployment not verified')
    cmd = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'install', '-r', str(apk)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    record.update(argv=cmd, exit=result.returncode, stdout=result.stdout, stderr=result.stderr)
    if result.returncode or 'Success' not in result.stdout:
        raise RuntimeError('APK installation did not succeed')
    path_cmd = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'shell', 'pm', 'path', record['package']]
    paths = subprocess.run(path_cmd, capture_output=True, text=True, timeout=20, check=True).stdout.splitlines()
    if len(paths) != 1 or not paths[0].startswith('package:'):
        raise RuntimeError('unexpected installed APK paths')
    apk_path = paths[0][len('package:'):]
    hash_cmd = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'shell', 'sha256sum', apk_path]
    device_hash = subprocess.run(hash_cmd, capture_output=True, text=True, timeout=60, check=True).stdout.split()[0]
    record.update(device_path=apk_path, device_sha256=device_hash)
    if device_hash != expected:
        raise RuntimeError('installed APK differs')
    record.update(status='PASS', error=None)
except Exception as exc:
    record.update(status='FAILED', error=str(exc))
with target.open('x', encoding='utf-8') as out:
    json.dump(record, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps(record, ensure_ascii=False))
raise SystemExit(0 if record['status'] == 'PASS' else 1)
