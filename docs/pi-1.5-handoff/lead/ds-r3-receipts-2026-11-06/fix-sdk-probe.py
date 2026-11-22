"""Replace a vacuous probe assertion, checking it against durable real events."""
import difflib
import hashlib
import json
import subprocess
from pathlib import Path

out=Path(__file__).parent
source=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R2/tests/sdk_customtools_probe.mjs')
events=source.parent.parent/'checks/SDK-CUSTOMTOOLS.json'
before=source.read_text(encoding='utf-8')
start=before.index('  validToolCallsExecuted: ')
end=before.index('  toolResultsShowExecutionForValid:',start)
old=before[start:end]
new='''  validToolCallsExecuted: sequence.length === 14 && toolEnds.length === sequence.length && sequence.every(([name], i) => {
    const end = toolEnds.find((e) => e.toolCallId === "r2-" + name + "-" + i);
    return end?.toolName === name && end.isError === [false, true, true, false, true, false, true, false, false, true, true, false, false, true][i];
  }),
'''
after=before[:start]+new+before[end:]
(out/'sdk_customtools_probe-corrected.mjs').write_text(after,encoding='utf-8')
(out/'DS4-sdk-assertion.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/tests/sdk_customtools_probe.mjs',tofile='b/tests/sdk_customtools_probe.mjs')),encoding='utf-8')
js='''const fs=require('node:fs');
const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
function predicate(path){const text=fs.readFileSync(path,'utf8');const start=text.indexOf('  validToolCallsExecuted: ');const end=text.indexOf('  toolResultsShowExecutionForValid:',start);return text.slice(start,end).split('validToolCallsExecuted: ')[1].trim().replace(/,$/,'');}
const oldEval=new Function('sequence','toolEnds','return ('+predicate(process.argv[3])+');');
const newEval=new Function('sequence','toolEnds','return ('+predicate(process.argv[4])+');');
const raw=d.events.toolEnds;
if(!Array.isArray(raw))throw Error('Archived toolEnds projection missing');
const rows=[];
for(const name of ['recorded-real-events','valid-call-marked-error','invalid-call-marked-success','missing-end','duplicate-call-id','wrong-tool-name']) {
 const a=structuredClone(raw);
 if(name==='valid-call-marked-error')a[0].isError=true;
 if(name==='invalid-call-marked-success')a[1].isError=false;
 if(name==='missing-end')a.pop();
 if(name==='duplicate-call-id')a[1].toolCallId=a[0].toolCallId;
 if(name==='wrong-tool-name')a[0].toolName='wrong';
 const old=oldEval(d.sequence,a), corrected=newEval(d.sequence,a);
 if(old!==true || corrected!==(name==='recorded-real-events'))throw Error('Predicate check failed: '+name);
 rows.push({name,old,corrected,scope:name==='recorded-real-events'?'Actual archived SDK event projection':'Explicit mutation of archived event projection; no engine run'});
}
console.log(JSON.stringify({rows,recordedToolEnds:raw.length}));'''
(out/'check-sdk-assertion.cjs').write_text(js+'\n',encoding='utf-8')
entry='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
def run(args):
    r=subprocess.run(['cmd.exe','/d','/c',entry,*args],capture_output=True,text=True,encoding='utf-8')
    if r.returncode: raise RuntimeError(r.stderr)
    return r
parse=run(['node','--check',str(out/'sdk_customtools_probe-corrected.mjs')])
result=run(['node',str(out/'check-sdk-assertion.cjs'),str(events),str(source),str(out/'sdk_customtools_probe-corrected.mjs')])
record={'source':str(source),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'events':str(events),'eventsSha256':hashlib.sha256(events.read_bytes()).hexdigest(),
 'candidateSha256':hashlib.sha256((out/'sdk_customtools_probe-corrected.mjs').read_bytes()).hexdigest(),'parseExit':parse.returncode,
 'scope':'Exact assertion expression only, on archived actual SDK event projections and labeled mutations. Whole probe not rerun; historical paths/output require adaptation in a new owned workspace.',
 'reviewHarnessCorrection':'Initial replay read events as an array and failed with TypeError; archived structure is events.toolEnds. Corrected harness only; no product execution or changed source evidence.',**json.loads(result.stdout)}
(out/'DS4-SDK-ASSERTION-CHECK.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded 14-call event projection accepted; five explicit corruptions rejected; candidate parses. No SDK rerun.')
