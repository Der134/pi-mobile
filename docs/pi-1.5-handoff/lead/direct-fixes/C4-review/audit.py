import datetime
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[5]
OUT = pathlib.Path(__file__).resolve().parent
HANDOFF = ROOT / 'docs/pi-1.5-handoff'
R1 = HANDOFF / 'C4-R1'
R2 = HANDOFF / 'C4-R2'
TEMP = pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C4-lead-review-'))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def run(argv, cwd=TEMP, env=None, timeout=90):
    p = subprocess.run(list(map(str, argv)), cwd=cwd, env=env, capture_output=True, timeout=timeout)
    return {'argv': list(map(str, argv)), 'cwd': str(cwd), 'exit': p.returncode,
            'stdout': p.stdout.decode('utf-8', 'replace'), 'stderr': p.stderr.decode('utf-8', 'replace')}


history_file = OUT / 'TEMP-HISTORY.json'
history = json.loads(history_file.read_text(encoding='utf-8')) if history_file.exists() else []
old_temp = OUT / 'TEMP.json'
if old_temp.exists():
    previous = json.loads(old_temp.read_text(encoding='utf-8'))
    if previous['root'] not in [entry['root'] for entry in history]:
        history.append(previous)
current_temp = {'root': str(TEMP), 'purpose': 'C4 lead isolated patch application and original cross-process red case',
                'retainedForRootCleanup': True}
history.append(current_temp)
write('TEMP.json', current_temp)
write('TEMP-HISTORY.json', history)
write('snapshot.json', {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       'C4R2ReportExists': (R2 / 'REPORT.md').exists(),
                       'C4R2ReadmeExists': (R2 / 'README.md').exists(),
                       'devicesAccessed': False, 'oldTempAccessed': False})

manifests = []
for rel in ['consumer-fix/SHA256.json', 'consumer-prep/SHA256.json', 'package-prep/SHA256.json']:
    mp = R2 / rel
    data = json.loads(mp.read_text(encoding='utf-8-sig'))
    entries = data.get('files', data) if isinstance(data, dict) else data
    if isinstance(entries, dict):
        entries = [dict(v, path=k) if isinstance(v, dict) else {'path': k, 'sha256': v} for k, v in entries.items()]
    checked = []
    for entry in entries:
        if 'auth' in pathlib.PurePosixPath(entry['path']).name.lower():
            checked.append({'path': entry['path'], 'skipped': 'auth-named file outside this review', 'matches': None})
            continue
        p = mp.parent / entry['path']
        exists = p.is_file()
        actual = sha(p) if exists else None
        checked.append({'path': entry['path'], 'exists': exists, 'matches': actual == entry['sha256'],
                        'actualSha256': actual, 'expectedSha256': entry['sha256']})
    manifests.append({'manifest': str(mp.relative_to(ROOT)), 'sha256': sha(mp),
                      'count': len(checked), 'mismatch': [e for e in checked if e['matches'] is False],
                      'skipped': [e for e in checked if e['matches'] is None], 'files': checked})
write('manifest-check.json', manifests)

source = HANDOFF / 'C3-R4/final-v2/candidate-source.zip'
target = TEMP / 'patch-check'
target.mkdir()
product_files = ['app/lib/ui/providers_page.dart', 'app/lib/chat_page.dart', 'app/lib/local_commands.dart']
with zipfile.ZipFile(source) as z:
    for n in product_files + ['app/test/logic/local_commands_test.dart']:
        p = target / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(z.read(n))
checks = []
for rel in ['consumer-fix/provider-form-lifecycle.patch', 'model-fix/model-picker-lifecycle.patch',
            'hint-fix/local-command-product.patch', 'hint-fix/aggregate-tests.patch']:
    patch = R2 / rel
    pre = run(['git', '-c', 'core.autocrlf=false', 'apply', '--check', patch], target)
    checks.append(pre)
    if pre['exit']:
        break
    checks.append(run(['git', '-c', 'core.autocrlf=false', 'apply', patch], target))
