from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, subprocess, zipfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name, data):
    (OUT/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

initial = json.loads((OUT/'INPUTS-SHA256.json').read_text(encoding='utf-8'))
drift = []
for row in initial['inputs']:
    current = sha(ROOT/row['path'])
    if current != row['sha256']:
        drift.append({'path': row['path'], 'beforeSha256': row['sha256'], 'afterSha256': current})
save('INPUT-DRIFT.json', {'classification':'FACT','changedInputs':drift,'writerAttribution':'not established by file hashes'})
c1_input_rows = [r for r in initial['inputs'] if '/C1-R4/' in r['path'] or '/C1-R5/' in r['path']]
assert all(sha(ROOT/r['path']) == r['sha256'] for r in c1_input_rows)
assert sha(OUT/'schema-audit/sources/official/packages/coding-agent/schemas/models.schema.json') == 'c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75'
assert sha(OUT/'schema-audit/sources/official/packages/coding-agent/docs/models-configuration.md') == '1eb60b0f1faad6f9fffd62ea257b545dbc983dbe4c5decc4803b1a241d604155'
fields = json.loads((OUT/'FIELD-44.json').read_text(encoding='utf-8'))
two = json.loads((OUT/'TWO-ROWS.json').read_text(encoding='utf-8'))
assert len(fields['rows']) == 44 and fields['summary']['languageServiceInstancePaths'] == 71
assert [r['id'] for r in two] == ['coding-agent-098','coding-agent-115']
assert not any(r['c1StatusChanged'] for r in two)
checks = json.loads((OUT/'checks/RESULT.json').read_text(encoding='utf-8'))
assert checks['allCommandsSucceeded']
assert '63/63' in (OUT/'checks/logic.stdout.txt').read_text(encoding='utf-8')
assert '+23: All tests passed!' in (OUT/'checks/runtime-config-provider-ui.stdout.txt').read_text(encoding='utf-8')
main = json.loads((OUT/'main-task/final-checks.json').read_text(encoding='utf-8'))
assert main['count'] == 6 and main['allLatestExitZero']
package = json.loads((OUT/'main-task/package-binding.json').read_text(encoding='utf-8'))
assert sha(OUT/'main-task/pi-powerline-footer-0.22.0-C4-rpc.zip') == package['sha256']
assert sha(OUT/'main-task/powerline-index.ts') == package['indexSha256']
zip_checks = []
for path in sorted(OUT.rglob('*.zip')):
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None, str(path)
        zip_checks.append({'path':path.relative_to(OUT).as_posix(),'members':len(archive.namelist()),'sha256':sha(path),'integrity':True})
heads = {name:subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()
         for name,path in [('root',ROOT),('pipocket',ROOT/'pipocket')]}
shared = subprocess.check_output(['git','-C',str(ROOT/'pipocket'),'status','--short','-uno'])
assert shared == (OUT/'pipocket-tracked-status.txt').read_bytes()
cleanup = json.loads((OUT/'main-task/cleanup.json').read_text(encoding='utf-8'))
assert not cleanup['deletionExecuted'] and not cleanup['retriedWithAnotherTool']
save('PRODUCT-CHANGES.json', {'classification':'FACT','sharedAppTrackedStateUnchanged':True,
     'packageChanges':[{'path':'pi-powerline-footer/index.ts','baselineSha256':package['baselineIndexSha256'],'finalSha256':package['indexSha256']}],
     'fixedSchemasOrGeneratedDocsChanged':False,'newLibraries':[],'c1TablesChanged':False,'gitCommitCreated':False})
save('FINAL-CHECKS.json', {'classification':'FACT','capturedUtc':datetime.now(timezone.utc).isoformat(),'heads':heads,
     'c1SpecifiedInputsByteUnchanged':True,'rows':2,'fieldPaths':44,'languageServiceInstances':71,
     'analyzeExit':0,'logicFilesPassed':63,'runtimeTestsPassed':23,'mainHostChecksPassed':6,'zipChecks':zip_checks,
     'sharedAppTrackedStateUnchanged':True,'mainTempCleanup':'rejected by automatic approval review; retained; no alternate-tool retry',
     'device':'official tablet read-only form screenshots; candidate install refused; no device config writes; restored and released',
     'remaining':['candidate mobile page/writeback','GUI editor pixels if required by support scope','cross-process settings coordination','rejected own-main TEMP cleanup']})
rows = [{'path':path.relative_to(OUT).as_posix(),'bytes':path.stat().st_size,'sha256':sha(path)}
        for path in sorted(OUT.rglob('*')) if path.is_file() and path != OUT/'SHA256.json']
assert all(sha(OUT/row['path']) == row['sha256'] for row in rows)
save('SHA256.json', {'scope':'all C4-R1 files except this manifest itself','files':rows})
assert all(sha(OUT/row['path']) == row['sha256'] for row in rows)
print(json.dumps({'files':len(rows),'manifestSha256':sha(OUT/'SHA256.json'),'zipArchives':len(zip_checks),
                  'c1TablesByteUnchanged':True,'sharedAppTrackedStateUnchanged':True,'remainingTempCleanup':'policy rejected; no retry'}))
