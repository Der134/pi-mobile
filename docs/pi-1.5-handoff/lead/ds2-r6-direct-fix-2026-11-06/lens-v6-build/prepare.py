import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile

out=Path(__file__).parent
lead=out.parent
root=Path((lead/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'app'
target=root/'lens-v6-build-b/app'
baseline=json.loads((lead/'lifecycle/SOURCE-HASHES.json').read_text(encoding='utf-8'))
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
assert all(sha(source/name)==digest for name,digest in baseline.items())
target.mkdir(parents=True)
for name in ('lib','assets'):
    shutil.copytree(source/name,target/name)
def skip(directory,names):
    return {n for n in names if n in {'.gradle','build','key.properties','local.properties','codex-lifecycle-debug.keystore'}}
shutil.copytree(source/'android',target/'android',ignore=skip)
for name in ('pubspec.yaml','pubspec.lock','analysis_options.yaml','.metadata'):
    shutil.copyfile(source/name,target/name)
for rel,digest in baseline.items():
    p=source/rel; q=target/rel
    assert sha(q)==digest and not os.path.samestat(p.stat(),q.stat()),rel
candidate=lead/'matrix/candidate-managed-version-v6'
expected={'lens-assets.tgz':'982189f307474cb06631ad91f6b239f01d26d3de0b581b93b16c33fac6ffdd5a',
          'lens-assets-manifest.json':'906f6c9e3032f53001b40722a9cabc977d64c69fc5ca270b7120eb5c179b54e2'}
old_assets={}
for name,value in expected.items():
    assert sha(candidate/name)==value
    destination=target/'assets/engine'/name
    old_assets[name]=sha(destination)
    shutil.copyfile(candidate/name,destination)
    assert sha(destination)==value
manifest=json.loads((target/'assets/engine/lens-assets-manifest.json').read_text(encoding='utf-8'))
assert manifest['archiveSha256']==expected['lens-assets.tgz'] and manifest['version']==5
with tarfile.open(target/'assets/engine/lens-assets.tgz','r:gz') as tf:
    name='package/npm/node_modules/pi-lens/dist/index.js'
    assert hashlib.sha256(tf.extractfile(name).read()).hexdigest()=='c0978a19bba10d279895bc1d3915c8a503a4505bc6fec0225874c45d22a93a9a'
gradle=target/'android/app/build.gradle.kts'
b=gradle.read_bytes()
assert b.count(b'.codexlifecycle.debug')==1 and b.count(b'codex-lifecycle-debug.keystore')==1
b2=b.replace(b'.codexlifecycle.debug',b'.codexlensv6.debug').replace(b'codex-lifecycle-debug.keystore',b'codex-lensv6-debug.keystore')
gradle.write_bytes(b2)
android=target/'android'
(android/'local.properties').write_text('sdk.dir=D:/Android/sdk\nflutter.sdk=F:/flutter-sdk\n',encoding='utf-8')
(android/'key.properties').write_text('keyAlias=unused\nkeyPassword=unused\nstoreFile=unused\nstorePassword=unused\n',encoding='utf-8')
key=android/'codex-lensv6-debug.keystore'
cmd=['C:/Program Files/Java/jdk-22/bin/keytool.exe','-genkeypair','-keystore',str(key),'-storepass','android','-alias','androiddebugkey','-keypass','android','-dname','CN=Android Debug,O=Android,C=US','-keyalg','RSA','-keysize','2048','-validity','10000']
p=subprocess.run(cmd,capture_output=True)
(out/'keytool.stdout.log').write_bytes(p.stdout); (out/'keytool.stderr.log').write_bytes(p.stderr)
assert p.returncode==0
info={'source':str(source),'target':str(target),'source_hashes_manifest':str(lead/'lifecycle/SOURCE-HASHES.json'),'source_hash_count':len(baseline),'copies_not_hardlinks':True,'v6_assets':expected,'replaced_assets_before':old_assets,'lens_index_sha256':'c0978a19bba10d279895bc1d3915c8a503a4505bc6fec0225874c45d22a93a9a','lens_manifest_version':5,'gradle_before':hashlib.sha256(b).hexdigest(),'gradle_after':hashlib.sha256(b2).hexdigest(),'package':'com.pipocket.pipoc.codexlensv6.debug','debug_key_generated':True,'keytool_exit':p.returncode}
(out/'PREPARE.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
print(json.dumps(info,indent=2))
