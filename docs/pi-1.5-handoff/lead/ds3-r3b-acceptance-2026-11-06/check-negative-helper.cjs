const fs = require('node:fs');
function make(path) {
  const source = fs.readFileSync(path, 'utf8');
  const start = source.indexOf('function negative(');
  const end = source.indexOf("negative('http500'", start);
  if (start < 0 || end < start) throw Error('Helper bounds missing');
  return new Function('requests', 'rows', 'clone', 'verify', 'negatives', source.slice(start, end)+"\nnegative('controlled',()=>{},()=>{});");
}
const old = make(process.argv[2]), fixed = make(process.argv[3]);
const clone = (value) => JSON.parse(JSON.stringify(value));
if (process.argv.includes('--throw')) {
  fixed([], [], clone, () => {throw Error('INJECTED_VERIFIER_EXCEPTION');}, []);
  throw Error('Unexpected exception was swallowed');
}
const rows = [];
for (const mode of ['expected-check-failure', 'no-check-failure', 'unexpected-exception']) {
  function verify() {
    if (mode === 'unexpected-exception') throw Error('INJECTED_VERIFIER_EXCEPTION');
    return mode === 'no-check-failure' ? [] : [{name:'controlled-target-check',ok:false}];
  }
  function run(fn) {
    const negatives=[]; let error=null;
    try {fn([],[],clone,verify,negatives);} catch(e) {error=e.message;}
    return {negatives,error};
  }
  const before=run(old),after=run(fixed);
  if (mode==='unexpected-exception') {
    if(before.negatives[0]?.rejected!==true || after.error!=='INJECTED_VERIFIER_EXCEPTION' || after.negatives.length!==0)throw Error('Exception contract failed');
  } else if(before.error || after.error || before.negatives[0].rejected!==(mode==='expected-check-failure') || after.negatives[0].rejected!==before.negatives[0].rejected)throw Error('Normal contract changed');
  rows.push({mode,before,after});
}
console.log(JSON.stringify({rows,scope:'Exact old/new negative helper with explicitly injected verifier outcomes; no HTTP, device or product run'}));
