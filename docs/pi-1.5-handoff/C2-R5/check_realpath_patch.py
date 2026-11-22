import hashlib
import json
from pathlib import Path
import subprocess

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
cwd = task / 'lens-check'
patch = out / 'lens-android-realpath.patch'
commands = []
for name, argv in [('check', ['git','-c','core.autocrlf=false','apply','--check',str(patch)]), ('apply',['git','-c','core.autocrlf=false','apply',str(patch)]), ('syntax',[r'D:\Programs\nodejs\node.exe','--check',str(cwd / 'dist/index.js')])]:
    p = subprocess.run(argv, cwd=cwd, capture_output=True)
    (out / ('realpath-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('realpath-' + name + '.stderr')).write_bytes(p.stderr)
    commands.append({'name':name,'argv':argv,'exit':p.returncode})
    if p.returncode: raise RuntimeError(name)
sha = hashlib.sha256((cwd / 'dist/index.js').read_bytes()).hexdigest()
if sha != hashlib.sha256((task / 'lens-realpath.js').read_bytes()).hexdigest(): raise RuntimeError('candidate mismatch')
(out / 'realpath-check.json').write_text(json.dumps({'commands':commands,'candidate_sha256':sha}, indent=2) + '\n', encoding='utf-8')
print(sha)
