import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

out = Path(__file__).resolve().parent
hand = out.parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip()).resolve()
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()
resume = hand / 'C2-R4/resume-20261105'
files = [resume / 'Cargo.lock', resume / 'ast-grep-0.51.0-source.tar', resume / 'artifacts/ast-grep-build-1', resume / 'artifacts/ast-grep-build-2', resume / 'artifacts/libast_grep-apk.so', resume / 'lens-android-lsp2.patch', resume / 'android-lsp-fixture.tar', hand / 'C3/fixed-npm.tgz', hand / 'C3-R3/final-ui/candidate-source.zip', hand / 'C3-R3/final-ui/pipocket-C3-R3-final-debug.apk']
rows = [{'path': str(p), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in files]
check = task / 'lens-check'
(check / 'dist').mkdir(parents=True)
src = task / 'fixed-npm/npm/node_modules/pi-lens/dist/index.js'
shutil.copyfile(src, check / 'dist/index.js')
commands = []
for name, args in [('check', ['git', '-c', 'core.autocrlf=false', 'apply', '--check', str(resume / 'lens-android-lsp2.patch')]), ('apply', ['git', '-c', 'core.autocrlf=false', 'apply', str(resume / 'lens-android-lsp2.patch')]), ('syntax', [r'D:\Programs\nodejs\node.exe', '--check', str(check / 'dist/index.js')])]:
    p = subprocess.run(args, cwd=check, capture_output=True)
    (out / ('patch-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('patch-' + name + '.stderr')).write_bytes(p.stderr)
    commands.append({'name': name, 'argv': args, 'exit': p.returncode})
    if p.returncode:
        raise RuntimeError(name + ' failed')
candidate_sha = sha(check / 'dist/index.js')
if candidate_sha != '26b8546d042ed1673dff4055a2fcfb20d20797e609037f3ed57e91a8b1ba01e7':
    raise RuntimeError('patched lens hash mismatch')
apk = resume / 'app-c2-cli-probe-debug.apk'
with zipfile.ZipFile(apk) as z:
    bad = z.testzip()
    entry = z.getinfo('lib/arm64-v8a/libast_grep.so')
    apk_entry_sha = hashlib.sha256(z.read(entry)).hexdigest()
result = {'inputs': rows, 'patch_commands': commands, 'patched_lens_sha256': candidate_sha, 'historical_apk': {'path': str(apk), 'sha256': sha(apk), 'bad_zip_entry': bad, 'entry': entry.filename, 'entry_sha256': apk_entry_sha, 'uncompressed': entry.file_size, 'compressed': entry.compress_size}}
(out / 'input-check.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2))
