import datetime
import hashlib
import json
import os
import pathlib
import shutil
import subprocess

root = pathlib.Path(__file__).resolve().parents[3]
configured = os.environ.get('C2_ADB')
sdk_adb = pathlib.Path('D:/Android/sdk/platform-tools/adb.exe')
adb = configured or (str(sdk_adb) if sdk_adb.is_file() else shutil.which('adb'))
if not adb:
    raise SystemExit('ADB not found; set C2_ADB to the SDK adb executable')
adb = str(pathlib.Path(adb).resolve(strict=True))
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
logs = pathlib.Path(os.environ.get('C2_DEVICE_OUTPUT', str(root / 'docs/pi-1.5-handoff/lead/C2-review' / ('device-check-' + stamp))))
logs.mkdir(parents=True, exist_ok=False)
records = []
for i, args in enumerate([[adb, 'version'], [adb, 'devices', '-l']]):
    try:
        p = subprocess.run(args, cwd=root, capture_output=True, timeout=15)
        code, out, err, timed_out = p.returncode, p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:
        code, out, err, timed_out = None, e.stdout or b'', e.stderr or b'', True
    (logs / f'adb-{i}.stdout').write_bytes(out)
    (logs / f'adb-{i}.stderr').write_bytes(err)
    records.append({'cwd': str(root), 'argv': args, 'exit': code, 'timeout': timed_out})
(logs / 'adb-commands.json').write_text(json.dumps({'adb_sha256': hashlib.sha256(pathlib.Path(adb).read_bytes()).hexdigest(), 'commands': records}, indent=2), encoding='utf-8')
print(str(logs))
raise SystemExit(0 if all(x['exit'] == 0 for x in records) else 1)
