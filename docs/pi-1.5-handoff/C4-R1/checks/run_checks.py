"""Re-run existing candidate checks in an owned system TEMP directory."""
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zipfile

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[1]
ARCHIVE = BASE / 'C3-R4/final/candidate-source.zip'
EXPECTED = 'd0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e'
DART = Path('F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe')
FLUTTER = Path('F:/flutter-sdk/bin/flutter.bat')
PUB_CACHE = Path('C:/Users/12648/AppData/Local/Pub/Cache')
SYSTEM_TEMP = Path(tempfile.gettempdir()).resolve()

def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

assert sha(ARCHIVE) == EXPECTED
ROOT = Path(tempfile.mkdtemp(prefix='pipocket-C4-R1-checks-')).resolve()
assert ROOT.parent == SYSTEM_TEMP and ROOT.name.startswith('pipocket-C4-R1-checks-')
REPO = ROOT / 'repo'
APP = REPO / 'app'
for name in ['tmp', 'settings-support', 'settings-evidence']:
    (ROOT / name).mkdir()
save('TEMP-OWNERSHIP.json', {'classification': 'FACT', 'ownedRoot': str(ROOT), 'systemTemp': str(SYSTEM_TEMP), 'createdBy': str(Path(__file__).resolve()), 'sharedOrRejectedDirectoryUsed': False})
source_files = []
with zipfile.ZipFile(ARCHIVE) as archive:
    assert len(archive.infolist()) == 600
    for item in archive.infolist():
        name = PurePosixPath(item.filename)
        assert not name.is_absolute() and '..' not in name.parts and ':' not in item.filename and '\\' not in item.filename
        assert name.name.lower() != 'auth.json'
        mode = item.external_attr >> 16
        assert not stat.S_ISLNK(mode)
        target = (REPO / Path(*name.parts)).resolve()
        assert target.is_relative_to(REPO.resolve())
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = archive.read(item)
        target.write_bytes(raw)
        source_files.append({'path': name.as_posix(), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})

manifest = json.loads((APP / 'assets/engine/engine_manifest.json').read_bytes())
assert manifest == {'assetVersion': 13, 'piVersion': '1.5.0'}
save('SOURCE-BEFORE.json', source_files)
save('INPUT.json', {'classification': 'FACT', 'archive': str(ARCHIVE.relative_to(BASE)).replace('\\', '/'), 'sha256': EXPECTED,
                    'archiveMembers': 600, 'extractedFiles': len(source_files), 'manifest': manifest,
                    'noArchiveAuthJsonMember': True, 'isolatedSyntheticConfigsOnly': True,
                    'dartSha256': sha(DART), 'flutterBatSha256': sha(FLUTTER), 'pubCache': str(PUB_CACHE)})
environment = dict(os.environ, PUB_CACHE=str(PUB_CACHE), TEMP=str(ROOT / 'tmp'), TMP=str(ROOT / 'tmp'), TMPDIR=str(ROOT / 'tmp'),
                   CI='true', DART_SUPPRESS_ANALYTICS='true', FLUTTER_SUPPRESS_ANALYTICS='true',
                   C1_R2_SUPPORT=str(ROOT / 'settings-support'), C1_R2_EVIDENCE=str(ROOT / 'settings-evidence'))
commands = []

def run(name, command, cwd=APP):
    started = time.monotonic()
    print('START', name, flush=True)
    with (OUT / (name + '.stdout.txt')).open('wb') as stdout, (OUT / (name + '.stderr.txt')).open('wb') as stderr:
        result = subprocess.run([str(value) for value in command], cwd=cwd, env=environment, stdout=stdout, stderr=stderr)
    record = {'name': name, 'argv': [str(value) for value in command], 'cwd': str(cwd), 'exitCode': result.returncode,
              'seconds': round(time.monotonic() - started, 3), 'finishedUtc': datetime.now(timezone.utc).isoformat(),
              'stdout': name + '.stdout.txt', 'stderr': name + '.stderr.txt'}
    commands.append(record)
    save('COMMANDS.json', commands)
    print('END', name, result.returncode, record['seconds'], flush=True)
    return result.returncode

