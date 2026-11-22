import json
import subprocess
import time
from pathlib import Path

prefix = ['D:/Android/sdk/platform-tools/adb.exe', '-s', 'emulator-5610', 'shell', 'run-as', 'com.pipocket.pipoc.codexlifecycle.debug']
paths = ['files/pipocket-lens-assets', 'files/pipocket-lens-assets/tools', 'files/pipocket-lens-assets/npm/node_modules/pi-lens/dist/index.js', 'files/pipocket-lens-assets/tools/node_modules/.bin/typescript-language-server', 'files/pipocket-lens-assets/tools/node_modules/.bin/tsc']
rows = []
for path in paths:
    cmd = prefix + ['readlink', '-f', path]
    p = subprocess.run(cmd, capture_output=True, timeout=20)
    rows.append({'argv': cmd, 'exit': p.returncode, 'stdout': p.stdout.decode('utf8', 'replace').strip(), 'stderr': p.stderr.decode('utf8', 'replace').strip()})
out = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-device-paths.json')
with out.open('x', encoding='utf8') as f:
    json.dump({'observedAtUnix': time.time(), 'rows': rows}, f, indent=2)
if any(row['exit'] for row in rows):
    raise SystemExit('one or more path reads failed')
print(out)
