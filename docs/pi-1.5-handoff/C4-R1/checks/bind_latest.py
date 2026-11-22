"""Read-only binding of this run's old source to a newer C3 frozen delivery."""
from pathlib import Path
from datetime import datetime, timezone
import difflib
import hashlib
import json
import re
import zipfile

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[1]
OLD = BASE / 'C3-R4/final/candidate-source.zip'
LATEST = BASE / 'C3-R4/final-v2'
stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
SNAP = OUT / 'latest-v2-observed' / stamp
SNAP.mkdir(parents=True)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def file_sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()

def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

inputs = []
def read(path):
    raw = path.read_bytes()
    inputs.append({'path': path.relative_to(BASE).as_posix(), 'bytes': len(raw), 'sha256': digest(raw)})
    return raw

frozen = json.loads(read(LATEST / 'frozen.json'))
apk_binding = json.loads(read(LATEST / 'apk-binding.json'))
consumer = json.loads(read(BASE / 'C4-R1/consumer-audit/SOURCE-VERIFY.json'))
old_sha = file_sha(OLD)
new_source = LATEST / 'candidate-source.zip'
new_sha = file_sha(new_source)
assert old_sha == consumer['sourceArchiveSha256'] == 'd0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e'
assert new_sha == frozen['sha256']
inputs.extend([{'path': OLD.relative_to(BASE).as_posix(), 'bytes': OLD.stat().st_size, 'sha256': old_sha},
               {'path': new_source.relative_to(BASE).as_posix(), 'bytes': new_source.stat().st_size, 'sha256': new_sha}])
changed, consumers, assets, differences = [], [], [], []
apk_path = LATEST / 'pipocket-C3-R4-v2-debug.apk'
apk_sha = file_sha(apk_path)
assert apk_sha == apk_binding['sha256'] and apk_path.stat().st_size == apk_binding['bytes']
inputs.append({'path': apk_path.relative_to(BASE).as_posix(), 'bytes': apk_path.stat().st_size, 'sha256': apk_sha})
with zipfile.ZipFile(OLD) as old, zipfile.ZipFile(new_source) as new, zipfile.ZipFile(apk_path) as apk:
    old_names, new_names = set(old.namelist()), set(new.namelist())
    assert len(old_names) == len(new_names) == frozen['count'] == 600
    added, removed = sorted(new_names - old_names), sorted(old_names - new_names)
    assert not added and not removed
    for name in sorted(old_names):
        before, after = old.read(name), new.read(name)
        if before != after:
            changed.append({'path': name, 'oldSha256': digest(before), 'latestSha256': digest(after), 'oldBytes': len(before), 'latestBytes': len(after)})
            if name.endswith('.dart'):
                differences.extend(difflib.unified_diff(before.decode('utf-8').splitlines(keepends=True), after.decode('utf-8').splitlines(keepends=True),
                                                        fromfile='old/' + name, tofile='final-v2/' + name))
    for item in consumer['comparison']:
        name = item['member']
        before, after = old.read(name), new.read(name)
        assert digest(before) == item['candidateSha256']
        consumers.append({'path': name, 'bytes': len(after), 'oldSha256': digest(before), 'latestSha256': digest(after), 'byteEqual': before == after})
    for name in sorted(name for name in old_names if name.startswith('app/assets/engine/')):
        before, after = old.read(name), new.read(name)
        apk_member = 'assets/flutter_assets/' + name.removeprefix('app/')
        packed = apk.read(apk_member)
        assets.append({'path': name, 'bytes': len(after), 'oldSha256': digest(before), 'latestSha256': digest(after),
                       'byteEqual': before == after, 'apkMember': apk_member, 'apkSha256': digest(packed), 'apkMatchesLatestSource': packed == after})
    assert apk.testzip() is None
    assert all(item['byteEqual'] for item in consumers) and len(consumers) == 11
    assert all(item['byteEqual'] and item['apkMatchesLatestSource'] for item in assets) and len(assets) == 25
    assert json.loads(new.read('app/assets/engine/engine_manifest.json')) == apk_binding['asset_manifest'] == {'assetVersion': 13, 'piVersion': '1.5.0'}
    assert digest(new.read('app/assets/engine/pi.tgz')) == apk_binding['asset_sha256']
    assert digest(new.read('app/pubspec.lock')) == apk_binding['lock_sha256']

