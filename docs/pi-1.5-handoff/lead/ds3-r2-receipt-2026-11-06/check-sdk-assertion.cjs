const fs=require('node:fs');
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
console.log(JSON.stringify({rows,recordedToolEnds:raw.length}));
