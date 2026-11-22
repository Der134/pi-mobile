import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

out=Path(__file__).parent
lead=out.parent
prep=json.loads((out/'PREPARE.json').read_text(encoding='utf-8'))
source=Path(prep['source']); target=Path(prep['target'])
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
changed={'assets/engine/lens-assets.tgz','assets/engine/lens-assets-manifest.json','android/app/build.gradle.kts'}
skip={'key.properties','local.properties','codex-lifecycle-debug.keystore','codex-lensv6-debug.keystore'}
copies={}
for folder in ('lib','assets','android'):
    for p in (source/folder).rglob('*'):
        if not p.is_file() or p.name in skip or '.gradle' in p.parts or 'build' in p.parts:continue
        rel=p.relative_to(source).as_posix()
        q=target/rel
        if rel in changed:continue
        assert q.is_file() and sha(p)==sha(q) and not os.path.samestat(p.stat(),q.stat()),rel
        copies[rel]=sha(q)
for name in ('pubspec.yaml','pubspec.lock','analysis_options.yaml','.metadata'):
    assert sha(source/name)==sha(target/name) and not os.path.samestat((source/name).stat(),(target/name).stat())
    copies[name]=sha(target/name)
assert b'GradleWrapperMain --offline' in (target/'android/gradlew.bat').read_bytes()
manifest=json.loads((target/'assets/engine/lens-assets-manifest.json').read_text(encoding='utf-8'))
seen={}
with tarfile.open(target/'assets/engine/lens-assets.tgz','r:gz') as tar:
    for item in tar:
        if item.isfile():
            assert item.name.startswith('package/')
            rel=item.name[len('package/'):]
            assert rel not in seen
            seen[rel]=hashlib.sha256(tar.extractfile(item).read()).hexdigest()
assert seen==manifest['files'] and len(seen)==1691
(out/'COPIES.json').write_text(json.dumps({'count':len(copies),'files':copies,'not_hardlinked':True,'v6_archive_members_matched':len(seen)},indent=2),encoding='utf-8')
env=os.environ.copy()
local=target.parent/'localappdata'; local.mkdir(exist_ok=True)
env.update({'JAVA_HOME':'C:/Program Files/Java/jdk-22','ANDROID_HOME':'D:/Android/sdk','ANDROID_SDK_ROOT':'D:/Android/sdk','GRADLE_USER_HOME':'F:/Gradle','LOCALAPPDATA':str(local),'PUB_CACHE':'C:/Users/12648/AppData/Local/Pub/Cache'})
commands={'pub':['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','pub','get','--offline'],
          'analyze':['F:/flutter-sdk/bin/dart.bat','analyze','lib'],
          'build':['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','build','apk','--debug','--target-platform','android-arm64','--no-pub']}
results={}
for name,cmd in commands.items():
    p=subprocess.run(cmd,cwd=target,env=env,capture_output=True)
    (out/f'{name}.stdout.log').write_bytes(p.stdout)
    (out/f'{name}.stderr.log').write_bytes(p.stderr)
    results[name]={'argv':cmd,'exit':p.returncode}
    if name=='build':results[name]['built_message']=b'Built build' in p.stdout or b'Built build' in p.stderr
    if p.returncode or (name=='build' and not results[name]['built_message']):break
    if name=='pub':assert sha(target/'pubspec.lock')==sha(source/'pubspec.lock')
for rel,digest in copies.items():assert sha(target/rel)==digest,rel
for name,value in prep['v6_assets'].items():assert sha(target/'assets/engine'/name)==value
results['source_hashes_unchanged']=True
(out/'BUILD.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
sys.exit(0 if 'build' in results and results['build']['exit']==0 and results['build']['built_message'] else 1)
