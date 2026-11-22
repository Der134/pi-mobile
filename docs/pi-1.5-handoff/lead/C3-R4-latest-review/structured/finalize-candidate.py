from pathlib import Path
import hashlib,json,shutil

out=Path(__file__).resolve().parent
history=out/'history-before-boundary-fix'
history.mkdir()
for name in ['diagnostic-leaf-fix.patch','variant-delivery.json','variant-inputs.json','variant-boundary-green-result.json','variant-boundary-green-command.json','variant-boundary-green.stdout','variant-boundary-green.stderr','boundary-results.json','engine-log-analyze.stdout','engine-log-analyze.stderr','probe-analyze.stdout','probe-analyze.stderr']:
    shutil.copyfile(out/name,history/name)
shutil.copytree(out/'variant-files',history/'variant-files')
old=[]
for p in sorted(history.rglob('*')):
    if p.is_file():
        source=out/p.relative_to(history)
        assert p.read_bytes()==source.read_bytes()
        old.append({'path':p.relative_to(history).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(history/'SHA256.json').write_text(json.dumps(old,indent=2),encoding='utf8')
shutil.copyfile(out/'diagnostic-leaf-fix-v2.patch',out/'diagnostic-leaf-fix.patch')
for name in ['app/lib/engine_log.dart','app/lib/engine_service.dart']:
    shutil.copyfile(out/'variant-linear-files'/name,out/'variant-files'/name)
result=json.loads((out/'variant-linear-delivery.json').read_text(encoding='utf8'))
result['canonicalPatch']='diagnostic-leaf-fix.patch'
result['canonicalFiles']='variant-files'
result['supersedes']='history-before-boundary-fix'
result['functionalCases']=27
result['legacyCases']=11
result['boundedSubprocessCases']=8
result['boundedSubprocessTimeoutSeconds']=2
(out/'variant-delivery.json').write_text(json.dumps(result,indent=2),encoding='utf8')
info=json.loads((out/'variant-inputs.json').read_text(encoding='utf8'))
info['historicalFirstVariant']=info['variant']
info['variant']=str(Path(info['variant']).parent/'variant-linear-proposal')
info['canonicalFinalSource']='variant-files'
(out/'variant-inputs.json').write_text(json.dumps(info,indent=2),encoding='utf8')
for record in result['files']:
    assert hashlib.sha256((out/'variant-files'/record['path']).read_bytes()).hexdigest()==record['afterSha256']
assert hashlib.sha256((out/'diagnostic-leaf-fix.patch').read_bytes()).hexdigest()==result['patchSha256']
print(json.dumps({'patchSha256':result['patchSha256'],'finalEngineLog':result['files'][0]['afterSha256'],'finalEngineService':result['files'][1]['afterSha256'],'historyByteExact':True}))