codes = {}
completed = False
try:
    codes['toolchain-version'] = run('toolchain-version', [DART, '--version'])
    lock = APP / 'pubspec.lock'
    original_lock = lock.read_bytes()
    try:
        codes['pub-get-offline'] = run('pub-get-offline', [FLUTTER, '--no-version-check', 'pub', 'get', '--offline', '--enforce-lockfile'])
        generated_lock = lock.read_bytes()
        equivalent_lock = original_lock.replace(b'\r\n', b'\n') == generated_lock.replace(b'\r\n', b'\n')
        save('LOCK-CHECK.json', {'classification': 'FACT', 'beforeSha256': hashlib.sha256(original_lock).hexdigest(),
                                'pubGetResultSha256': hashlib.sha256(generated_lock).hexdigest(), 'equivalentAfterEolNormalization': equivalent_lock,
                                'originalBytesRestored': True})
    finally:
        lock.write_bytes(original_lock)
    assert lock.read_bytes() == original_lock
    assert codes['pub-get-offline'] == 0 and equivalent_lock
    package_info = []
    for name in ['package_config.json', 'package_graph.json']:
        path = APP / '.dart_tool' / name
        package_info.append({'path': name, 'bytes': path.stat().st_size, 'sha256': sha(path)})
    save('RESOLUTION-SHA256.json', package_info)
    codes['analyze'] = run('analyze', [DART, 'analyze'])
    powershell = shutil.which('pwsh') or shutil.which('powershell')
    assert powershell
    codes['logic'] = run('logic', [powershell, '-NoProfile', '-File', REPO / 'tools/run-logic-tests.ps1'])
    codes['runtime-config-provider-ui'] = run('runtime-config-provider-ui', [FLUTTER, '--no-version-check', 'test', '--no-pub',
                    '--reporter', 'expanded', '--concurrency=1', '--timeout=30s',
                    'test/host/settings_manager_host.dart', 'test/runtime/data_safety_test.dart', 'test/runtime/extension_ui_host_test.dart'])
    evidence_files = []
    evidence_root = ROOT / 'settings-evidence'
    with zipfile.ZipFile(OUT / 'settings-host-synthetic-evidence.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(evidence_root.rglob('*')):
            if path.is_file():
                relative = path.relative_to(evidence_root).as_posix()
                archive.write(path, relative)
                evidence_files.append({'path': relative, 'bytes': path.stat().st_size, 'sha256': sha(path)})
    with zipfile.ZipFile(OUT / 'settings-host-synthetic-evidence.zip') as archive:
        assert archive.testzip() is None
        assert all(hashlib.sha256(archive.read(item['path'])).hexdigest() == item['sha256'] for item in evidence_files)
    save('SYNTHETIC-EVIDENCE-SHA256.json', {'classification': 'FACT', 'allCredentials': 'New isolated fake fixtures generated by existing SettingsManager host test, never user data', 'files': evidence_files})
    source_after = [{'path': row['path'], 'bytes': (REPO / row['path']).stat().st_size, 'sha256': sha(REPO / row['path'])} for row in source_files]
    save('SOURCE-AFTER.json', source_after)
    drift = [{'before': before, 'after': after} for before, after in zip(source_files, source_after) if before != after]
    save('SOURCE-DRIFT.json', drift)
    assert not drift
    completed = True
finally:
    save('RESULT.json', {'classification': 'FACT', 'exitCodes': codes, 'sourceInventoryCompleted': completed,
                         'allCommandsSucceeded': completed and all(value == 0 for value in codes.values()),
                         'actualModelRequests': 0, 'deviceActions': 0, 'productMutations': 0,
                         'scope': 'Independent current run of unchanged fixed C3-R4 source; host tests use actual Flutter-loaded SettingsManager/ConfigStore with generated fake configs; not device/form proof or real user-data proof.'})
    resolved = ROOT.resolve()
    assert resolved == ROOT and resolved.parent == SYSTEM_TEMP and resolved.name.startswith('pipocket-C4-R1-checks-')
    assert resolved.is_dir() and not resolved.is_symlink()
    remaining = sum(1 for path in resolved.rglob('*') if path.is_file())
    shutil.rmtree(resolved)
    save('CLEANUP.json', {'classification': 'FACT', 'resolvedTarget': str(resolved), 'systemTemp': str(SYSTEM_TEMP),
                          'validatedOwnedPrefix': 'pipocket-C4-R1-checks-', 'filesBeforeCleanup': remaining,
                          'targetAbsentAfterCleanup': not resolved.exists(), 'sharedOrRejectedDirectoryTouched': False})
    print('OWNED TEMP CLEANED', flush=True)

raise SystemExit(0 if completed and all(value == 0 for value in codes.values()) else 1)
