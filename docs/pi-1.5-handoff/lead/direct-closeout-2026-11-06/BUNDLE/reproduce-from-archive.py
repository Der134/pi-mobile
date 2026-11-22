from pathlib import Path
import hashlib
import json
import subprocess
import tarfile
import tempfile

out=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=out.parent.parent/'schema-nine-fix/candidate/app/assets/engine/pi.tgz'
assert sha(source)=='b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801'
work=Path(tempfile.mkdtemp(prefix='pipocket-bundle-reproduce-20261106-'))
with tarfile.open(source) as tar:
    for m in tar.getmembers():
        target=(work/m.name).resolve()
        assert target.is_relative_to(work.resolve()) and (m.isfile() or m.isdir()),m.name
    tar.extractall(work,filter='data')
engine=work/'pi-apk'
inputs=json.loads((out/'BUILD.json').read_text())
for item in inputs['overlayModules']:
    source_module=out/'input-modules'/item['path']
    assert sha(source_module)==item['afterSha256']
    (engine/item['path']).write_bytes(source_module.read_bytes())
expected=inputs['effectiveInputs']
assert all(sha(engine/p)==h for p,h in expected.items())
cmd=['D:/Programs/nodejs/node.exe',str(out/'build-current-runtime-bundle.mjs'),str(engine),'F:/Pi/node_modules/esbuild']
p=subprocess.run(cmd,capture_output=True,timeout=120)
(out/'archive-reproduce.stdout').write_bytes(p.stdout)
(out/'archive-reproduce.stderr').write_bytes(p.stderr)
actual={str(f.relative_to(engine)).replace('\\','/'):sha(f) for f in sorted((engine/'dist/bundle').rglob('*')) if f.is_file()}
report={'root':str(work),'engine':str(engine),'sourceArchive':str(source),'sourceSha256':sha(source),'command':cmd,'exit':p.returncode,'allArchivedInputsMatch':True,'all82OutputsByteIdentical':actual==json.loads((out/'BUNDLE-DELIVERY.json').read_text())['afterBundleFiles'],'scope':'Reconstructed only from durable schema14 archive, archived four module afterimages, archived official/adapted scripts and existing esbuild; original root TEMP unused'}
(out/'ARCHIVE-REPRODUCE.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report))
assert p.returncode==0 and report['all82OutputsByteIdentical']
