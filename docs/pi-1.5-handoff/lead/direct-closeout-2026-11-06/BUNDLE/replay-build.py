from pathlib import Path
import hashlib
import json
import subprocess

out=Path(__file__).resolve().parent
engine=Path(json.loads((out/'TEMP.json').read_text())['engine'])
manifest=json.loads((out/'BUNDLE-DELIVERY.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cmd=json.loads((out/'BUILD.json').read_text())['command']
p=subprocess.run(cmd,capture_output=True,timeout=120)
(out/'rebuild-replay.stdout').write_bytes(p.stdout)
(out/'rebuild-replay.stderr').write_bytes(p.stderr)
actual={str(f.relative_to(engine)).replace('\\','/'):sha(f) for f in sorted((engine/'dist/bundle').rglob('*')) if f.is_file()}
report={'command':cmd,'exit':p.returncode,'all82FilesByteIdentical':actual==manifest['afterBundleFiles'],'metafileSha256':sha(out/'BUILD-METAFILES.json'),'originalMetafileSha256':json.loads((out/'BUILD.json').read_text())['metafileSha256']}
(out/'REBUILD-REPLAY.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report))
assert p.returncode==0 and report['all82FilesByteIdentical'] and report['metafileSha256']==report['originalMetafileSha256']
