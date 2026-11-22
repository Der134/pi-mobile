import json
from pathlib import Path
import subprocess
import time

out = Path(__file__).resolve().parent
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
if subprocess.run([adb, '-s', serial, 'emu', 'avd', 'name'], capture_output=True, text=True, timeout=20).stdout.splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
files = ['tree-engine-events.jsonl', 'faux-events.jsonl', 'lens-tree-trace.jsonl']
rows = []
for attempt in range(8):
    rows = []
    for name in files:
        args = [adb, '-s', serial, 'shell', 'run-as', pkg, 'cat', 'files/c2r5-probe/' + name]
        p = subprocess.run(args, capture_output=True, timeout=20)
        (out / ('observed-' + name)).write_bytes(p.stdout)
        (out / ('observed-' + name + '.stderr')).write_bytes(p.stderr)
        rows.append({'name':name, 'exit':p.returncode, 'bytes':len(p.stdout), 'attempt':attempt})
    if all(r['exit'] == 0 for r in rows): break
    time.sleep(5)
(out / 'actual-tree-collection.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
print(json.dumps(rows, indent=2))
