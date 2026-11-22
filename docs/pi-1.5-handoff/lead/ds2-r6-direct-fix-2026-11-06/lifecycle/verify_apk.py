import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
app = root / 'app'
apk = app / 'build/app/outputs/flutter-apk/app-debug.apk'
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''): h.update(data)
    return h.hexdigest()
assert json.loads((out / 'BUILD.json').read_text(encoding='utf-8'))['built_message']
assert apk.exists()
asset_paths = ['engine_manifest.json', 'pi.tgz', 'npm.tgz', 'lens-assets.tgz', 'lens-assets-manifest.json']
checks = {}
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    for name in asset_paths:
        source = app / 'assets/engine' / name
        contained = 'assets/flutter_assets/assets/engine/' + name
        actual = hashlib.sha256(z.read(contained)).hexdigest()
        assert actual == sha(source)
        checks[name] = actual
    for name in ['libast_grep.so', 'libnode.so']:
        source = app / 'android/app/src/main/jniLibs/arm64-v8a' / name
        actual = hashlib.sha256(z.read('lib/arm64-v8a/' + name)).hexdigest()
        assert actual == sha(source)
        checks[name] = actual
tools = Path('D:/Android/sdk/build-tools/36.0.0')
commands = {
    'apksigner': [str(tools/'apksigner.bat'), 'verify', '--verbose', '--print-certs', str(apk)],
    'aapt': [str(tools/'aapt.exe'), 'dump', 'badging', str(apk)],
}
results = {}
for name, cmd in commands.items():
    result = subprocess.run(cmd, capture_output=True)
    (out / (name + '.stdout.log')).write_bytes(result.stdout)
    (out / (name + '.stderr.log')).write_bytes(result.stderr)
    assert result.returncode == 0, name
    results[name] = {'argv': cmd, 'exit': result.returncode}
    if name == 'aapt': assert b"package: name='com.pipocket.pipoc.codexlifecycle.debug'" in result.stdout
dest = out / 'pipocket-ds2r6-lifecycle-integration-debug.apk'
shutil.copyfile(apk, dest)
assert sha(dest) == sha(apk) == sha(dest)
report = {'source_apk': str(apk), 'delivery_apk': str(dest), 'sha256': sha(dest), 'bytes': dest.stat().st_size, 'zip_test': 'ok', 'source_apk_delivery_equal': True, 'assets_and_native': checks, 'commands': results, 'package': 'com.pipocket.pipoc.codexlifecycle.debug'}
(out / 'APK-VERIFY.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
