from pathlib import Path
import hashlib
import json
import tarfile
import tempfile

out=Path(__file__).resolve().parent
previous=json.loads((out/'TEMP.json').read_text())
source=Path(previous['sourceArchive'])
assert hashlib.sha256(source.read_bytes()).hexdigest()==previous['sourceSha256']
work=Path(tempfile.mkdtemp(prefix='pipocket-bundle-v2-recovery-20261106-'))
with tarfile.open(source) as tar:
    for m in tar.getmembers():
        assert (work/m.name).resolve().is_relative_to(work.resolve()) and (m.isfile() or m.isdir()),m.name
    tar.extractall(work,filter='data')
engine=work/'pi-apk'
for p in sorted((out/'input-modules').rglob('*')):
    if p.is_file():
        (engine/p.relative_to(out/'input-modules')).write_bytes(p.read_bytes())
before=json.loads((out/'INPUTS.json').read_text())['runtimeFilesBefore']
actual={str(p.relative_to(engine)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(engine.rglob('*')) if p.is_file()}
expected=dict(before);expected['dist/core/package-manager.js']=json.loads((out/'ROUTE-PATCH.json').read_text())['afterSha256']
assert actual==expected
(out/'ABANDONED-TEMP.json').write_text(json.dumps({'previous':previous,'observation':'After successful preparation and policy check, runtime tree disappeared during first esbuild attempt, leaving only dist/bundle. No cleanup action issued by this agent for V2. Root-cause UNKNOWN pending process attribution. Original root retained for inspection; no delete attempted.'},indent=2),encoding='utf8')
meta={**previous,'root':str(work),'engine':str(engine),'sourceEngine':str(engine),'owner':'bundle_runtime_closeout V2 recovery self-created only'}
(out/'TEMP.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
(out/'RECOVERY.json').write_text(json.dumps({'meta':meta,'all6421InputFilesMatch':actual==expected,'inputFiles':len(actual)},indent=2),encoding='utf8')
print(json.dumps(meta))
