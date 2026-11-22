import hashlib
import json
import os
import pathlib
import shutil
import uuid
import zipfile

out = pathlib.Path(__file__).resolve().parent
delivery = out.parents[1] / 'deepseek-workers/DS2-after-lead16-R7'
source = pathlib.Path('D:/PiAndroidTemp/workspaces/DS2-direct-20261106-2311a/integration-r6/app')
work = pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']) / ('leader-r7-review-' + uuid.uuid4().hex)
work.mkdir()
(out / ('WORKSPACE-' + work.name + '.txt')).write_text(str(work), encoding='utf-8')
def sha(p):
    return hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()
manifest = json.loads((delivery / 'SHA256.json').read_text(encoding='utf-8'))
bad = []
for row in manifest['files']:
    p = delivery / row['path']
    if not p.is_file() or p.stat().st_size != row['bytes'] or sha(p) != row['sha256']:
        bad.append(row['path'])
listed = {x['path'] for x in manifest['files']}
actual = {p.relative_to(delivery).as_posix() for p in delivery.rglob('*') if p.is_file()}
combined = hashlib.sha256('\n'.join('%s %d %s' % (x['sha256'], x['bytes'], x['path']) for x in manifest['files']).encode()).hexdigest()
assert not bad and actual - listed == {'SHA256.json'} and len(listed) == manifest['count'] and combined == manifest['combinedSha256']
apk = delivery / 'artifacts/pipocket-ds2r6-r7-integrated-debug.apk'
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    inputs = json.loads((delivery / 'INPUTS.json').read_text(encoding='utf-8'))
    assets = {name: hashlib.sha256(z.read('assets/flutter_assets/assets/engine/' + name)).hexdigest() for name in ('pi.tgz', 'npm.tgz', 'lens-assets.tgz', 'lens-assets-manifest.json', 'engine_manifest.json')}
    for name, digest in assets.items():
        assert inputs['frozen_lens_v4'][name] == digest
matrix = []
for name in ('matrix-events.jsonl', 'events-repeat-20261107-025933-r1.jsonl', 'events-repeat-20261107-031546-r2.jsonl'):
    p = delivery / 'checks' / name
    rows = [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
    tools = [x['data'] for x in rows if x['type'] == 'tool_result']
    matrix.append({'file': name, 'sha256': sha(p), 'rows': len(rows), 'sequences': [x['seq'] for x in rows],
                   'run_ids': sorted({x['run_id'] for x in rows}), 'tools': len(tools),
                   'unique_tools': sorted({x['toolName'] for x in tools}),
                   'errors': [x for x in tools if x.get('isError')],
                   'finals': [x['data'] for x in rows if x['type'] == 'fixture_final']})
app = work / 'app'
app.mkdir()
for name in ('lib', 'test', 'assets'):
    shutil.copytree(source / name, app / name)
for name in ('pubspec.yaml', 'pubspec.lock', 'analysis_options.yaml', '.metadata'):
    if (source / name).exists():
        shutil.copy2(source / name, app / name)
post = {}
for p in (delivery / 'after-images').rglob('*'):
    if not p.is_file():
        continue
    rel = p.relative_to(delivery / 'after-images')
    assert sha(app / rel) == sha(p), str(rel)
    post[rel.as_posix()] = sha(p)
record = {'work': str(work), 'app': str(app), 'delivery_files': len(listed), 'mismatches': bad,
          'manifest_sha256': sha(delivery / 'SHA256.json'), 'combined_sha256': combined,
          'apk_sha256': sha(apk), 'apk_zip_ok': True, 'assets': assets, 'post_images_match': post,
          'matrix': matrix, 'temp': {k: os.environ[k] for k in ('TEMP', 'TMP', 'TMPDIR')}}
(out / 'INPUT-VERIFY.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'work': str(work), 'files_verified': len(listed), 'matrix_tools': [x['tools'] for x in matrix]}, ensure_ascii=False))
