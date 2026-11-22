from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

out=Path(__file__).resolve().parent
engine=Path(json.loads((out/'TEMP.json').read_text())['engine'])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert engine.parent.name.startswith(('pipocket-bundle-v2-20261106-', 'pipocket-bundle-v2-recovery-20261106-'))
assert engine.name == 'pi-apk' and engine.resolve().is_relative_to(Path(__import__('tempfile').gettempdir()).resolve())
cmd=['D:/Programs/nodejs/node.exe',str(out/'build-current-runtime-bundle.mjs'),str(engine),'F:/Pi/node_modules/esbuild']
p=subprocess.run(cmd,capture_output=True,timeout=120)
(out/'build.stdout').write_bytes(p.stdout);(out/'build.stderr').write_bytes(p.stderr)
assert p.returncode==0,p.stderr
metafiles=json.loads((out/'BUILD-METAFILES.json').read_text())
inputs={name for m in metafiles for name in m['inputs']}
modules={str(p.relative_to(out/'input-modules')).replace('\\','/'):sha(p) for p in sorted((out/'input-modules').rglob('*')) if p.is_file()}
assert all(p in inputs and sha(engine/p)==h for p,h in modules.items())
manifest={'command':cmd,'exit':p.returncode,'esbuildVersion':json.loads(Path('F:/Pi/node_modules/esbuild/package.json').read_text())['version'],'buildScriptSha256':sha(out/'build-current-runtime-bundle.mjs'),'metafileSha256':sha(out/'BUILD-METAFILES.json'),'effectiveInputs':{n:sha(engine/n) for n in sorted(inputs) if (engine/n).is_file()},'schemaInputs':sorted(n for n in inputs if '/pi-schema/' in n),'overlayModules':modules}
(out/'BUILD.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
files={str(p.relative_to(engine)).replace('\\','/'):sha(p) for p in sorted((engine/'dist/bundle').rglob('*')) if p.is_file()}
assert len(files)==82
archive=out/'bundle-runtime-v2.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for relative in files:
        entry=zipfile.ZipInfo(relative,(2026,11,6,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED
        entry.external_attr=(0o100755 if relative.endswith(('/cli.js','/rpc-entry.js')) else 0o100644)<<16
        z.writestr(entry,(engine/relative).read_bytes())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert {m.filename:hashlib.sha256(z.read(m)).hexdigest() for m in z.infolist()}==files
before={p:h for p,h in json.loads((out/'INPUTS.json').read_text())['runtimeFilesBefore'].items() if p.startswith('dist/bundle/')}
delivery={'archive':{'path':archive.name,'sha256':sha(archive),'bytes':archive.stat().st_size},'beforeBundleFiles':before,'afterBundleFiles':files,'overlayModules':modules,'instructions':'Final asset16 tar must replace all old dist/bundle members with this exact 82-member set; do not mix old chunks','scope':'Only package-manager route changed relative to V1 input modules; V1 three lock fixes and exact schema14 runtime preserved'}
(out/'BUNDLE-DELIVERY.json').write_text(json.dumps(delivery,indent=2),encoding='utf8')
print(json.dumps({'archive':delivery['archive'],'files':len(files),'inputs':len(inputs),'schemaInputs':len(manifest['schemaInputs'])}))
