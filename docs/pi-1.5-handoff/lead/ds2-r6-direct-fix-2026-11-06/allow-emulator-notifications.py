import json
import struct
import subprocess
import time
from pathlib import Path

adb = 'D:/Android/sdk/platform-tools/adb.exe'
android = 'C:/Users/12648/AppData/AndroidCLI/android.exe'
serial = 'emulator-5610'
root = Path('D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1')
def run(args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60).stdout
focus = run([adb, '-s', serial, 'shell', 'dumpsys', 'window']).decode('utf-8', 'replace')
if not any('mCurrentFocus=' in x and 'permissioncontroller' in x for x in focus.splitlines()):
    raise SystemExit('not permission controller foreground')
png = run([adb, '-s', serial, 'exec-out', 'screencap', '-p'])
if png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (1080, 2340):
    raise SystemExit('unexpected screenshot')
stamp = str(time.time_ns())
(root / (stamp + '-notification.png')).write_bytes(png)
path = root / (stamp + '-notification.json')
run([android, 'layout', '--device', serial, '--full', '--flat', '--no-idle', '--output', str(path)])
windows = json.loads(path.read_text(encoding='utf-8'))
targets = [w for w in windows if w.get('focused') and w.get('window-title') == 'Allow PiPocket to send you notifications?']
if len(targets) != 1:
    raise SystemExit('unexpected dialog')
nodes = [n for n in targets[0].get('content', []) if n.get('resource-id') == 'com.android.permissioncontroller:id/permission_allow_button' and n.get('text') == 'Allow' and 'CLICKABLE' in n.get('interactions', [])]
if len(nodes) != 1:
    raise SystemExit('expected one allow button')
focus = run([adb, '-s', serial, 'shell', 'dumpsys', 'window']).decode('utf-8', 'replace')
if not any('mCurrentFocus=' in x and 'permissioncontroller' in x for x in focus.splitlines()):
    raise SystemExit('dialog lost focus')
run([android, 'input', '--device', serial, 'tap', 'id=com.android.permissioncontroller:id/permission_allow_button'])
print(json.dumps({'layout': str(path), 'node': nodes[0]}))
