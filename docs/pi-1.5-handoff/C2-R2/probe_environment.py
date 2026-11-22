import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / 'environment'
OUT.mkdir(exist_ok=False)
records = []
commands = [
    ('cargo', ['cargo', '--version']),
    ('rustc', ['rustc', '--version']),
    ('rustup', ['rustup', 'show']),
    ('clang', [r'D:\Android\sdk\ndk\28.2.13676358\toolchains\llvm\prebuilt\windows-x86_64\bin\aarch64-linux-android24-clang.cmd', '--version']),
    ('remote-tag', ['git', '-c', 'credential.helper=', '-c', 'core.askPass=', 'ls-remote', 'https://github.com/ast-grep/ast-grep.git', 'refs/tags/0.51.0', 'refs/tags/0.51.0^{}']),
    ('npm-cache', [r'D:\Programs\nodejs\npm.cmd', 'cache', 'ls', 'typescript-language-server']),
    ('npm-cache-ts', [r'D:\Programs\nodejs\npm.cmd', 'cache', 'ls', 'typescript']),
]
for name, argv in commands:
    try:
        p = subprocess.run(argv, cwd=ROOT, capture_output=True, timeout=25,
                           env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})
        code, stdout, stderr, timeout = p.returncode, p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:
        code, stdout, stderr, timeout = None, e.stdout or b'', e.stderr or b'', True
    except OSError as e:
        code, stdout, stderr, timeout = None, b'', str(e).encode('utf-8'), False
    (OUT / (name + '.stdout')).write_bytes(stdout)
    (OUT / (name + '.stderr')).write_bytes(stderr)
    records.append({'name': name, 'argv': argv, 'cwd': str(ROOT), 'exit': code, 'timeout': timeout})
roots = [Path(r'C:\Users\12648\.pi\agent\npm\node_modules'), Path(r'D:\Programs\nodejs\node_modules')]
packages = []
for root in roots:
    for name in ['typescript', 'typescript-language-server', '@ast-grep/cli']:
        f = root / name / 'package.json'
        if f.is_file():
            b = f.read_bytes()
            obj = json.loads(b.decode('utf-8-sig'))
            packages.append({'path': str(f), 'version': obj.get('version'), 'license': obj.get('license'), 'sha256': hashlib.sha256(b).hexdigest()})
        else:
            packages.append({'path': str(f), 'missing': True})
(OUT / 'commands.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
(OUT / 'packages.json').write_text(json.dumps(packages, indent=2), encoding='utf-8')
print(json.dumps(records, indent=2))
