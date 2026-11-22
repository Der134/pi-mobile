import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

apk = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/artifacts/pipocket-ds2r4-debug.apk')
out = Path('D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1')
expected = 'd3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81'
h = hashlib.file_digest(apk.open('rb'), 'sha256').hexdigest()
with zipfile.ZipFile(apk) as z:
    bad = z.testzip()
    libs = sorted(n for n in z.namelist() if n.startswith('lib/arm64-v8a/'))
adb = 'D:/Android/sdk/platform-tools/adb.exe'
cmds = [[adb, 'devices', '-l'], [adb, '-s', 'emulator-5610', 'shell', 'getprop', 'ro.product.cpu.abilist'], [adb, '-s', 'emulator-5610', 'shell', 'pm', 'list', 'packages', 'com.pipocket.pipoc.ds2r4.debug']]
results = []
for cmd in cmds:
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    results.append({'argv': cmd, 'exit': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr})
data = {'apk': str(apk), 'sha256': h, 'expected': expected, 'zipBadMember': bad, 'arm64Libs': libs, 'commands': results}
(out / 'apk-preflight.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
if h != expected or bad is not None or not libs or any(x['exit'] != 0 for x in results) or 'arm64-v8a' not in results[1]['stdout'] or results[2]['stdout'].strip():
    raise SystemExit('preflight refused; see apk-preflight.json')
print('preflight passed; apk and emulator identity checked')
