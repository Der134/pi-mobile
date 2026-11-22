import io
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from PIL import Image

out = Path(__file__).resolve().parent
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
label = sys.argv[1]
name = sys.argv[2]
def run(args):
    p = subprocess.run([adb, '-s', serial, *args], capture_output=True, timeout=30)
    if p.returncode: raise RuntimeError((args, p.stderr.decode(errors='replace')))
    return p.stdout
if run(['emu', 'avd', 'name']).decode().splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
focus = run(['shell', 'dumpsys', 'window']).decode(errors='replace')
line = next((x for x in focus.splitlines() if 'mCurrentFocus=' in x), '')
if 'com.pipocket.pipoc.debug' not in line: raise RuntimeError('wrong foreground: ' + line)
image = run(['exec-out', 'screencap', '-p'])
size = Image.open(io.BytesIO(image)).size
if size != (1080, 1920): raise RuntimeError('wrong screenshot size: ' + repr(size))
(out / (name + '.png')).write_bytes(image)
run(['shell', 'uiautomator', 'dump', '/sdcard/c2r5-click.xml'])
xml = run(['exec-out', 'cat', '/sdcard/c2r5-click.xml'])
(out / (name + '.xml')).write_bytes(xml)
nodes = [n for n in ET.fromstring(xml).iter('node') if n.get('content-desc') == label and n.get('clickable') == 'true' and n.get('enabled') == 'true']
if len(nodes) != 1: raise RuntimeError('label not unique and clickable: ' + label)
bounds = list(map(int, re.findall(r'\d+', nodes[0].get('bounds'))))
x, y = (bounds[0]+bounds[2])//2, (bounds[1]+bounds[3])//2
run(['shell', 'input', 'tap', str(x), str(y)])
(out / (name + '.json')).write_text(json.dumps({'focus':line, 'size':size, 'label':label, 'bounds':bounds, 'tap':[x,y]}, indent=2) + '\n', encoding='utf-8')
print(label, x, y)
