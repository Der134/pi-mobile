import json
import re
import struct
import subprocess
import sys
import time
from pathlib import Path

serial = 'emulator-5610'
package = sys.argv[2] if len(sys.argv) > 2 else 'com.pipocket.pipoc.ds2r4.debug'
if package not in ('com.pipocket.pipoc.ds2r4.debug', 'com.pipocket.pipoc.codexlifecycle.debug', 'com.pipocket.pipoc.codexlensv6.debug'):
    raise SystemExit('package is not an owned debug package')
root = Path('D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1')
adb = 'D:/Android/sdk/platform-tools/adb.exe'
android = 'C:/Users/12648/AppData/AndroidCLI/android.exe'
label = sys.argv[1]
stamp = str(time.time_ns())
def run(args):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, timeout=60)
focus = run([adb, '-s', serial, 'shell', 'dumpsys', 'window']).stdout.decode('utf-8', 'replace')
current = next((x for x in focus.splitlines() if 'mCurrentFocus=' in x), '')
if package not in current:
    raise SystemExit('foreground package mismatch: ' + current)
png = run([adb, '-s', serial, 'exec-out', 'screencap', '-p']).stdout
if png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (1080, 2340):
    raise SystemExit('unexpected screenshot')
(root / (stamp + '.png')).write_bytes(png)
layout = root / (stamp + '.json')
run([android, 'layout', '--device', serial, '--full', '--flat', '--no-idle', '--output', str(layout)])
windows = json.loads(layout.read_text(encoding='utf-8'))
prefix = len(sys.argv) > 3 and sys.argv[3] == '--prefix'
hits = [n for w in windows for n in w.get('content', []) if (n.get('content-desc', '').startswith(label) if prefix else n.get('content-desc') == label) and 'CLICKABLE' in n.get('interactions', [])]
if len(hits) != 1:
    raise SystemExit('expected one clickable node for %r, got %d' % (label, len(hits)))
match = re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]', hits[0].get('bounds', ''))
if not match:
    raise SystemExit('invalid node bounds')
x1, y1, x2, y2 = map(int, match.groups())
if not (0 <= x1 < x2 <= 1080 and 0 <= y1 < y2 <= 2340):
    raise SystemExit('node outside screenshot')
focus2 = run([adb, '-s', serial, 'shell', 'dumpsys', 'window']).stdout.decode('utf-8', 'replace')
current2 = next((x for x in focus2.splitlines() if 'mCurrentFocus=' in x), '')
if package not in current2:
    raise SystemExit('foreground changed before tap')
run([adb, '-s', serial, 'shell', 'input', 'tap', str((x1+x2)//2), str((y1+y2)//2)])
print(json.dumps({'label': label, 'focus': current2, 'node': hits[0], 'screenshot': stamp + '.png', 'layout': layout.name}, ensure_ascii=False))