observed = []
checks_dir = BASE / 'C3-R4/final-v2-checks'
for name in ['final-checks.jsonl', 'final-result.json', 'analyze.stdout', 'analyze.stderr', 'logic.stdout', 'logic.stderr', 'runtime.stdout', 'runtime.stderr', 'source-after.json', 'source-drift.json']:
    path = checks_dir / name
    if not path.exists():
        observed.append({'path': path.relative_to(BASE).as_posix(), 'existsAtObservation': False})
        continue
    raw = read(path)
    (SNAP / name).write_bytes(raw)
    observed.append({'path': path.relative_to(BASE).as_posix(), 'existsAtObservation': True, 'snapshot': (SNAP / name).relative_to(OUT).as_posix(),
                     'bytesAtObservation': len(raw), 'sha256AtObservation': digest(raw), 'mayBeIncompleteIfSourceStillRunning': True})
commands_path = SNAP / 'final-checks.jsonl'
completed = []
if commands_path.exists():
    for line in commands_path.read_text(encoding='utf-8').splitlines(keepends=True):
        if line.endswith('\n'):
            completed.append(json.loads(line))
command_summary = [{'name': item['name'], 'exit': item.get('exit'), 'seconds': item.get('seconds')} for item in completed]
source_status = {name: next((item for item in command_summary if item['name'] == name), None) for name in ['analyze', 'logic', 'runtime']}
summary = {'classification': 'FACT', 'observedUtc': stamp, 'snapshotDirectory': SNAP.relative_to(OUT).as_posix(),
           'oldActuallyExecutedSourceSha256': old_sha, 'latestFrozenSourceSha256': new_sha,
           'oldMembers': 600, 'latestMembers': 600, 'changedFiles': changed, 'consumerFiles': consumers, 'engineAssets': assets,
           'elevenConsumerBytesAllEqual': True, 'twentyFiveEngineAssetBytesAllEqual': True,
           'latestApkSha256': apk_sha, 'latestApkMatchesRecordedBinding': True, 'latestApkZipIntegrity': True,
           'latestApkEngineAssetsMatchSource': True, 'latestAssetManifest': apk_binding['asset_manifest'],
           'c3LatestChecksObserved': observed, 'c3LatestChecksCompletedCommands': command_summary, 'c3LatestTestEndRecords': source_status,
           'scope': {'classification': 'INFERENCE', 'conclusion': 'This C4 run is bound to old d008 source. Unchanged 11 consumers and 25 assets map configuration/schema findings to final-v2; this does not certify behavior changed by latest chat_reducer.',
                     'falsifier': 'A newer frozen delivery changes any mapped consumer/assets, or a consumer behavior depends on the changed reducer path.'},
           'notClaimed': ['No final-v2 complete-source rerun by C4', 'C3 original logs are separate observations, not C4-executed results', 'No device/form/editor proof from host checks']}
save(SNAP / 'BINDING.json', summary)
save(SNAP / 'INPUTS-SHA256.json', inputs)
(SNAP / 'CHANGED.diff').write_text(''.join(differences), encoding='utf-8')
save(OUT / 'LATEST-V2-BINDING.json', summary)
save(OUT / 'OUTPUTS-SHA256.json', [{'path': path.relative_to(OUT).as_posix(), 'bytes': path.stat().st_size, 'sha256': file_sha(path)}
                                for path in sorted(OUT.rglob('*')) if path.is_file() and path.name != 'OUTPUTS-SHA256.json'])
print(json.dumps({'observedUtc': stamp, 'changed': [item['path'] for item in changed], 'mappedConsumersEqual': 11, 'mappedAssetsEqual': 25,
                  'apkSha256': apk_sha, 'c3LatestTestEndRecords': source_status}, ensure_ascii=False, indent=2))
