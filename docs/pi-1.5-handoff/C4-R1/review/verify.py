"""Small read-only cross-artifact review; no suites or device actions."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import zipfile

OUT=Path(__file__).resolve().parent
C4=OUT.parent
BASE=C4.parent
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
root=read(C4/'FIELD-44.json')
static=read(C4/'schema-audit/FIELD-44.json')
editor=read(C4/'editor-audit/RESULT.json')
execution=read(C4/'editor-audit/EXECUTION.json')
guidance=read(BASE/'C1-R4/evidence/source-audit/model-field-guidance.json')
schema_path=BASE/'C1-R5/consumers/sources/official/models.schema.json'
schema=read(schema_path)
reference_path=C4/'schema-audit/sources/official/packages/coding-agent/docs/models-configuration.md'
reference_lines=reference_path.read_text(encoding='utf8').splitlines()
full_fields=read(C4/'schema-audit/FULL-FIELD-COVERAGE.json')
def at(pointer):
    n=schema
    for p in pointer.lstrip('/').split('/'):
        p=p.replace('~1','/').replace('~0','~')
        n=n[int(p)] if isinstance(n,list) else n[p]
    return n
wire=[json.loads(line) for line in (C4/'editor-audit/raw-protocol.jsonl').read_text(encoding='utf8').splitlines()]
requests=[r['message'] for r in wire if r['direction']=='client-to-server' and 'method' in r['message'] and 'id' in r['message']]
responses={r['message']['id']:r['message'] for r in wire if r['direction']=='server-to-client' and 'id' in r['message'] and 'method' not in r['message']}
checks={
    'original44PointersExact':[r['pointer'] for r in root['rows']]==[r['pointer'] for r in guidance['missing']],
    'staticIndicesAndPointersExact':[(r['index'],r['pointer']) for r in root['rows']]==[(r['index'],r['pointer']) for r in static['rows']],
    'nodesEqualFixedSchema':all(r['node']==at(r['pointer']) for r in root['rows']),
    'allRefTargetsEqualFixedSchema':all(ref['node']==at(ref['ref'][1:]) for r in root['rows'] for ref in r['refChain']),
    'generatedDocumentRowsExact':all(item['raw']==reference_lines[item['line']-1] for r in root['rows'] for k in ['exactRows','parentRows'] for item in r['generatedReference'][k]),
    'all81TopDeclarationsHaveActualDocRows':len(full_fields['rows'])==81 and not full_fields['withoutGeneratedRow'] and all(r['documentRows'] and all(item['raw']==reference_lines[item['line']-1] for item in r['documentRows']) for r in full_fields['rows']),
    'expandedPathsEqualMeasured71':all(s['instancePathsFollowingRefs']==[o['instancePath'] for o in e['observations']] for s,e in zip(static['rows'],editor['rows'])),
    'mergedObservationsExact':all(r['externalSchemaAwareEditor']['observations']==e['observations'] for r,e in zip(root['rows'],editor['rows'])),
    'schemaShaBinding':sha(schema_path)==execution['schemaSha256']==static['summary']['schemaSha256']==root['summary']['schemaSha256'],
    'finalLanguageServiceExit0':execution['serverExitCode']==0,
    'all71EmptySemanticHover':all(o['hoverKind']=='empty-contents' and o['hover']['contents']==[''] for r in editor['rows'] for o in r['observations']),
    'all71TargetKeyCompletionsFoundEmptyDocs':all(o['completionTargetItems'] and all(i.get('documentation')=='' for i in o['completionTargetItems']) for r in editor['rows'] for o in r['observations']),
    'eachFinalProtocolRequestHasResult':all(r['id'] in responses and 'error' not in responses[r['id']] for r in requests),
    'finalFixtureValid':editor['fixtureDiagnostic']==[],
    'tempDeleted':execution['tempDeleted'],
    'scopedStaticCounters':'schemaSourceAuditOnly' in root['summary'] and all(k not in root['summary'] for k in ['productMutations','deviceActions','actualExternalEditorExecutions']),
    'noStaleUnobservedNote':not any('JSON editor hover fallback itself remains unobserved.' in n for r in root['rows'] for n in r['generatedReference']['notes']),
}
MAIN=C4/'main-task'
package=read(MAIN/'package-binding.json')
latest=read(MAIN/'final-checks.json')
settings_command=read(MAIN/'raw/powerline/final-settings/command.json')
settings_result=read(MAIN/'raw/settings-files/result.json')
before_result=read(MAIN/'raw/powerline/before-result.json')
after_result=read(MAIN/'raw/powerline/after-result.json')
disabled_before=read(MAIN/'raw/powerline/disabled-before-result.json')
disabled_after=read(MAIN/'raw/powerline/disabled-after-result.json')
with zipfile.ZipFile(MAIN/'pi-powerline-footer-0.22.0-C4-rpc.zip') as archive:
    checks.update({
        'packageZipValid':archive.testzip() is None,
        'packageZipIndexExact':archive.read('pi-powerline-footer/index.ts')==(MAIN/'powerline-index.ts').read_bytes(),
    })
checks.update({
    'beforeSourceHashExact':sha(MAIN/'powerline-index.before.ts')==package['baselineIndexSha256']=='17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd',
    'afterSourceAndPackageHashExact':sha(MAIN/'powerline-index.ts')==package['indexSha256']==latest['sourceSha256'] and sha(MAIN/'pi-powerline-footer-0.22.0-C4-rpc.zip')==package['sha256'],
    'allSixFrozenChecksExit0':len(latest['checks'])==6 and all(c['exit']==0 and c['indexSha256']==package['indexSha256'] for c in latest['checks']),
    'sixthCheckExactRawCommandBinding':latest['checks'][5]==settings_command and settings_command['exit']==0,
    'corruptFileBytesRetainedAndRejected':len({settings_result[k]['sha256'] for k in ['brokenWritten','extensionRejected','appRejected']})==1 and settings_result['appBroken']['exit']==255,
    'rpcBeforeAfterDialogEditorState':not before_result['dialogs'] and not before_result['editor'] and before_result['queueAfter']['status']=='queued' and len(after_result['dialogs'])==5 and after_result['editor']==['probe-C4-queued-text','probe-C4-stashed-text'] and after_result['queueAfter']['status']=='sent',
    'disabledWidgetRegressionRedGreen':len(disabled_before['leaked'])==1 and disabled_after['leaked']==[],
    'patchIndependentByteReplay':read(OUT/'PATCH-VERIFY.json')['exactBytesEqual'] and read(OUT/'PATCH-VERIFY.json')['actualAfterSha256']==package['indexSha256'],
})
result={'classification':'FACT','checks':checks,'categories':dict(Counter(r['primaryCategory'] for r in root['rows'])),
    'documentKinds':dict(Counter(r['generatedReference']['kind'] for r in root['rows'])),
    'protocolMethods':dict(Counter(r['method'] for r in requests)),
    'sourceArchiveSha256':read(C4/'consumer-audit/SOURCE-VERIFY.json')['sourceArchiveSha256'],
    'inputSha256':[{'path':str(p.relative_to(C4)).replace('\\','/'),'sha256':sha(p)} for p in [C4/'assemble_fields.py',C4/'FIELD-44.json',C4/'FIELD-44.md',C4/'schema-audit/FIELD-44.json',C4/'editor-audit/RESULT.json',C4/'editor-audit/EXECUTION.json',C4/'editor-audit/raw-protocol.jsonl',MAIN/'apply-powerline.py',MAIN/'powerline-index.before.ts',MAIN/'powerline-index.ts',MAIN/'powerline-rpc.patch',MAIN/'final-checks.json',MAIN/'raw/powerline/final-settings/command.json',MAIN/'raw/settings-files/result.json']],
    'currentReviewFindings':[],
    'resolvedInitialFindings':['Static source audit counters scoped under schemaSourceAuditOnly','Seven stale source-only unobserved notes replaced in merged root output','RPC queue publishing respects widgets and enabled flags','Sixth settings check has later raw exit0 command and same-byte corrupt-file snapshots'],
    'mainTaskEvidence':{'finalFrozenChecks':latest,'currentProductBoundary':'File-race delegate replay remains a recorded existing issue; six frozen checks do not claim that concurrency was repaired or that SettingsManager/page was executed.'}}
(OUT/'VERIFY.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert all(checks.values()),checks
print(json.dumps({'checks':checks,'protocolMethods':result['protocolMethods']}))
