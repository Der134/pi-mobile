from pathlib import Path
import json, subprocess, sys

out = Path(__file__).resolve().parent
work = Path(json.loads((out/'work-root.json').read_text(encoding='utf-8'))['root'])
source = work/'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5'
pkg = source/'packages/schema'
node = 'D:/Programs/nodejs/node.exe'
npm = 'D:/Programs/nodejs/npm.cmd'
commands = {
    'suite': [node, str(out/'run-suite.mjs'), str(pkg), str(out/'fixed-suite.json')],
    'vocabulary': [node, str(work/'vocabulary/vocabulary-regressions.mjs'), str(pkg)],
    'coerce-policy': [node, str(work/'vocabulary/vocabulary-coerce-regressions.mjs'), str(pkg)],
    'build': [npm, 'run', 'build', '--workspace', 'packages/schema'],
    'vitest': [npm, 'test', '--workspace', 'packages/schema', '--', '--reporter=dot'],
}
for name in sys.argv[1:]:
    args = commands[name]
    result = subprocess.run(args, cwd=source, capture_output=True, timeout=240)
    (out/(name+'.stdout')).write_bytes(result.stdout)
    (out/(name+'.stderr')).write_bytes(result.stderr)
    (out/(name+'-command.json')).write_text(json.dumps({'args':args,'cwd':str(source),'exit':result.returncode},indent=2),encoding='utf-8')
    print(name, result.returncode, result.stdout.decode('utf-8',errors='replace')[-500:], flush=True)
    if result.returncode: sys.exit(result.returncode)
