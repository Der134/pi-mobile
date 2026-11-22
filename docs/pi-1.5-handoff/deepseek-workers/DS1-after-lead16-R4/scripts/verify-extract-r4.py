"""DS1-R4: verify + safely extract the fixed candidate source into the DS1 D task root.

Reads the F: sealed ZIP (read-only), checks full sha256/size/members/testzip, rejects absolute,
drive-letter, traversal and link members, extracts to <root>/repo, then verifies the three fixed
asset hashes and engine_manifest content. Writes checks/EXTRACT-R4.json. No write into F:.
"""
import hashlib
import json
import time
import zipfile
from pathlib import Path

ROOT = Path('D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
EXPECT_SHA = '7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659'
EXPECT_BYTES = 427334154
EXPECT_MEMBERS = 622
EXPECT = {
    'app/assets/engine/pi.tgz': '0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505',
    'app/assets/engine/npm.tgz': 'cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866',
    'app/assets/engine/engine_manifest.json': '31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2',
}


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


rep = {'zip': str(ZIP).replace('\\', '/'), 'startedAt': time.strftime('%Y-%m-%dT%H:%M:%S%z')}
t0 = time.time()
rep['sha256'] = sha(ZIP)
rep['bytes'] = ZIP.stat().st_size
if rep['sha256'] != EXPECT_SHA:
    raise SystemExit('sha256 mismatch: ' + rep['sha256'])
if rep['bytes'] != EXPECT_BYTES:
    raise SystemExit('byte size mismatch: %d' % rep['bytes'])

zf = zipfile.ZipFile(ZIP)
infos = zf.infolist()
rep['members'] = len(infos)
if len(infos) != EXPECT_MEMBERS:
    raise SystemExit('member count mismatch: %d' % len(infos))
rep['testzip'] = zf.testzip()
if rep['testzip'] is not None:
    raise SystemExit('zip integrity failure: ' + rep['testzip'])

bad = []
for i in infos:
    name = i.filename
    norm = name.replace('\\', '/')
    if norm.startswith('/') or (len(norm) > 1 and norm[1] == ':') or norm.startswith('//'):
        bad.append(['absolute', name])
    parts = norm.split('/')
    if '..' in parts:
        bad.append(['traversal', name])
    if i.is_dir():
        continue
    mode = (i.external_attr >> 16) & 0xFFFF
    if (mode & 0xF000) == 0xA000:
        bad.append(['symlink', name])
    if i.flag_bits & 0x1:
        bad.append(['encrypted', name])
rep['rejectedMembers'] = bad
if bad:
    raise SystemExit('unsafe zip members: ' + json.dumps(bad[:5]))

repo = ROOT / 'repo'
if repo.exists():
    raise SystemExit('refusing to reuse existing repo dir: ' + str(repo))
n = 0
total = 0
for i in infos:
    if i.is_dir():
        continue
    data = zf.read(i.filename)
    out = repo / i.filename
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    n += 1
    total += len(data)
rep['extractedFiles'] = n
rep['extractedBytes'] = total
rep['seconds'] = round(time.time() - t0, 2)

assets = {}
ok = True
for rel, want in EXPECT.items():
    p = repo / rel
    got = sha(p)
    assets[rel] = {'sha256': got, 'bytes': p.stat().st_size, 'match': got == want}
    ok = ok and got == want
manifest = json.loads((repo / 'app/assets/engine/engine_manifest.json').read_text(encoding='utf-8-sig'))
rep['assets'] = assets
rep['engineManifest'] = manifest
if not ok:
    raise SystemExit('fixed asset hash mismatch: ' + json.dumps(assets))
if manifest.get('assetVersion') != 16 or manifest.get('piVersion') != '1.5.0':
    raise SystemExit('engine_manifest unexpected: ' + json.dumps(manifest))

app = repo / 'app'
test_file = app / 'test/host/leader_settings_closeout_test.dart'
rep['appDir'] = str(app)
rep['testFilePresent'] = test_file.is_file()
if not test_file.is_file():
    raise SystemExit('missing requested host test: ' + str(test_file))
rep['localPropertiesPresent'] = [str(p.relative_to(repo)).replace('\\', '/') for p in repo.rglob('local.properties')]
rep['pubspecVersion'] = None
pubspec = app / 'pubspec.yaml'
if pubspec.is_file():
    for line in pubspec.read_text(encoding='utf-8').splitlines():
        if line.startswith('version:'):
            rep['pubspecVersion'] = line.split(':', 1)[1].strip()
            break
rep['finishedAt'] = time.strftime('%Y-%m-%dT%H:%M:%S%z')
out = ROOT / 'checks/EXTRACT-R4.json'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k: rep[k] for k in ('sha256', 'bytes', 'members', 'testzip', 'extractedFiles', 'extractedBytes', 'seconds', 'engineManifest', 'testFilePresent')}, ensure_ascii=False))
