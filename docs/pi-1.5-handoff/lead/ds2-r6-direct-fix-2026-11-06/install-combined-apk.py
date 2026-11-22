import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

apk = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk')
out = Path('D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1/combined-install.json')
expected = '25f6b7bd047765c1693a44f8766127e29e7109f57a5b83f497a4f61dfc8ed2bc'
package = 'com.pipocket.pipoc.codexlifecycle.debug'
adb = 'D:/Android/sdk/platform-tools/adb.exe'
sha = hashlib.file_digest(apk.open('rb'), 'sha256').hexdigest()
with zipfile.ZipFile(apk) as archive:
    bad = archive.testzip()
if sha != expected or bad is not None:
    raise SystemExit('APK hash or ZIP check failed')
commands = [[adb, 'devices', '-l'], [adb, '-s', 'emulator-5610', 'shell', 'getprop', 'ro.product.cpu.abilist'],
            [adb, '-s', 'emulator-5610', 'shell', 'pm', 'list', 'packages', package],
            ['D:/Android/sdk/build-tools/36.0.0/aapt.exe', 'dump', 'badging', str(apk)]]
records = []
for cmd in commands:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    records.append({'argv': cmd, 'exit': r.returncode, 'stdout': r.stdout[:1000], 'stderr': r.stderr[:1000]})
if any(x['exit'] != 0 for x in records) or 'emulator-5610' not in records[0]['stdout'] or 'arm64-v8a' not in records[1]['stdout'] or records[2]['stdout'].strip() or ("name='" + package + "'") not in records[3]['stdout']:
    raise SystemExit('device/package preflight refused')
cmd = [adb, '-s', 'emulator-5610', 'install', '-t', str(apk)]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
records.append({'argv': cmd, 'exit': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr})
out.write_text(json.dumps({'sha256': sha, 'zipBadMember': bad, 'commands': records}, indent=2), encoding='utf-8')
if r.returncode != 0 or 'Success' not in r.stdout:
    raise SystemExit('install failed; see combined-install.json')
print('combined debug package installed on owned emulator')
