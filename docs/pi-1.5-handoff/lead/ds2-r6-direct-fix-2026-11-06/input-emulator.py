import json
import struct
import subprocess
import sys
import time
from pathlib import Path

package = sys.argv[2] if len(sys.argv) > 2 else 'com.pipocket.pipoc.codexlifecycle.debug'
if package not in ('com.pipocket.pipoc.codexlifecycle.debug', 'com.pipocket.pipoc.codexlensv6.debug'):
    raise SystemExit('package is not an owned debug package')
serial = 'emulator-5610'
root = Path('D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1')
android = 'C:/Users/12648/AppData/AndroidCLI/android.exe'
adb = 'D:/Android/sdk/platform-tools/adb.exe'
value = sys.argv[1]
if not value or len(value) > 500 or '\n' in value or '\r' in value:
    raise SystemExit('unsupported input')
def run(args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
def current_focus():
    out = run([adb, '-s', serial, 'shell', 'dumpsys', 'window']).stdout.decode('utf-8', 'replace')
    return next((x for x in out.splitlines() if 'mCurrentFocus=' in x), '')
def layout(tag):
    path = root / (str(time.time_ns()) + '-' + tag + '.json')
    run([android, 'layout', '--device', serial, '--full', '--flat', '--no-idle', '--output', str(path)])
    return path, json.loads(path.read_text(encoding='utf-8'))
if package not in current_focus():
    raise SystemExit('foreground mismatch')
png = run([adb, '-s', serial, 'exec-out', 'screencap', '-p']).stdout
if png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (1080, 2340):
    raise SystemExit('unexpected screenshot')
before_path, before = layout('before-input')
fields = [n for w in before for n in w.get('content', []) if n.get('class') == 'android.widget.EditText']
if len(fields) != 1 or fields[0].get('text', ''):
    raise SystemExit('expected one empty EditText')
if package not in current_focus():
    raise SystemExit('foreground changed')
run([android, 'input', '--device', serial, 'text', value, 'clz=android.widget.EditText'])
after_path, after = layout('after-input')
fields2 = [n for w in after for n in w.get('content', []) if n.get('class') == 'android.widget.EditText']
if len(fields2) != 1 or fields2[0].get('text') != value or package not in current_focus():
    raise SystemExit('input readback mismatch; nothing submitted; inspect ' + str(after_path))
print(json.dumps({'before': str(before_path), 'after': str(after_path), 'field': fields2[0], 'submitted': False}, ensure_ascii=False))
