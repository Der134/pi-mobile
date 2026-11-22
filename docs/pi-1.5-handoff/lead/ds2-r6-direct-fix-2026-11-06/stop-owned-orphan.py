import json
import re
import subprocess
import sys
import time
from pathlib import Path

adb = 'D:/Android/sdk/platform-tools/adb.exe'
prefix = [adb, '-s', 'emulator-5610', 'shell', 'run-as', 'com.pipocket.pipoc.codexlifecycle.debug']
def run(args):
    return subprocess.run(prefix + args, capture_output=True, timeout=20)
stat = run(['cat', '/proc/6428/stat'])
status = run(['cat', '/proc/6428/status'])
cmdline = run(['cat', '/proc/6428/cmdline'])
if any(x.returncode for x in (stat, status, cmdline)):
    raise SystemExit('process no longer observable; no signal sent')
s = stat.stdout.decode('utf-8', 'strict')
fields = s[s.rfind(')')+2:].split()
status_text = status.stdout.decode('utf-8', 'strict')
cmd = cmdline.stdout.decode('utf-8', 'strict')
if len(fields) < 20 or fields[1] != '1' or fields[19] != '86145' or not re.search(r'^Uid:\s+10218\s+10218\s+10218\s+10218', status_text, re.M) or 'com.pipocket.pipoc.codexlifecycle.debug' not in cmd or 'libnode.so' not in cmd:
    raise SystemExit('process identity differs; no signal sent')
signal = sys.argv[1] if len(sys.argv) > 1 else 'TERM'
if signal not in ('TERM', 'KILL'):
    raise SystemExit('unsupported signal')
r = run(['kill', '-' + signal, '6428'])
record = {'pid': 6428, 'starttime': fields[19], 'uid': 10218, 'ppid': 1, 'signal': signal, 'exit': r.returncode, 'stdout': r.stdout.decode('utf8', 'replace'), 'stderr': r.stderr.decode('utf8', 'replace'), 'observedAtUnix': time.time()}
out = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/orphan-' + signal.lower() + '.json')
with out.open('x', encoding='utf8') as f:
    json.dump(record, f, indent=2)
if r.returncode:
    raise SystemExit('signal failed; no retry')
print(json.dumps(record))
