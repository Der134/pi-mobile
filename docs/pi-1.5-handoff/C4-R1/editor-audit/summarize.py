from pathlib import Path
import hashlib
import json

out=Path(__file__).resolve().parent
data=json.loads((out/'RESULT.json').read_text(encoding='utf8'))
execution=json.loads((out/'EXECUTION.json').read_text(encoding='utf8'))
assert len(data['rows'])==44 and execution['serverExitCode']==0 and execution['tempDeleted']
assert data['fixtureDiagnostic']==[] and not data['deniedSchemaRequests']
def items(result):
    return result.get('items',[]) if isinstance(result,dict) else result or []
observed=[]
for row in data['rows']:
    observed.append({'index':row['index'],'pointer':row['pointer'],'primaryCategory':row['primaryCategory'],
        'classification':'FACT','consumer':'VS Code 1.144.1 installed JSON language server over stdio; not GUI',
        'observations':[{'instancePath':o['instancePath'],'hoverKind':o['hoverKind'],'hoverContents':o['hover'].get('contents') if o['hover'] else None,
            'targetKeyCompletions':[{'label':i.get('label'),'documentation':i.get('documentation'),'insertText':i.get('insertText'),'textEdit':i.get('textEdit')} for i in o['completionTargetItems']],
            'valueCompletionLabels':[i.get('label') for i in items(o['valueCompletionResult'])],
            'interpretation':'No semantic description at this key; structural suggestions are reported separately. No parent/child description substituted by the audit.'}
            for o in row['observations']]})
(out/'FIELD-44-OBSERVED.json').write_text(json.dumps({'classification':'FACT','summary':data['summary'],'rows':observed},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
manifest=[]
for p in sorted(out.rglob('*')):
    if p.is_file() and p != out/'SHA256.json':
        manifest.append({'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(out/'SHA256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'summary':data['summary'],'artifacts':len(manifest),'fixtureDiagnostic':data['fixtureDiagnostic'],'tempDeleted':execution['tempDeleted']}))
