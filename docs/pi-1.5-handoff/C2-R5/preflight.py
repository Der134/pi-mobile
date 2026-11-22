import hashlib
import json
import os
from pathlib import Path
import subprocess
import datetime

out = Path(__file__).resolve().parent
root = out.parents[2]
commands = {
    'adb-version': [r'D:\Android\sdk\platform-tools\adb.exe', 'version'],
    'adb-devices': [r'D:\Android\sdk\platform-tools\adb.exe', 'devices', '-l'],
    'emulator-accel': [r'D:\Android\sdk\emulator\emulator.exe', '-accel-check'],
    'flutter-version': [r'F:\flutter-sdk\bin\flutter.bat', '--version'],
    'dart-version': [r'F:\flutter-sdk\bin\dart.bat', '--version'],
    'npm-network': ['curl.exe', '-I', '--max-time', '20', 'https://registry.npmjs.org/'],
    'root-head': ['git', 'rev-parse', 'HEAD'],
    'app-head': ['git', '-C', 'pipocket', 'rev-parse', 'HEAD'],
    'root-status': ['git', 'status', '--short', '--branch'],
    'app-status': ['git', '-C', 'pipocket', 'status', '--short', '--branch'],
    'resume-manifest': ['python', 'docs/pi-1.5-handoff/C2-R4/resume-20261105/verify_resume.py', '--verify'],
    'continue-manifest': ['python', 'docs/pi-1.5-handoff/C2-R4/continue-20261105/verify_sha256.py'],
}
results = []
for name, argv in commands.items():
    try:
        p = subprocess.run(argv, cwd=root, capture_output=True, timeout=180)
        (out / (name + '.stdout')).write_bytes(p.stdout)
        (out / (name + '.stderr')).write_bytes(p.stderr)
        results.append({'name': name, 'argv': argv, 'exit': p.returncode})
    except (OSError, subprocess.TimeoutExpired) as e:
        results.append({'name': name, 'argv': argv, 'error': repr(e)})
paths = [r'D:\Android\sdk\platform-tools\adb.exe', r'D:\Android\sdk\emulator\emulator.exe', r'F:\flutter-sdk\bin\flutter.bat', r'F:\flutter-sdk\bin\dart.bat', r'D:\Program Files\Git\cmd\git.exe', r'D:\Programs\nodejs\node.exe']
hashes = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths if Path(p).is_file()}
(out / 'preflight.json').write_text(json.dumps({'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'cwd': str(root), 'temp': os.environ.get('TEMP'), 'tool_sha256': hashes, 'commands': results, 'device_actions': 0}, indent=2) + '\n', encoding='utf-8')
print(json.dumps(results, indent=2))
