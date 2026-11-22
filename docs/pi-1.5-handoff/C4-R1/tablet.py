import argparse, hashlib, json, re, struct, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'tablet'
OUT.mkdir(exist_ok=True)
ADB = ['D:/Android/sdk/platform-tools/adb.exe', '-s', '02888C1205441540']
ANDROID = 'C:/Users/12648/AppData/AndroidCLI/android.exe'
PACKAGE = 'com.pipocket.pipoc'

def run(args):
    result = subprocess.run(args, capture_output=True, timeout=45)
    with (OUT / 'commands.jsonl').open('a', encoding='utf-8') as log:
        log.write(json.dumps({'time': time.time(), 'cwd': str(Path.cwd()), 'argv': args,
                              'exit': result.returncode}, ensure_ascii=False) + '\n')
    if result.returncode:
        raise RuntimeError(result.stderr.decode('utf-8', errors='replace'))
    return result.stdout

def snapshot(label):
    focus = run([*ADB, 'shell', 'dumpsys', 'window']).decode('utf-8', errors='replace')
    (OUT / (label + '-focus.txt')).write_text(focus, encoding='utf-8')
    assert any('mCurrentFocus=' in line and PACKAGE + '/' in line for line in focus.splitlines()), 'foreground guard failed'
    layout = OUT / (label + '.json')
    run([ANDROID, 'layout', '--device', ADB[-1], '--full', '--output', str(layout)])
    shot = OUT / (label + '.png')
    run([ANDROID, 'screen', 'capture', '--device', ADB[-1], '-o', str(shot)])
    data = shot.read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    dimensions = struct.unpack('>II', data[16:24])
    assert dimensions in [(2136, 3200), (3200, 2136)], dimensions
    (OUT / (label + '-screen.json')).write_text(json.dumps({'size': dimensions, 'sha256': hashlib.sha256(data).hexdigest(), 'package': PACKAGE}), encoding='utf-8')
    nodes = []
    def walk(value):
        if isinstance(value, list):
            for child in value: walk(child)
        elif isinstance(value, dict):
            nodes.append(value)
            for key in ['children', 'content']: walk(value.get(key, []))
    walk(json.loads(layout.read_text(encoding='utf-8')))
    for node in nodes:
        if node.get('text') or node.get('content-desc'):
            print(node.get('text', ''), node.get('content-desc', ''), node.get('bounds', ''))
    return nodes

def fresh_layout(label):
    focus = run([*ADB, 'shell', 'dumpsys', 'window']).decode('utf-8', errors='replace')
    (OUT / (label + '-focus.txt')).write_text(focus, encoding='utf-8')
    assert any('mCurrentFocus=' in line and PACKAGE + '/' in line for line in focus.splitlines()), 'foreground guard failed'
    layout = OUT / (label + '.json')
    run([ANDROID, 'layout', '--device', ADB[-1], '--full', '--output', str(layout)])
    nodes = []
    def walk(value):
        if isinstance(value, list):
            for child in value: walk(child)
        elif isinstance(value, dict):
            nodes.append(value)
            for key in ['children', 'content']: walk(value.get(key, []))
    walk(json.loads(layout.read_text(encoding='utf-8')))
    return nodes

parser = argparse.ArgumentParser()
parser.add_argument('label')
parser.add_argument('--tap')
parser.add_argument('--prefix', action='store_true')
parser.add_argument('--trailing-button', action='store_true')
parser.add_argument('--package', default=PACKAGE)
parser.add_argument('--class-name')
args = parser.parse_args()
PACKAGE = args.package
nodes = fresh_layout(args.label) if args.tap else snapshot(args.label)
if args.tap:
    candidates = [n for n in nodes if (n.get('class') == args.class_name if args.class_name else ((n.get('text', '').startswith(args.tap) or n.get('content-desc', '').startswith(args.tap)) if args.prefix else (n.get('text') == args.tap or n.get('content-desc') == args.tap)))]
    assert len(candidates) == 1, candidates
    node = candidates[0]
    assert node.get('clickable') in [True, 'true'] or 'CLICKABLE' in node.get('interactions', []), node
    x1,y1,x2,y2 = map(int, re.findall(r'\d+', node['bounds']))
    x = x2 - 100 if args.trailing_button else (x1+x2)//2
    run([*ADB, 'shell', 'input', 'tap', str(x), str((y1+y2)//2)])
    print('TAPPED', args.tap, node['bounds'])
