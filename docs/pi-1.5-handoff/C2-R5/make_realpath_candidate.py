import difflib
import hashlib
from pathlib import Path
import subprocess

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
def fix(text):
    for number in (2, 3):
        old = f'_require{number} = createRequire{number + 2}(import.meta.url);'
        new = f'_require{number} = createRequire{number + 2}(process.platform === "android" ? fs4.realpathSync(new URL(import.meta.url)) : import.meta.url);'
        if text.count(old) != 1: raise RuntimeError('unexpected source: ' + old)
        text = text.replace(old, new)
    return text
source = (task / 'lens-check/dist/index.js').read_text(encoding='utf-8')
fixed = fix(source)
diagnostic = fix((task / 'lens-tree-diagnostic.js').read_text(encoding='utf-8'))
(out / 'lens-android-realpath.patch').write_text(''.join(difflib.unified_diff(source.splitlines(keepends=True), fixed.splitlines(keepends=True), fromfile='a/dist/index.js', tofile='b/dist/index.js')), encoding='utf-8', newline='')
for name, content in [('lens-realpath.js', fixed), ('lens-realpath-diagnostic.js', diagnostic)]:
    p = task / name
    p.write_text(content, encoding='utf-8', newline='')
    result = subprocess.run([r'D:\Programs\nodejs\node.exe', '--check', str(p)], capture_output=True)
    (out / (name + '.syntax.stderr')).write_bytes(result.stderr)
    print(name, result.returncode, hashlib.sha256(p.read_bytes()).hexdigest())
    if result.returncode: raise SystemExit(result.returncode)
