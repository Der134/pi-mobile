import json
import os
from pathlib import Path
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
work = Path(json.loads((OUT / 'baseline/work-location.json').read_text())['work'])
scratch = work / 'c2-r2-prerequisites-2'
scratch.mkdir(exist_ok=False)
(scratch / 'npmrc').write_text('', encoding='utf-8')
(scratch / 'global-npmrc').write_text('', encoding='utf-8')
env = dict(os.environ)
env.update({'C2_TYPESCRIPT_ROOT': r'D:\Programs\Trae\resources\app\extensions\node_modules\typescript',
            'NPM_CONFIG_USERCONFIG': str(scratch / 'npmrc'), 'NPM_CONFIG_GLOBALCONFIG': str(scratch / 'global-npmrc'),
            'NPM_CONFIG_CACHE': str(scratch / 'npm-cache'), 'NPM_CONFIG_UPDATE_NOTIFIER': 'false',
            'NPM_CONFIG_FETCH_RETRIES': '0', 'NPM_CONFIG_FETCH_TIMEOUT': '10000'})
jobs = [
    ('typescript-compiler', [r'D:\Programs\nodejs\node.exe', str(OUT / 'ts-offline-probe.cjs')]),
    ('npm-registry', [r'D:\Programs\nodejs\npm.cmd', 'view', 'typescript-language-server@5.3.0', 'version', '--json', '--registry=https://registry.npmjs.org/']),
    ('rustup-download', ['curl.exe', '--fail', '--location', '--max-time', '12', '--output', str(scratch/'rustup-init.exe'), 'https://static.rust-lang.org/rustup/dist/x86_64-pc-windows-msvc/rustup-init.exe']),
]
logs = OUT / 'prerequisites-2'
logs.mkdir(exist_ok=False)
records = []
for name, argv in jobs:
    try:
        p = subprocess.run(argv, cwd=scratch, env=env, capture_output=True, timeout=20)
        code, stdout, stderr, timed_out = p.returncode, p.stdout, p.stderr, False
    except subprocess.TimeoutExpired as e:
        code, stdout, stderr, timed_out = None, e.stdout or b'', e.stderr or b'', True
    except OSError as e:
        code, stdout, stderr, timed_out = None, b'', str(e).encode('utf-8'), False
    (logs / (name+'.stdout')).write_bytes(stdout)
    (logs / (name+'.stderr')).write_bytes(stderr)
    records.append({'name':name, 'cwd':str(scratch), 'argv':argv, 'exit':code, 'timeout':timed_out,
                    'controlled_environment': {k:env[k] for k in ['C2_TYPESCRIPT_ROOT','NPM_CONFIG_USERCONFIG','NPM_CONFIG_GLOBALCONFIG','NPM_CONFIG_CACHE','NPM_CONFIG_FETCH_RETRIES','NPM_CONFIG_FETCH_TIMEOUT']}})
(logs/'commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(json.dumps(records,indent=2))
