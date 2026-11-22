from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import zipfile

out = Path(__file__).resolve().parent
root = out.parent
meta = json.loads((root / 'TEMP.json').read_text())
work, repo = Path(meta['root']), Path(meta['repo'])
build = json.loads((out / 'BUILD.json').read_text())
assert build['exit'] == 0 and build['builtMessageFound']
assert json.loads((out / 'ANALYZE.json').read_text())['exit'] == 0
source = work / 'build-debug-v2/app/build/app/outputs/flutter-apk/app-debug.apk'
old = work / 'build-debug/app/build/app/outputs/flutter-apk/app-debug.apk'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(source) != sha(old), 'stale invalid asset15 APK'
env = dict(os.environ, JAVA_HOME='C:/Program Files/Java/jdk-22')
checks = []
for name, argv in [
    ('badging', ['D:/Android/sdk/build-tools/36.0.0/aapt.exe', 'dump', 'badging', str(source)]),
    ('signature', ['D:/Android/sdk/build-tools/36.0.0/apksigner.bat', 'verify', '--verbose', '--print-certs', str(source)]),
]:
    p = subprocess.run(argv, env=env, capture_output=True, timeout=90)
    (out / ('APK-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('APK-' + name + '.stderr')).write_bytes(p.stderr)
    assert p.returncode == 0, p.stderr
    checks.append({'argv': argv, 'exit': p.returncode})
badging = (out / 'APK-badging.stdout').read_text()
assert "package: name='com.pipocket.pipoc.lead.debug'" in badging
assert "native-code: 'arm64-v8a'" in badging
assets = {}
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    for name in ['pi.tgz', 'npm.tgz', 'engine_manifest.json', 'lens-assets.tgz', 'lens-assets-manifest.json']:
        matches = [m.filename for m in z.infolist() if m.filename == 'assets/flutter_assets/assets/engine/' + name]
        if name == 'lens-assets-manifest.json' and not matches:
            continue
        assert len(matches) == 1, name
        data = z.read(matches[0])
        expected = (repo / 'app/assets/engine' / name).read_bytes()
        assert data == expected, name
        assets[name] = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    natives = [m.filename for m in z.infolist() if m.filename.startswith('lib/')]
    for n in ['lib/arm64-v8a/libast_grep.so', 'lib/arm64-v8a/libnode.so']:
        assert n in natives
    assert hashlib.sha256(z.read('lib/arm64-v8a/libast_grep.so')).hexdigest() == 'ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def'
target = out / 'pipocket-engine16-lead-debug.apk'
shutil.copyfile(source, target)
assert sha(source) == sha(target) == sha(target)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
record = {'path': target.name, 'sha256': sha(target), 'bytes': target.stat().st_size, 'package': 'com.pipocket.pipoc.lead.debug', 'abi': ['arm64-v8a'], 'versionCode': 253, 'versionName': '1.4.4', 'engineAssetVersion': 16, 'piVersion': '1.5.0', 'sourceArchive': json.loads((out / 'SOURCE-ARCHIVE.json').read_text()), 'assetsMatchCandidate': assets, 'checks': checks, 'archiveZipTest': True, 'mirrorAndDeliveryMatch': True, 'differentFromInvalid15': True, 'scope': 'Isolated debug verification package only. Final suites and device acceptance recorded separately; not a signed formal release/recovery APK.'}
(out / 'APK.json').write_text(json.dumps(record, indent=2), encoding='utf8')
print(json.dumps({k: record[k] for k in ['path', 'sha256', 'bytes', 'package', 'engineAssetVersion']}))