matches = []
for rel, final in [(product_files[0], R2/'consumer-fix/providers_page.dart'),
                   (product_files[1], R2/'model-fix/chat_page.dart'),
                   (product_files[2], R2/'hint-fix/local_commands.dart')]:
    matches.append({'path': rel, 'actualSha256': sha(target / rel),
                    'finalSha256': sha(final), 'matches': sha(target / rel) == sha(final)})
dart = pathlib.Path('F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe')
checks.append(run([dart, 'run', target / 'app/test/logic/local_commands_test.dart'], target))
write('patch-check.json', {'source': str(source.relative_to(ROOT)), 'sourceSha256': sha(source),
                          'commands': checks, 'finalMatches': matches})

runtime = TEMP / 'runtime'
runtime.mkdir()
with tarfile.open(HANDOFF / 'W3/candidate/app/assets/engine/pi.tgz', 'r:gz') as t:
    t.extractall(runtime, filter='data')
with tarfile.open(HANDOFF / 'C3/fixed-npm.tgz', 'r:gz') as t:
    ms = [m for m in t.getmembers() if m.name.startswith('npm/node_modules/pi-powerline-footer/')]
    t.extractall(runtime, members=ms, filter='data')
index = runtime / 'npm/node_modules/pi-powerline-footer/index.ts'
index.write_bytes((R1 / 'main-task/powerline-index.ts').read_bytes())
harness = TEMP / 'harness'
harness.mkdir()
for name in ['w4-rpc.mjs', 'write-powerline-once.mjs', 'replay-settings-race.dart']:
    shutil.copyfile(R1 / 'main-task' / name, harness / name)
(harness / 'sources').mkdir()
for name in ['config_store.dart', 'settings_merge.dart']:
    shutil.copyfile(R1 / 'main-task/sources' / name, harness / 'sources' / name)
race = TEMP / 'race'
for name in ['agent', 'cwd', 'home', 'logs', 'tmp']:
    (race / name).mkdir(parents=True, exist_ok=True)
settings = {'extensions': [str(index)], 'packages': [], 'sentinel': 42,
            'powerline': {'placement': 'below', 'welcome': False, 'workingVibes': {'enabled': False}}}
(race/'agent/settings.json').write_text(json.dumps(settings), encoding='utf-8')
env = {k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(W4_ROOT=str(race), W4_NODE='D:/Programs/nodejs/node.exe',
           W4_CLI=str(runtime/'pi-apk/dist/cli.js'), TMPDIR=str(race/'tmp'))
red = run([dart, 'run', harness/'replay-settings-race.dart', race,
           'D:/Programs/nodejs/node.exe', harness/'write-powerline-once.mjs'], harness, env, timeout=90)
write('race-command.json', red)
result = race/'logs/race-result.json'
if result.exists():
    shutil.copyfile(result, OUT/'race-result.json')
for name in ['extension-after.json', 'extension-raw.json']:
    p = race / 'logs' / name
    if p.exists():
        shutil.copyfile(p, OUT / name)
write('race-inputs.json', {'powerlineIndexSha256': sha(index),
                         'delegateFiles': {n: sha(harness/'sources'/n) for n in ['config_store.dart','settings_merge.dart']},
                         'engineAssetSha256': sha(HANDOFF/'W3/candidate/app/assets/engine/pi.tgz'),
                         'fixedNpmSha256': sha(HANDOFF/'C3/fixed-npm.tgz'),
                         'observedResultExists': result.exists(), 'expectedRedExit': 255})
print(json.dumps({'temp': str(TEMP), 'patchCommands': [c['exit'] for c in checks],
                  'matches': matches, 'redExit': red['exit'], 'result': result.exists(),
                  'manifestSummary': [{'manifest': m['manifest'], 'count': m['count'],
                                       'mismatch': len(m['mismatch'])} for m in manifests]}, ensure_ascii=False))
