from pathlib import Path
import hashlib
import json
import shutil
import tarfile
import tempfile

out=Path(__file__).resolve().parent
prior=out.parent/'BUNDLE'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=out.parent.parent/'schema-nine-fix/candidate/app/assets/engine/pi.tgz'
assert sha(source)=='b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801'
work=Path(tempfile.mkdtemp(prefix='pipocket-bundle-v2-20261106-'))
with tarfile.open(source) as tar:
    for m in tar.getmembers():
        assert (work/m.name).resolve().is_relative_to(work.resolve()) and (m.isfile() or m.isdir()),m.name
    tar.extractall(work,filter='data')
engine=work/'pi-apk'
manifest=json.loads((prior/'BUNDLE-DELIVERY.json').read_text())
for item in manifest['buildInputModules']:
    target=engine/item['path']
    afterimage=prior/'input-modules'/item['path']
    assert sha(afterimage)==item['afterSha256']
    target.write_bytes(afterimage.read_bytes())
    archived=out/'input-modules'/item['path']
    archived.parent.mkdir(parents=True,exist_ok=True)
    archived.write_bytes(afterimage.read_bytes())
for name in ['build-current-runtime-bundle.mjs','official-build-coding-agent-bundle.mjs','official-oauth-load.ts','cli-hook.mjs','actual-app-settings-helper.cjs','APP-HELPER-SOURCE.json','run-cli-probes.py','run-cli-schema.py']:
    shutil.copyfile(prior/name,out/name)
meta={'root':str(work),'engine':str(engine),'sourceEngine':str(engine),'owner':'bundle_runtime_closeout V2 self-created; no use of old rejected roots','sourceArchive':str(source),'sourceSha256':sha(source)}
(out/'TEMP.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
(out/'INPUTS.json').write_text(json.dumps({'sourceArchive':str(source),'sourceSha256':sha(source),'priorDeliverySha256':sha(prior/'BUNDLE-DELIVERY.json'),'runtimeFilesBefore':{str(p.relative_to(engine)).replace('\\','/'):sha(p) for p in sorted(engine.rglob('*')) if p.is_file()}},indent=2),encoding='utf8')
print(json.dumps(meta))
