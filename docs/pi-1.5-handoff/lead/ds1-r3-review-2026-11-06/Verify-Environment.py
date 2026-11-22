"""Check the actual process and child temp locations; no project/device mutation."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

entry = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
expected = Path('D:/PiAndroidTemp/temp').resolve()
workspace = Path('D:/PiAndroidTemp/workspaces').resolve()
for key in ('TEMP', 'TMP', 'TMPDIR'):
    if Path(os.environ.get(key, '')).resolve() != expected:
        raise SystemExit('Environment mismatch: ' + key)
if Path(os.environ.get('PI_ANDROID_WORKSPACE_ROOT', '')).resolve() != workspace:
    raise SystemExit('Workspace root mismatch')
if Path(tempfile.gettempdir()).resolve() != expected:
    raise SystemExit('Python temp directory mismatch')
with tempfile.NamedTemporaryFile(prefix='pi-dispatch-env-', delete=True) as handle:
    created = Path(handle.name).resolve()
    created.relative_to(expected)
if created.exists():
    raise SystemExit('Owned probe file retained')
commands = {
    'pythonChild': [sys.executable, '-X', 'utf8', '-B', '-c',
                    'import tempfile,json; print(json.dumps({"temp":tempfile.gettempdir()}))'],
    'nodeChild': ['node', '-p', 'JSON.stringify({temp:require(\'os\').tmpdir()})'],
    'powershellChild': ['pwsh', '-NoProfile', '-Command', '[IO.Path]::GetTempPath()'],
}
results = {}
for name, args in commands.items():
    result = subprocess.run(['cmd.exe', '/d', '/c', entry, *args], capture_output=True, text=True, encoding='utf-8', errors='strict')
    if result.returncode:
        raise SystemExit(f'{name} exit={result.returncode}: {result.stderr}')
    raw = result.stdout.strip()
    value = raw if name == 'powershellChild' else json.loads(raw)['temp']
    if Path(value).resolve() != expected:
        raise SystemExit('Child temp mismatch: ' + name)
    results[name] = {'temp': value, 'exitCode': result.returncode}
print(json.dumps({'status':'PASS', 'currentProcess':{'TEMP':os.environ['TEMP'], 'TMP':os.environ['TMP'],
    'TMPDIR':os.environ['TMPDIR'], 'workspaceRoot':str(workspace)}, 'actualCreatedFile':str(created),
    'probeAbsentAfterClose':not created.exists(), 'children':results}, ensure_ascii=False))
