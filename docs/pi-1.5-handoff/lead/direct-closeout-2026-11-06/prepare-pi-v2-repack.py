from pathlib import Path
import hashlib
import json
import subprocess

out = Path(__file__).resolve().parent
work = Path(json.loads((out / 'TEMP.json').read_text())['root'])
module = work / 'engine/pi-apk/dist/core/package-manager.js'
spec = json.loads((out / 'BUNDLE-V2/ROUTE-PATCH.json').read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(module) == spec['beforeSha256']
patch = out / 'BUNDLE-V2/package-manager-bundled-packages-v2.patch'
assert sha(patch) == spec['patchSha256']
for check in [True, False]:
    argv = ['git', '-c', 'core.autocrlf=false', 'apply', *(['--check'] if check else []), str(patch)]
    result = subprocess.run(argv, cwd=work / 'engine', capture_output=True)
    assert result.returncode == 0, result.stderr
assert sha(module) == spec['afterSha256']

source = (out / 'repack-pi.py').read_text()
for old, new in [
    ('BUNDLE/bundle-runtime.zip', 'BUNDLE-V2/bundle-runtime-v2.zip'),
    ('4ed0c6e8a767530557bf95d282849bff146ac2d628827c1872138ba019aa1832', '01df756020d5954e67077f0005b0a918f56db36f689ca28cada00735041491c2'),
    ('BUNDLE/BUNDLE-DELIVERY.json', 'BUNDLE-V2/BUNDLE-DELIVERY.json'),
    ("'assetVersion': 15", "'assetVersion': 16"),
    ('"assetVersion": 15', '"assetVersion": 16'),
    ('managed Android pi-lens 4.4.8 package route', 'managed Android selected-package route with independent lens priority and protected user choices'),
    ('BUNDLE/BUILD.json and BUILD-METAFILES.json', 'BUNDLE-V2/BUILD.json and BUILD-METAFILES.json'),
    ('BUNDLE/CLI-green.json and SCHEMA-MAIN-CLI.json', 'BUNDLE-V2/CLI-green.json and SCHEMA-MAIN-CLI.json'),
    ('PI-FINAL-MEMBERS.json', 'PI-V2-FINAL-MEMBERS.json'),
    ('LOCAL-PI-PROVENANCE.json', 'LOCAL-PI-V2-PROVENANCE.json'),
    ('PI-REPACK.json', 'PI-V2-REPACK.json'),
]:
    assert old in source, old
    source = source.replace(old, new)
(out / 'repack-pi-v2.py').write_text(source, encoding='utf8')
print(json.dumps({'packageManagerSha256': sha(module), 'repackScriptSha256': sha(out / 'repack-pi-v2.py')}))
