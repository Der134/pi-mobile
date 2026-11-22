"""Read-only C2 environment check; writes evidence to a new output directory."""
import concurrent.futures
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

if len(sys.argv) != 2:
    raise SystemExit('Usage: python preflight.py <new-evidence-directory>')
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=False)
root = Path(__file__).resolve().parents[4]
adb = Path(r'D:\Android\sdk\platform-tools\adb.exe')
commands = [
    ('adb-version', [str(adb), 'version']),
    ('adb-devices', [str(adb), 'devices', '-l']),
    ('ast-tag', ['git', 'ls-remote', 'https://github.com/ast-grep/ast-grep.git',
                 'refs/tags/0.51.0', 'refs/tags/0.51.0^{}']),
    ('rust-source', ['curl.exe', '--fail', '--head', '--location', '--max-time', '20',
                     'https://static.rust-lang.org/rustup/dist/x86_64-pc-windows-msvc/rustup-init.exe']),
    ('lsp-source', [r'D:\Programs\nodejs\npm.cmd', 'view',
                    'typescript-language-server@5.3.0', 'version', 'dist.integrity',
                    '--json', '--registry=https://registry.npmjs.org/']),
]

with tempfile.TemporaryDirectory(prefix='pi-c2-preflight-') as temp:
    task_root = Path(temp)
    for name in ['user.npmrc', 'global.npmrc']:
        (task_root / name).write_text('', encoding='utf-8')
    env = dict(os.environ)
    env.update({'NPM_CONFIG_USERCONFIG': str(task_root / 'user.npmrc'),
                'NPM_CONFIG_GLOBALCONFIG': str(task_root / 'global.npmrc'),
                'NPM_CONFIG_CACHE': str(task_root / 'npm-cache'),
                'NPM_CONFIG_FETCH_RETRIES': '0', 'NPM_CONFIG_FETCH_TIMEOUT': '20000',
                'GIT_TERMINAL_PROMPT': '0'})

    def run(item):
        name, args = item
        try:
            proc = subprocess.run(args, cwd=task_root, env=env,
                                  capture_output=True, timeout=30)
            code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as error:
            code, stdout, stderr = None, error.stdout or b'', error.stderr or b''
            stderr += b'\nTimed out after 30 seconds'
        except OSError as error:
            code, stdout, stderr = None, b'', str(error).encode('utf-8')
        (out / (name + '.stdout')).write_bytes(stdout)
        (out / (name + '.stderr')).write_bytes(stderr)
        return {'name': name, 'argv': args, 'exit': code}

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(run, commands))
    record = {'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'repository': str(root), 'cwd': temp,
              'adb_sha256': hashlib.sha256(adb.read_bytes()).hexdigest() if adb.is_file() else None,
              'results': results}
    (out / 'commands.json').write_text(json.dumps(record, indent=2), encoding='utf-8')

(out / 'cleanup.json').write_text(json.dumps({'path': temp, 'exists_after': Path(temp).exists()}), encoding='utf-8')
print(json.dumps(results))
print('Inspect outputs: exit 0 alone does not prove a device or matching tag exists.')
raise SystemExit(0 if all(row['exit'] == 0 for row in results) else 1)
