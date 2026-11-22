import hashlib
import json
import os
from pathlib import Path
import subprocess

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
app = root / 'app'
assets = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/patches/assets')
expected = {
    'lens-assets.tgz': '6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7',
    'lens-assets-manifest.json': '7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d',
}
def sha(data): return hashlib.sha256(data).hexdigest()
for name, digest in expected.items():
    data = (assets / ('app__assets__engine__' + name)).read_bytes()
    assert sha(data) == digest
    (app / 'assets/engine' / name).write_bytes(data)
    assert sha((app / 'assets/engine' / name).read_bytes()) == digest

android = app / 'android'
(android / 'local.properties').write_text('sdk.dir=D:/Android/sdk\nflutter.sdk=F:/flutter-sdk\n', encoding='utf-8')
(android / 'key.properties').write_text('keyAlias=unused\nkeyPassword=unused\nstoreFile=unused\nstorePassword=unused\n', encoding='utf-8')
key = android / 'codex-lifecycle-debug.keystore'
cmd = ['C:/Program Files/Java/jdk-22/bin/keytool.exe', '-genkeypair', '-keystore', str(key), '-storepass', 'android', '-alias', 'androiddebugkey', '-keypass', 'android', '-dname', 'CN=Android Debug,O=Android,C=US', '-keyalg', 'RSA', '-keysize', '2048', '-validity', '10000']
res = subprocess.run(cmd, capture_output=True)
(out / 'keytool.stdout.log').write_bytes(res.stdout)
(out / 'keytool.stderr.log').write_bytes(res.stderr)
assert res.returncode == 0 and key.exists()
gradle = android / 'app/build.gradle.kts'
before = gradle.read_bytes()
assert before.count(b'applicationIdSuffix = ".debug"') == 1
assert before.count(b'    signingConfigs {') == 1
after = before.replace(b'applicationIdSuffix = ".debug"', b'applicationIdSuffix = ".codexlifecycle.debug"')
after = after.replace(b'    signingConfigs {', b'''    signingConfigs {
        getByName("debug") {
            storeFile = rootProject.file("codex-lifecycle-debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }''')
gradle.write_bytes(after)
report = {'assets': expected, 'gradle_before': sha(before), 'gradle_after': sha(after), 'package': 'com.pipocket.pipoc.codexlifecycle.debug', 'debug_keystore_sha256': sha(key.read_bytes()), 'keytool_exit': res.returncode, 'sdk': 'D:/Android/sdk'}
(out / 'BUILD-PREP.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
