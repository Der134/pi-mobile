from pathlib import Path
import argparse,datetime,hashlib,json,zipfile

out=Path(__file__).resolve().parent
project=out.parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--freeze',action='store_true')
args=parser.parse_args()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def row(path,base):return {'path':path.relative_to(base).as_posix(),'bytes':path.stat().st_size,'sha256':sha(path)}
primary=[
'AGENTS.md','PROJECT.md','MEMORY.md',
'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip',
'docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json',
'docs/pi-1.5-handoff/C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk',
'docs/pi-1.5-handoff/W0-F/W0-F.md',
'docs/pi-1.5-handoff/W1/W1-EXTENSIONS.md',
'docs/pi-1.5-handoff/W2/W2-DOCS.md',
'docs/pi-1.5-handoff/W2/inputs/pi-1.5-dispatch-v3-2026-11-04.md',
'docs/pi-1.5-handoff/W3/W3-ENGINE.md',
'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz',
'docs/pi-1.5-handoff/lead/schema-nine-fix/REPORT.md',
'docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz',
'docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/engine_manifest.json',
'docs/pi-1.5-handoff/lead/schema-nine-fix/COVERAGE-ROWS-candidate14.json',
'docs/pi-1.5-handoff/C2-R5/REPORT.md',
'docs/pi-1.5-handoff/C2-R5/lens-assets-candidate.tgz',
'docs/pi-1.5-handoff/C2-R4/resume-20261105/artifacts/libast_grep-apk.so',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-integrate/work-root.json',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-integrate/asset-build.json',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-integrate/resolver-result.json',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-integrate/startup-test.log',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-integrate/asset-test-windows.log',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-matrix/README.md',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-matrix/SHA256.json',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-matrix/fixture/matrix-faux.ts',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-matrix/GRAMMAR-PROVENANCE.json',
'docs/pi-1.5-handoff/lead/direct-fixes/C2-matrix/GRAMMAR-MAP.json',
'docs/pi-1.5-handoff/lead/direct-fixes/C4-review/config-settings-common-lock.patch',
'docs/pi-1.5-handoff/lead/direct-fixes/C4-review/race-result.json',
'docs/pi-1.5-handoff/lead/direct-fixes/C4-review/patch-check.json',
'docs/pi-1.5-handoff/C4-R1/main-task/powerline-rpc.patch',
'docs/pi-1.5-handoff/C4-R1/REPORT.md',
'docs/pi-1.5-handoff/C4-R2/consumer-fix/provider-form-lifecycle.patch',
'docs/pi-1.5-handoff/C4-R2/model-fix/model-picker-lifecycle.patch',
'docs/pi-1.5-handoff/C4-R2/hint-fix/local-command-product.patch',
'docs/pi-1.5-handoff/C4-R2/hint-fix/aggregate-product.patch',
'docs/pi-1.5-handoff/C4-R2/hint-fix/aggregate-tests.patch',
'docs/pi-1.5-handoff/C4-R2/hint-fix/REPORT.md',
'docs/pi-1.5-handoff/lead/C3-R4-latest-review/README.md',
'docs/pi-1.5-handoff/lead/C3-R4-latest-review/structured/diagnostic-leaf-fix.patch',
'docs/pi-1.5-handoff/lead/C3-R4-latest-review/final-fix-checks/RESULT.json',
'docs/pi-1.5-handoff/lead/direct-fixes/unified/HANDOFF.md',
'docs/pi-1.5-handoff/lead/direct-fixes/unified/HANDOFF-SHA256.json',
'docs/pi-1.5-handoff/lead/direct-fixes/phone/CLEANUP.json',
'docs/pi-1.5-handoff/lead/direct-fixes/phone/HELPER-CLEANUP.json',
'docs/pi-1.5-handoff/lead/direct-fixes/phone/SERVER-CLEANUP.json',
'docs/pi-1.5-handoff/C1-R5/continuation-20261105/REMAINING-13.md',
]
missing=[p for p in primary if not (project/p).is_file()]
if missing:raise RuntimeError('Missing fixed inputs: '+json.dumps(missing))
source=project/primary[3]
assert sha(source)=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(out/'C2-INCOMPLETE-OVERLAY.zip') as z:
    assert z.testzip() is None
    meta=json.loads((out/'C2-INCOMPLETE-OVERLAY.json').read_text(encoding='utf8'))
    assert sha(out/'C2-INCOMPLETE-OVERLAY.zip')==meta['archiveSha256']
    for r in meta['files']:
        assert hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256']
common=(out/'COMMON.md').read_text(encoding='utf8').strip()
prompt_names=['DS1-settings.md','DS2-lens.md','DS3-stream-lifecycle.md','DS4-extensions-consumers.md','DS5-integration-build.md','DS6-device-evidence.md','DS7-document-probes.md','DS8-document-product.md']
checks=[]
for name in prompt_names:
    text=(out/name).read_text(encoding='utf8')
    assert text.rstrip().endswith(common),name+' lacks full common rules'
    steps=text.count('- [ ] ')
    assert steps>=10,(name,steps)
    assert 'REPLACE_ME' not in text and '<TODO>' not in text
    checks.append({'file':name,'completeCommonRules':True,'steps':steps})
data={'classification':'FACT','scope':'Read-only dispatch documentation checks; not product/runtime acceptance','inputCount':len(primary),'inputsAllExist':True,'overlayMembers':len(meta['files']),'overlayAllHashesMatch':True,'workerPrompts':checks,'deviceOwner':'DS6 only','integrationOwner':'DS5 only','phase2Gate':'DS5 phase1 acceptance plus DS7 selection acceptance','noProductChecksClaimed':True}
if args.freeze:
    inputs={'projectRoot':str(project),'frozenAt':datetime.datetime.now().astimezone().isoformat(),'scope':'Primary fixed inputs only; every worker also verifies its task-local original evidence; path hashes do not imply acceptance','files':[row(project/p,project) for p in sorted(primary)]}
    (out/'INPUTS.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2),encoding='utf8')
    (out/'DISPATCH-CHECKS.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    files=[p for p in out.iterdir() if p.is_file() and p.name!='SHA256.json']
    manifest={'algorithm':'SHA256','scope':'This directory only; excludes this manifest','files':[row(p,out) for p in sorted(files)]}
    (out/'SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
else:
    inputs=json.loads((out/'INPUTS.json').read_text(encoding='utf8'))
    for r in inputs['files']:
        p=project/r['path']
        assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],r['path']+' input drift'
manifest=json.loads((out/'SHA256.json').read_text(encoding='utf8'))
for repetition in range(2):
    for r in manifest['files']:
        p=out/r['path']
        assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],r['path']
print(json.dumps({'dispatch':'PASS','productRuntime':'NOT_RUN','primaryInputs':len(primary),'promptCount':len(checks),'deliveryFiles':len(manifest['files']),'doubleReadHashCheck':True,'manifestSha256':sha(out/'SHA256.json')},ensure_ascii=False))

